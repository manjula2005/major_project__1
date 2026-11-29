import sys
import os
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.product import Product
from database import get_db

pricing_bp = Blueprint("pricing", __name__, url_prefix="/api/pricing")

# Path to the ML package (one level up from backend/)
ML_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "machine_learning")


def _get_predictor():
    if ML_PATH not in sys.path:
        sys.path.insert(0, ML_PATH)
    from predict import PricingPredictor  # noqa: PLC0415
    from config import Config
    return PricingPredictor(Config.MODEL_PATH, Config.SCALER_PATH)


@pricing_bp.route("/predict", methods=["POST"])
@jwt_required(optional=True)
def predict_price():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    product = None

    if product_id:
        product = Product.get_by_id(int(product_id))
        if not product:
            return jsonify({"error": "Product not found"}), 404

    # Determine default/fallback values
    current_price = float(data.get("current_price") or (product.current_price if product else 50.0))
    cost_price = float(data.get("cost_price") or (product.cost_price if product else 25.0))
    category = data.get("category") or (product.category if product else "Electronics")
    product_name = data.get("product_name") or (product.name if product else "Custom Product")
    inventory = int(data.get("available_inventory") or (product.inventory if product else 100))

    competitor_price = data.get("competitor_price")
    if competitor_price is None and product_id:
        conn = get_db()
        try:
            row = conn.execute(
                "SELECT AVG(price) AS avg_price FROM competitor_prices WHERE product_id = ?",
                (product_id,),
            ).fetchone()
            competitor_price = float(row["avg_price"]) if row and row["avg_price"] else current_price
        finally:
            conn.close()
    if competitor_price is None:
        competitor_price = current_price * 0.98
    else:
        competitor_price = float(competitor_price)

    features = {
        "category": category,
        "product_name": product_name,
        "current_price": current_price,
        "cost_price": cost_price,
        "competitor_price": competitor_price,
        "available_inventory": inventory,
        "historical_demand": float(data.get("historical_demand", 60)),
        "seasonal_index": float(data.get("seasonal_index", 1.0)),
        "discount_pct": float(data.get("discount_pct", 0.0)),
    }

    try:
        predictor = _get_predictor()
        result = predictor.predict(features)
    except FileNotFoundError:
        return jsonify({
            "error": "ML model not found. Run machine_learning/train_model.py first.",
            "fallback": {
                "recommended_price": round(current_price * 1.05, 2),
                "explanation": "Model not trained yet — returning a 5% markup as placeholder.",
            },
        }), 503
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    # Persist prediction if product_id exists
    if product_id:
        user_identity = get_jwt_identity()
        user_id = int(user_identity) if user_identity else 1
        conn = get_db()
        try:
            conn.execute(
                """INSERT INTO pricing_predictions
                   (product_id, recommended_price, expected_demand, expected_revenue,
                    estimated_profit, price_adjustment_pct, explanation)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    product_id,
                    result.get("recommended_price"),
                    result.get("expected_demand"),
                    result.get("expected_revenue"),
                    result.get("estimated_profit"),
                    result.get("price_adjustment_pct"),
                    result.get("explanation"),
                ),
            )
            conn.commit()
        finally:
            conn.close()

    resp = {
        "prediction": result,
        "product": product.to_dict() if product else {
            "id": None,
            "name": product_name,
            "category": category,
            "current_price": current_price,
            "cost_price": cost_price,
            "inventory": inventory
        }
    }
    return jsonify(resp), 200


@pricing_bp.route("/history", methods=["GET"])
@jwt_required()
def prediction_history():
    product_id = request.args.get("product_id")
    limit = int(request.args.get("limit", 50))
    conn = get_db()
    try:
        query = """
            SELECT pp.*, p.name AS product_name
            FROM pricing_predictions pp
            JOIN products p ON p.id = pp.product_id
            WHERE 1=1
        """
        params = []
        if product_id:
            query += " AND pp.product_id = ?"
            params.append(int(product_id))
        query += " ORDER BY pp.created_at DESC LIMIT ?"
        params.append(limit)
        rows = conn.execute(query, params).fetchall()
        return jsonify({"predictions": [dict(r) for r in rows], "count": len(rows)}), 200
    finally:
        conn.close()


@pricing_bp.route("/apply/<int:prediction_id>", methods=["POST"])
@jwt_required()
def apply_prediction(prediction_id):
    """Apply a saved prediction — update the product's current price."""
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM pricing_predictions WHERE id = ?", (prediction_id,)
        ).fetchone()
        if not row:
            return jsonify({"error": "Prediction not found"}), 404
        pred = dict(row)
    finally:
        conn.close()

    user_id = int(get_jwt_identity())
    product = Product.update_price(
        pred["product_id"],
        pred["recommended_price"],
        reason=f"Applied AI prediction #{prediction_id}",
        changed_by=user_id,
    )
    # Mark as applied
    conn = get_db()
    try:
        conn.execute(
            "UPDATE pricing_predictions SET applied = 1 WHERE id = ?", (prediction_id,)
        )
        conn.commit()
    finally:
        conn.close()

    return jsonify({"message": "Price applied", "product": product.to_dict()}), 200
