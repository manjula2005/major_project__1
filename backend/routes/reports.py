import json
import os
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db
from models.sales import Sales

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "database", "reports")


def _ensure_reports_dir():
    os.makedirs(REPORTS_DIR, exist_ok=True)


@reports_bp.route("/list", methods=["GET"])
@jwt_required()
def list_reports():
    conn = get_db()
    try:
        rows = conn.execute(
            """SELECT r.*, u.username AS created_by_username
               FROM reports r
               LEFT JOIN users u ON u.id = r.created_by
               ORDER BY r.created_at DESC"""
        ).fetchall()
        return jsonify({"reports": [dict(r) for r in rows], "count": len(rows)}), 200
    finally:
        conn.close()


@reports_bp.route("/generate", methods=["POST"])
@jwt_required()
def generate_report():
    data = request.get_json(silent=True) or {}
    report_type = data.get("report_type", "sales_summary")
    name = data.get("name") or f"{report_type}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    parameters = data.get("parameters", {})
    user_id = int(get_jwt_identity())

    _ensure_reports_dir()
    conn = get_db()
    try:
        cur = conn.execute(
            """INSERT INTO reports (name, report_type, parameters, status, created_by)
               VALUES (?, ?, ?, 'generating', ?)""",
            (name, report_type, json.dumps(parameters), user_id),
        )
        conn.commit()
        report_id = cur.lastrowid
    finally:
        conn.close()

    # Generate the report content based on type
    try:
        report_data = _build_report(report_type, parameters)
        file_name = f"report_{report_id}_{report_type}.json"
        file_path = os.path.join(REPORTS_DIR, file_name)
        with open(file_path, "w") as fh:
            json.dump(report_data, fh, indent=2, default=str)

        conn = get_db()
        try:
            conn.execute(
                """UPDATE reports
                   SET status = 'completed', file_path = ?, completed_at = datetime('now')
                   WHERE id = ?""",
                (file_path, report_id),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
            return jsonify({"report": dict(row), "data": report_data}), 201
        finally:
            conn.close()

    except Exception as e:
        conn = get_db()
        try:
            conn.execute(
                "UPDATE reports SET status = 'failed' WHERE id = ?", (report_id,)
            )
            conn.commit()
        finally:
            conn.close()
        return jsonify({"error": f"Report generation failed: {str(e)}"}), 500


@reports_bp.route("/<int:report_id>", methods=["GET"])
@jwt_required()
def get_report(report_id):
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
        if not row:
            return jsonify({"error": "Report not found"}), 404
        report = dict(row)
    finally:
        conn.close()

    data = None
    if report.get("file_path") and os.path.exists(report["file_path"]):
        with open(report["file_path"]) as fh:
            data = json.load(fh)

    return jsonify({"report": report, "data": data}), 200


@reports_bp.route("/<int:report_id>", methods=["DELETE"])
@jwt_required()
def delete_report(report_id):
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
        if not row:
            return jsonify({"error": "Report not found"}), 404
        file_path = row["file_path"]
        conn.execute("DELETE FROM reports WHERE id = ?", (report_id,))
        conn.commit()
    finally:
        conn.close()

    if file_path and os.path.exists(file_path):
        os.remove(file_path)

    return jsonify({"message": "Report deleted"}), 200


# ---------------------------------------------------------------------------
# Internal builder
# ---------------------------------------------------------------------------

def _build_report(report_type: str, params: dict) -> dict:
    start_date = params.get("start_date")
    end_date = params.get("end_date")

    if report_type == "sales_summary":
        return {
            "report_type": report_type,
            "generated_at": datetime.utcnow().isoformat(),
            "summary": Sales.get_revenue_summary(start_date, end_date),
            "by_day": Sales.get_revenue_by_period("day", start_date, end_date),
        }
    elif report_type == "revenue_analysis":
        return {
            "report_type": report_type,
            "generated_at": datetime.utcnow().isoformat(),
            "summary": Sales.get_revenue_summary(start_date, end_date),
            "by_month": Sales.get_revenue_by_period("month", start_date, end_date),
            "top_products": Sales.get_top_products(10, "revenue"),
        }
    elif report_type == "demand_analysis":
        return {
            "report_type": report_type,
            "generated_at": datetime.utcnow().isoformat(),
            "top_by_units": Sales.get_top_products(10, "units"),
            "trends": Sales.get_demand_trends(100),
        }
    elif report_type == "pricing_summary":
        conn = get_db()
        try:
            predictions = conn.execute(
                """SELECT pp.*, p.name AS product_name
                   FROM pricing_predictions pp
                   JOIN products p ON p.id = pp.product_id
                   ORDER BY pp.created_at DESC LIMIT 100"""
            ).fetchall()
            price_changes = conn.execute(
                """SELECT ph.*, p.name AS product_name
                   FROM price_history ph
                   JOIN products p ON p.id = ph.product_id
                   ORDER BY ph.changed_at DESC LIMIT 100"""
            ).fetchall()
        finally:
            conn.close()
        return {
            "report_type": report_type,
            "generated_at": datetime.utcnow().isoformat(),
            "recent_predictions": [dict(r) for r in predictions],
            "price_changes": [dict(r) for r in price_changes],
        }
    elif report_type == "competitor_analysis":
        conn = get_db()
        try:
            rows = conn.execute("""
                SELECT
                    cp.product_id, p.name AS product_name, p.current_price AS our_price,
                    cp.competitor_name, cp.price AS competitor_price,
                    (p.current_price - cp.price) AS price_diff,
                    cp.updated_at
                FROM competitor_prices cp
                JOIN products p ON p.id = cp.product_id
                ORDER BY ABS(p.current_price - cp.price) DESC
            """).fetchall()
        finally:
            conn.close()
        return {
            "report_type": report_type,
            "generated_at": datetime.utcnow().isoformat(),
            "competitor_comparison": [dict(r) for r in rows],
        }
    else:
        return {
            "report_type": report_type,
            "generated_at": datetime.utcnow().isoformat(),
            "dashboard": Sales.get_dashboard_stats(),
        }
