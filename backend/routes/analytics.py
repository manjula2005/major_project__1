from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models.sales import Sales

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.route("/sales", methods=["GET"])
@jwt_required()
def sales():
    product_id = request.args.get("product_id")
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    limit = int(request.args.get("limit", 100))

    records = Sales.get_sales(
        product_id=int(product_id) if product_id else None,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )
    return jsonify({"sales": records, "count": len(records)}), 200


@analytics_bp.route("/revenue", methods=["GET"])
@jwt_required()
def revenue():
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    period = request.args.get("period", "day")  # day | week | month

    summary = Sales.get_revenue_summary(start_date=start_date, end_date=end_date)
    by_period = Sales.get_revenue_by_period(period=period, start_date=start_date, end_date=end_date)

    return jsonify({
        "summary": summary,
        "by_period": by_period,
        "period": period,
    }), 200


@analytics_bp.route("/demand-trends", methods=["GET"])
@jwt_required()
def demand_trends():
    limit = int(request.args.get("limit", 30))
    top_products = Sales.get_top_products(limit=10, metric="units")
    trends = Sales.get_demand_trends(limit=limit)
    return jsonify({"trends": trends, "top_products": top_products}), 200


@analytics_bp.route("/dashboard-stats", methods=["GET"])
@jwt_required()
def dashboard_stats():
    stats = Sales.get_dashboard_stats()
    top_products = Sales.get_top_products(limit=5, metric="revenue")
    stats["top_products"] = top_products
    return jsonify({"stats": stats}), 200
