from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.product import Product

products_bp = Blueprint("products", __name__, url_prefix="/api/products")


@products_bp.route("", methods=["GET"])
@jwt_required()
def list_products():
    include_inactive = request.args.get("include_inactive", "false").lower() == "true"
    products = Product.get_all(active_only=not include_inactive)
    return jsonify({"products": [p.to_dict() for p in products], "count": len(products)}), 200


@products_bp.route("/<int:product_id>", methods=["GET"])
@jwt_required()
def get_product(product_id):
    product = Product.get_by_id(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify({"product": product.to_dict()}), 200


@products_bp.route("", methods=["POST"])
@jwt_required()
def create_product():
    data = request.get_json(silent=True) or {}
    required = ["name", "category", "current_price", "cost_price"]
    for field in required:
        if field not in data:
            return jsonify({"error": f"'{field}' is required"}), 400

    try:
        product = Product.create(
            name=data["name"],
            category=data["category"],
            current_price=float(data["current_price"]),
            cost_price=float(data["cost_price"]),
            sku=data.get("sku"),
            min_price=float(data["min_price"]) if data.get("min_price") is not None else None,
            max_price=float(data["max_price"]) if data.get("max_price") is not None else None,
            inventory=int(data.get("inventory", 0)),
            description=data.get("description"),
        )
        return jsonify({"product": product.to_dict(), "message": "Product created"}), 201
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400


@products_bp.route("/<int:product_id>", methods=["PUT"])
@jwt_required()
def update_product(product_id):
    product = Product.get_by_id(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json(silent=True) or {}
    updateable = {
        "name", "category", "sku", "current_price", "cost_price",
        "min_price", "max_price", "inventory", "description", "is_active",
    }
    updates = {k: v for k, v in data.items() if k in updateable}

    # Track price change in history
    if "current_price" in updates and float(updates["current_price"]) != product.current_price:
        user_id = int(get_jwt_identity())
        Product.update_price(
            product_id,
            float(updates.pop("current_price")),
            reason=data.get("price_change_reason", "Manual update"),
            changed_by=user_id,
        )

    updated = Product.update(product_id, **updates)
    return jsonify({"product": updated.to_dict(), "message": "Product updated"}), 200


@products_bp.route("/<int:product_id>", methods=["DELETE"])
@jwt_required()
def delete_product(product_id):
    product = Product.get_by_id(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    Product.delete(product_id)
    return jsonify({"message": "Product deleted (soft)"}), 200


@products_bp.route("/<int:product_id>/price-history", methods=["GET"])
@jwt_required()
def price_history(product_id):
    from database import get_db
    conn = get_db()
    try:
        rows = conn.execute(
            """SELECT ph.*, u.username AS changed_by_username
               FROM price_history ph
               LEFT JOIN users u ON u.id = ph.changed_by
               WHERE ph.product_id = ?
               ORDER BY ph.changed_at DESC""",
            (product_id,),
        ).fetchall()
        return jsonify({"history": [dict(r) for r in rows]}), 200
    finally:
        conn.close()
