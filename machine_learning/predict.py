"""
PricePulse — Inference Module
================================
Loads the trained RandomForest model + scaler + label encoders and exposes
a PricingPredictor class that:
  1. Accepts raw product/market feature dicts.
  2. Engineers the same features used during training.
  3. Runs the pricing optimization layer to find the best candidate price.
  4. Returns a rich recommendation dict.

Usage example:
    from machine_learning.predict import PricingPredictor
    predictor = PricingPredictor()
    result = predictor.predict({
        "category": "Electronics",
        "product_name": "Wireless Headphones",
        "current_price": 149.99,
        "cost_price": 80.00,
        "competitor_price": 139.99,
        "historical_demand": 150,
        "available_inventory": 200,
        "seasonal_index": 1.1,
        "discount_pct": 0.10,
        "units_sold": 90,
        "revenue": 12149.1,
        "profit": 6269.1,
    })
    print(result)
"""

import os
import warnings
import numpy as np
import pandas as pd
import joblib

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Default paths (relative to this file's location)
# ---------------------------------------------------------------------------
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_MODELS_DIR = os.path.join(_BASE_DIR, "..", "models")

DEFAULT_MODEL_PATH   = os.path.join(_MODELS_DIR, "pricing_model.pkl")
DEFAULT_SCALER_PATH  = os.path.join(_MODELS_DIR, "scaler.pkl")
DEFAULT_ENCODER_PATH = os.path.join(_MODELS_DIR, "label_encoders.pkl")


# ---------------------------------------------------------------------------
# PricingPredictor
# ---------------------------------------------------------------------------
class PricingPredictor:
    """
    Loads trained artifacts and provides price-optimization inference.

    Parameters
    ----------
    model_path   : path to pricing_model.pkl
    scaler_path  : path to scaler.pkl
    encoder_path : path to label_encoders.pkl
    n_candidates : number of price candidates searched during optimization
    """

    REQUIRED_FIELDS = [
        "current_price", "cost_price", "competitor_price",
        "historical_demand", "available_inventory",
        "seasonal_index", "discount_pct",
    ]

    def __init__(
        self,
        model_path:   str = DEFAULT_MODEL_PATH,
        scaler_path:  str = DEFAULT_SCALER_PATH,
        encoder_path: str = DEFAULT_ENCODER_PATH,
        n_candidates: int = 60,
    ):
        self.n_candidates = n_candidates
        self._load_artifacts(model_path, scaler_path, encoder_path)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_artifacts(self, model_path, scaler_path, encoder_path):
        """Load model, scaler, and label encoders from disk."""
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model not found at {model_path}. Run train_model.py first."
            )
        self.model  = joblib.load(model_path)
        self.scaler = joblib.load(scaler_path)
        enc_data    = joblib.load(encoder_path)
        self.label_encoders = enc_data["label_encoders"]
        self.feature_names  = enc_data["feature_names"]

    def _encode_category(self, col: str, value: str) -> int:
        """Encode a categorical value using the fitted LabelEncoder."""
        le = self.label_encoders.get(col)
        if le is None:
            return 0
        try:
            return int(le.transform([value])[0])
        except ValueError:
            # Unseen label — use mean of known classes
            return len(le.classes_) // 2

    def _build_feature_vector(self, inp: dict) -> np.ndarray:
        """
        Construct the feature vector from a raw input dict.
        Applies the same engineering as train_model.py.
        """
        cp   = float(inp["current_price"])
        cost = float(inp["cost_price"])
        comp = float(inp["competitor_price"])
        hist = float(inp["historical_demand"])
        inv  = float(inp["available_inventory"])
        seas = float(inp["seasonal_index"])
        disc = float(inp.get("discount_pct", 0.0))
        if disc > 1.0:
            disc = disc / 100.0
        sold = float(inp.get("units_sold", hist * 0.5))
        rev  = float(inp.get("revenue", sold * cp * (1 - disc)))
        prof = float(inp.get("profit", sold * (cp * (1 - disc) - cost)))

        effective = cp * (1 - disc)

        feat = {
            "current_price":             cp,
            "cost_price":                cost,
            "competitor_price":          comp,
            "historical_demand":         hist,
            "available_inventory":       inv,
            "seasonal_index":            seas,
            "discount_pct":              disc,
            "price_to_cost_ratio":       cp / (cost + 1e-6),
            "competitor_price_ratio":    cp / (comp + 1e-6),
            "effective_price":           effective,
            "effective_margin":          (effective - cost) / (effective + 1e-6),
            "demand_inventory_ratio":    hist / (inv + 1),
            "revenue_per_unit":          rev / (sold + 1e-6),
            "profit_margin_pct":         prof / (rev + 1e-6),
            "price_vs_competitor_delta": cp - comp,
            "log_demand":                np.log1p(hist),
            "log_inventory":             np.log1p(inv),
            "discount_x_seasonal":       disc * seas,
            "category_enc":              self._encode_category("category", inp.get("category", "")),
            "product_name_enc":          self._encode_category("product_name", inp.get("product_name", "")),
        }

        return np.array([feat[f] for f in self.feature_names], dtype=float)

    def _optimize_price(
        self,
        base_features: np.ndarray,
        cost_price: float,
        current_price: float,
    ) -> dict:
        """
        Grid-search over candidate prices; maximize revenue subject to margin
        constraint (effective_price >= cost * 1.10) and ±30% bound.
        """
        min_price = cost_price * 1.10
        low   = max(min_price, current_price * 0.70)
        high  = current_price * 1.30
        candidates = np.linspace(low, high, self.n_candidates)

        # Feature indices we need to adjust per candidate
        fn = self.feature_names
        cp_idx  = fn.index("current_price")
        ep_idx  = fn.index("effective_price")
        cpr_idx = fn.index("competitor_price_ratio")
        p2c_idx = fn.index("price_to_cost_ratio")
        em_idx  = fn.index("effective_margin")
        pvd_idx = fn.index("price_vs_competitor_delta")

        comp_price  = base_features[fn.index("competitor_price")]
        disc_pct    = base_features[fn.index("discount_pct")]
        if disc_pct > 1.0:
            disc_pct = disc_pct / 100.0
        base_demand = base_features[fn.index("historical_demand")]

        valid_results = []
        for cand in candidates:
            effective = cand * (1 - disc_pct)
            if effective < min_price:
                continue

            feat = base_features.copy()
            feat[cp_idx]  = cand
            feat[ep_idx]  = effective
            feat[cpr_idx] = cand / (comp_price + 1e-6)
            feat[p2c_idx] = cand / (cost_price + 1e-6)
            feat[em_idx]  = (effective - cost_price) / (effective + 1e-6)
            feat[pvd_idx] = cand - comp_price

            X_cand = self.scaler.transform(feat.reshape(1, -1))
            model_optimal = float(self.model.predict(X_cand)[0])

            # Demand proxy: price-elasticity approximation (elasticity ≈ -0.8)
            demand_proxy = base_demand * (current_price / (effective + 1e-6)) ** 0.8
            demand_proxy = max(0.0, demand_proxy)

            exp_revenue = demand_proxy * effective
            exp_profit  = demand_proxy * (effective - cost_price)

            valid_results.append({
                "candidate_price":  round(cand, 2),
                "model_optimal":    round(model_optimal, 2),
                "demand_proxy":     round(demand_proxy, 2),
                "expected_revenue": round(exp_revenue, 2),
                "expected_profit":  round(exp_profit, 2),
            })

        if not valid_results:
            return self._fallback(current_price, cost_price, comp_price)

        max_rev  = max(r["expected_revenue"] for r in valid_results) or 1.0
        max_opt  = max(r["model_optimal"]    for r in valid_results) or 1.0

        for r in valid_results:
            r["score"] = (
                0.60 * (r["expected_revenue"] / max_rev)
                + 0.40 * (r["model_optimal"]   / max_opt)
            )

        best = max(valid_results, key=lambda x: x["score"])
        adj_pct = (best["candidate_price"] - current_price) / (current_price + 1e-6) * 100

        direction = "increase" if adj_pct >= 0 else "decrease"
        explanation = (
            f"Recommended a {abs(adj_pct):.1f}% {direction} from "
            f"${current_price:.2f} → ${best['candidate_price']:.2f}. "
            f"Expected revenue: ${best['expected_revenue']:.2f} | "
            f"Estimated profit: ${best['expected_profit']:.2f} | "
            f"Min margin satisfied (cost=${cost_price:.2f}, threshold=${cost_price*1.10:.2f}). "
            f"Competitor price: ${comp_price:.2f}."
        )

        return {
            "recommended_price":    best["candidate_price"],
            "expected_demand":      best["demand_proxy"],
            "expected_revenue":     best["expected_revenue"],
            "price_adjustment_pct": round(adj_pct, 2),
            "estimated_profit":     best["expected_profit"],
            "explanation":          explanation,
        }

    @staticmethod
    def _fallback(current_price, cost_price, competitor_price):
        return {
            "recommended_price":    round(current_price, 2),
            "expected_demand":      0.0,
            "expected_revenue":     0.0,
            "price_adjustment_pct": 0.0,
            "estimated_profit":     0.0,
            "explanation":          (
                "No valid candidate price found within constraints. "
                "Returning current price as-is."
            ),
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def predict(self, input_data: dict) -> dict:
        """
        Generate a price recommendation for one product.

        Parameters
        ----------
        input_data : dict with at least:
            current_price, cost_price, competitor_price,
            historical_demand, available_inventory,
            seasonal_index, discount_pct
            Optionally: category, product_name, units_sold, revenue, profit

        Returns
        -------
        dict with keys:
            recommended_price, expected_demand, expected_revenue,
            price_adjustment_pct, estimated_profit, explanation
        """
        # Validate required fields
        missing = [f for f in self.REQUIRED_FIELDS if f not in input_data]
        if missing:
            raise ValueError(f"Missing required fields: {missing}")

        cost_price    = float(input_data["cost_price"])
        current_price = float(input_data["current_price"])

        if cost_price <= 0:
            raise ValueError("cost_price must be positive.")
        if current_price < cost_price:
            raise ValueError("current_price cannot be less than cost_price.")

        feature_vec = self._build_feature_vector(input_data)
        result = self._optimize_price(feature_vec, cost_price, current_price)
        return result

    def predict_batch(self, records: list) -> list:
        """Run predict() on a list of dicts."""
        return [self.predict(r) for r in records]


# ---------------------------------------------------------------------------
# CLI demo
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    predictor = PricingPredictor()

    sample = {
        "category":           "Electronics",
        "product_name":       "Wireless Headphones",
        "current_price":      149.99,
        "cost_price":         80.00,
        "competitor_price":   139.99,
        "historical_demand":  180,
        "available_inventory":220,
        "seasonal_index":     1.15,
        "discount_pct":       0.10,
        "units_sold":         95,
        "revenue":            12824.14,
        "profit":             6174.14,
    }

    result = predictor.predict(sample)
    print("\nPricePulse Prediction Result:")
    print("-" * 45)
    for k, v in result.items():
        print(f"  {k:30s}: {v}")
