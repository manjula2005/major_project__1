from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from database import get_db

competitors_bp = Blueprint("competitors", __name__, url_prefix="/api/competitors")


@competitors_bp.route("", methods=["GET"])
@jwt_required()
def list_competitors():
    product_id = request.args.get("product_id")
    conn = get_db()
    try:
        query = """
            SELECT cp.*, p.name AS product_name
            FROM competitor_prices cp
            JOIN products p ON p.id = cp.product_id
            WHERE 1=1
        """
        params = []
        if product_id:
            query += " AND cp.product_id = ?"
            params.append(int(product_id))
        query += " ORDER BY cp.updated_at DESC"
        rows = conn.execute(query, params).fetchall()
        return jsonify({"competitors": [dict(r) for r in rows], "count": len(rows)}), 200
    finally:
        conn.close()


@competitors_bp.route("", methods=["POST"])
@jwt_required()
def add_competitor():
    data = request.get_json(silent=True) or {}
    required = ["product_id", "competitor_name", "price"]
    for f in required:
        if f not in data:
            return jsonify({"error": f"'{f}' is required"}), 400

    conn = get_db()
    try:
        cur = conn.execute(
            """INSERT INTO competitor_prices (product_id, competitor_name, price, url)
               VALUES (?, ?, ?, ?)""",
            (int(data["product_id"]), data["competitor_name"],
             float(data["price"]), data.get("url")),
        )
        conn.commit()
        row = conn.execute(
            "SELECT cp.*, p.name AS product_name FROM competitor_prices cp "
            "JOIN products p ON p.id = cp.product_id WHERE cp.id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return jsonify({"competitor": dict(row), "message": "Competitor price added"}), 201
    finally:
        conn.close()


@competitors_bp.route("/<int:entry_id>", methods=["PUT"])
@jwt_required()
def update_competitor(entry_id):
    data = request.get_json(silent=True) or {}
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM competitor_prices WHERE id = ?", (entry_id,)
        ).fetchone()
        if not row:
            return jsonify({"error": "Entry not found"}), 404

        price = float(data.get("price", row["price"]))
        url = data.get("url", row["url"])
        competitor_name = data.get("competitor_name", row["competitor_name"])
        conn.execute(
            """UPDATE competitor_prices
               SET competitor_name = ?, price = ?, url = ?, updated_at = datetime('now')
               WHERE id = ?""",
            (competitor_name, price, url, entry_id),
        )
        conn.commit()
        updated = conn.execute(
            "SELECT cp.*, p.name AS product_name FROM competitor_prices cp "
            "JOIN products p ON p.id = cp.product_id WHERE cp.id = ?",
            (entry_id,),
        ).fetchone()
        return jsonify({"competitor": dict(updated), "message": "Updated"}), 200
    finally:
        conn.close()


@competitors_bp.route("/<int:entry_id>", methods=["DELETE"])
@jwt_required()
def delete_competitor(entry_id):
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT id FROM competitor_prices WHERE id = ?", (entry_id,)
        ).fetchone()
        if not row:
            return jsonify({"error": "Entry not found"}), 404
        conn.execute("DELETE FROM competitor_prices WHERE id = ?", (entry_id,))
        conn.commit()
        return jsonify({"message": "Deleted"}), 200
    finally:
        conn.close()


@competitors_bp.route("/summary", methods=["GET"])
@jwt_required()
def competitor_summary():
    """Return min/avg/max competitor prices per product."""
    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT
                cp.product_id,
                p.name          AS product_name,
                p.current_price AS our_price,
                MIN(cp.price)   AS min_competitor_price,
                AVG(cp.price)   AS avg_competitor_price,
                MAX(cp.price)   AS max_competitor_price,
                COUNT(*)        AS num_competitors
            FROM competitor_prices cp
            JOIN products p ON p.id = cp.product_id
            GROUP BY cp.product_id
            ORDER BY p.name
        """).fetchall()
        return jsonify({"summary": [dict(r) for r in rows]}), 200
    finally:
        conn.close()
