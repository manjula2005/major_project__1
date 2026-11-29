"""
PricePulse — ML Training Pipeline
===================================
Trains a RandomForestRegressor to predict optimal_price from product/market
features, then saves the model and scaler artifacts.

Usage:
    python train_model.py

Outputs:
    ../models/pricing_model.pkl
    ../models/scaler.pkl
"""

import os
import sys
import warnings
import numpy as np
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "dataset", "ecommerce_pricing.csv")
MODELS_DIR = os.path.join(BASE_DIR, "..", "models")
MODEL_PATH = os.path.join(MODELS_DIR, "pricing_model.pkl")
SCALER_PATH = os.path.join(MODELS_DIR, "scaler.pkl")
ENCODER_PATH = os.path.join(MODELS_DIR, "label_encoders.pkl")
os.makedirs(MODELS_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Load & Clean
# ---------------------------------------------------------------------------
def load_and_clean(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"[load] Loaded {len(df)} rows, {df.shape[1]} columns")

    # Drop rows with any critical NaNs
    critical = ["current_price", "cost_price", "competitor_price",
                "historical_demand", "available_inventory",
                "seasonal_index", "discount_pct", "optimal_price"]
    df = df.dropna(subset=critical)

    # Clip outliers
    for col in ["current_price", "cost_price", "competitor_price", "optimal_price"]:
        q1, q99 = df[col].quantile(0.01), df[col].quantile(0.99)
        df[col] = df[col].clip(q1, q99)

    # Remove economically impossible rows
    df = df[df["cost_price"] > 0]
    df = df[df["current_price"] >= df["cost_price"]]
    df = df[df["optimal_price"] >= df["cost_price"] * 1.05]

    print(f"[clean] After cleaning: {len(df)} rows")
    return df.reset_index(drop=True)


# ---------------------------------------------------------------------------
# 2. Feature Engineering
# ---------------------------------------------------------------------------
def engineer_features(df: pd.DataFrame):
    """Return (X, y, feature_names, label_encoders)."""

    df = df.copy()

    # Derived numeric features
    df["price_to_cost_ratio"]       = df["current_price"] / (df["cost_price"] + 1e-6)
    df["competitor_price_ratio"]    = df["current_price"] / (df["competitor_price"] + 1e-6)
    df["effective_price"]           = df["current_price"] * (1 - df["discount_pct"])
    df["effective_margin"]          = (df["effective_price"] - df["cost_price"]) / (df["effective_price"] + 1e-6)
    df["demand_inventory_ratio"]    = df["historical_demand"] / (df["available_inventory"] + 1)
    df["revenue_per_unit"]          = df["revenue"] / (df["units_sold"] + 1e-6)
    df["profit_margin_pct"]         = df["profit"] / (df["revenue"] + 1e-6)
    df["price_vs_competitor_delta"] = df["current_price"] - df["competitor_price"]
    df["log_demand"]                = np.log1p(df["historical_demand"])
    df["log_inventory"]             = np.log1p(df["available_inventory"])
    df["discount_x_seasonal"]       = df["discount_pct"] * df["seasonal_index"]

    # Encode categoricals
    label_encoders = {}
    for col in ["category", "product_name"]:
        le = LabelEncoder()
        df[col + "_enc"] = le.fit_transform(df[col].astype(str))
        label_encoders[col] = le

    feature_cols = [
        "current_price", "cost_price", "competitor_price",
        "historical_demand", "available_inventory",
        "seasonal_index", "discount_pct",
        "price_to_cost_ratio", "competitor_price_ratio",
        "effective_price", "effective_margin",
        "demand_inventory_ratio", "revenue_per_unit", "profit_margin_pct",
        "price_vs_competitor_delta", "log_demand", "log_inventory",
        "discount_x_seasonal",
        "category_enc", "product_name_enc",
    ]

    X = df[feature_cols].values
    y = df["optimal_price"].values

    return X, y, feature_cols, label_encoders, df


# ---------------------------------------------------------------------------
# 3. Train
# ---------------------------------------------------------------------------
def train(X_train, y_train):
    rf = RandomForestRegressor(
        n_estimators=300,
        max_depth=18,
        min_samples_split=4,
        min_samples_leaf=2,
        max_features="sqrt",
        random_state=42,
        n_jobs=-1,
    )
    rf.fit(X_train, y_train)
    return rf


# ---------------------------------------------------------------------------
# 4. Evaluate
# ---------------------------------------------------------------------------
def evaluate(model, X_test, y_test, scaler):
    X_scaled = scaler.transform(X_test)
    preds = model.predict(X_scaled)
    mae  = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    r2   = r2_score(y_test, preds)
    mape = np.mean(np.abs((y_test - preds) / (y_test + 1e-6))) * 100
    print("\n[evaluation]")
    print(f"  MAE  = {mae:.4f}")
    print(f"  RMSE = {rmse:.4f}")
    print(f"  R²   = {r2:.4f}")
    print(f"  MAPE = {mape:.2f}%")
    return {"mae": mae, "rmse": rmse, "r2": r2, "mape": mape}


# ---------------------------------------------------------------------------
# 5. Pricing Optimization Layer
# ---------------------------------------------------------------------------
def optimize_price(
    model,
    scaler,
    base_features: np.ndarray,
    cost_price: float,
    current_price: float,
    feature_names: list,
    n_candidates: int = 50,
) -> dict:
    """
    Search a grid of candidate prices and pick the one that maximises
    expected revenue subject to:
      - price >= cost_price * 1.10  (minimum 10% profit margin)
      - price within ±30% of current_price
    Returns a dict with recommended_price, expected metrics, and explanation.
    """
    min_price = cost_price * 1.10
    low  = max(min_price, current_price * 0.70)
    high = current_price * 1.30
    candidates = np.linspace(low, high, n_candidates)

    best_revenue = -np.inf
    best_price   = current_price
    best_demand  = 0.0

    # Indices for features we need to vary
    cp_idx  = feature_names.index("current_price")
    ep_idx  = feature_names.index("effective_price")
    cpr_idx = feature_names.index("competitor_price_ratio")
    p2c_idx = feature_names.index("price_to_cost_ratio")
    em_idx  = feature_names.index("effective_margin")
    pvd_idx = feature_names.index("price_vs_competitor_delta")

    comp_price = base_features[feature_names.index("competitor_price")]
    disc_pct   = base_features[feature_names.index("discount_pct")]

    results = []
    for cand in candidates:
        feat = base_features.copy()
        effective = cand * (1 - disc_pct)
        feat[cp_idx]  = cand
        feat[ep_idx]  = effective
        feat[cpr_idx] = cand / (comp_price + 1e-6)
        feat[p2c_idx] = cand / (cost_price + 1e-6)
        feat[em_idx]  = (effective - cost_price) / (effective + 1e-6)
        feat[pvd_idx] = cand - comp_price

        X_cand = scaler.transform(feat.reshape(1, -1))
        predicted_opt = model.predict(X_cand)[0]

        # Demand proxy: inverse relationship with effective price
        base_demand  = base_features[feature_names.index("historical_demand")]
        demand_proxy = base_demand * (current_price / (effective + 1e-6)) ** 0.8

        exp_revenue = demand_proxy * effective
        exp_profit  = demand_proxy * (effective - cost_price)

        # Only consider if margin constraint is satisfied
        if effective >= min_price:
            results.append({
                "candidate_price": round(cand, 2),
                "predicted_optimal": round(predicted_opt, 2),
                "demand_proxy": round(demand_proxy, 2),
                "expected_revenue": round(exp_revenue, 2),
                "expected_profit": round(exp_profit, 2),
            })

    if not results:
        # Fallback
        return {
            "recommended_price": round(current_price, 2),
            "expected_demand": 0,
            "expected_revenue": 0,
            "price_adjustment_pct": 0,
            "estimated_profit": 0,
            "explanation": "No valid candidate found; returning current price.",
        }

    # Score = 70% revenue + 30% alignment with model's predicted optimal
    max_rev  = max(r["expected_revenue"] for r in results) or 1
    max_pred = max(r["predicted_optimal"] for r in results) or 1

    for r in results:
        r["score"] = 0.7 * (r["expected_revenue"] / max_rev) + 0.3 * (r["predicted_optimal"] / max_pred)

    best = max(results, key=lambda x: x["score"])
    adj_pct = (best["candidate_price"] - current_price) / (current_price + 1e-6) * 100

    direction = "increase" if adj_pct > 0 else "decrease"
    explanation = (
        f"Model recommends a {abs(adj_pct):.1f}% {direction} from ${current_price:.2f} "
        f"to ${best['candidate_price']:.2f}. "
        f"This maximises expected revenue (${best['expected_revenue']:.2f}) "
        f"while maintaining ≥10% profit margin over cost (${cost_price:.2f}). "
        f"Competitor price is ${comp_price:.2f}."
    )

    return {
        "recommended_price": best["candidate_price"],
        "expected_demand": best["demand_proxy"],
        "expected_revenue": best["expected_revenue"],
        "price_adjustment_pct": round(adj_pct, 2),
        "estimated_profit": best["expected_profit"],
        "explanation": explanation,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    # Load & clean
    df_raw = load_and_clean(DATA_PATH)

    # Feature engineering
    X, y, feature_names, label_encoders, df = engineer_features(df_raw)

    # Train / test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    print(f"[split] train={len(X_train)}  test={len(X_test)}")

    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    # Train model
    print("[train] Training RandomForestRegressor …")
    model = train(X_train_scaled, y_train)
    print(f"[train] Done. n_estimators={model.n_estimators}")

    # Evaluate
    metrics = evaluate(model, X_test, y_test, scaler)

    # Quick optimisation demo on first test sample
    sample_idx = 0
    sample_feat   = X_test[sample_idx]
    sample_cost   = df_raw.iloc[X_test.shape[0] * 0 ]["cost_price"]  # rough; use actual below
    # Retrieve from df using matching index approach
    test_df = df_raw.iloc[len(X_train):]
    sample_row = test_df.iloc[sample_idx]
    opt_result = optimize_price(
        model, scaler, sample_feat,
        cost_price=sample_row["cost_price"],
        current_price=sample_row["current_price"],
        feature_names=feature_names,
    )
    print("\n[optimization demo]")
    for k, v in opt_result.items():
        print(f"  {k}: {v}")

    # Save artifacts
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    joblib.dump({"label_encoders": label_encoders, "feature_names": feature_names}, ENCODER_PATH)
    print(f"\n[save] Model → {MODEL_PATH}")
    print(f"[save] Scaler → {SCALER_PATH}")
    print(f"[save] Encoders → {ENCODER_PATH}")

    # Save feature importance
    importances = pd.Series(model.feature_importances_, index=feature_names).sort_values(ascending=False)
    print("\n[feature importance - top 10]")
    print(importances.head(10).to_string())

    return metrics


if __name__ == "__main__":
    main()
