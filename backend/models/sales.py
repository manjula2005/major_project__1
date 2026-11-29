from database import get_db


class Sales:
    """Analytics helpers around the sales_records table."""

    @staticmethod
    def add_record(product_id, units_sold, sale_price, revenue, profit,
                   sale_date=None, channel="online"):
        conn = get_db()
        try:
            if sale_date:
                conn.execute(
                    """INSERT INTO sales_records
                       (product_id, units_sold, sale_price, revenue, profit, sale_date, channel)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (product_id, units_sold, sale_price, revenue, profit, sale_date, channel),
                )
            else:
                conn.execute(
                    """INSERT INTO sales_records
                       (product_id, units_sold, sale_price, revenue, profit, channel)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (product_id, units_sold, sale_price, revenue, profit, channel),
                )
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def get_sales(product_id=None, start_date=None, end_date=None, limit=100):
        conn = get_db()
        try:
            query = """
                SELECT sr.*, p.name AS product_name, p.category
                FROM sales_records sr
                JOIN products p ON p.id = sr.product_id
                WHERE 1=1
            """
            params = []
            if product_id:
                query += " AND sr.product_id = ?"
                params.append(product_id)
            if start_date:
                query += " AND sr.sale_date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND sr.sale_date <= ?"
                params.append(end_date)
            query += " ORDER BY sr.sale_date DESC LIMIT ?"
            params.append(limit)
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_revenue_summary(start_date=None, end_date=None):
        conn = get_db()
        try:
            query = """
                SELECT
                    SUM(revenue)    AS total_revenue,
                    SUM(profit)     AS total_profit,
                    SUM(units_sold) AS total_units,
                    COUNT(*)        AS num_transactions,
                    AVG(sale_price) AS avg_sale_price
                FROM sales_records
                WHERE 1=1
            """
            params = []
            if start_date:
                query += " AND sale_date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND sale_date <= ?"
                params.append(end_date)
            row = conn.execute(query, params).fetchone()
            return dict(row) if row else {}
        finally:
            conn.close()

    @staticmethod
    def get_revenue_by_period(period="day", start_date=None, end_date=None):
        """Group revenue by day / week / month."""
        conn = get_db()
        try:
            if period == "month":
                date_expr = "strftime('%Y-%m', sale_date)"
            elif period == "week":
                date_expr = "strftime('%Y-W%W', sale_date)"
            else:
                date_expr = "sale_date"

            query = f"""
                SELECT
                    {date_expr}      AS period,
                    SUM(revenue)     AS total_revenue,
                    SUM(profit)      AS total_profit,
                    SUM(units_sold)  AS total_units
                FROM sales_records
                WHERE 1=1
            """
            params = []
            if start_date:
                query += " AND sale_date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND sale_date <= ?"
                params.append(end_date)
            query += f" GROUP BY {date_expr} ORDER BY period"
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_demand_trends(limit=30):
        """Return per-product demand trend (units sold over time)."""
        conn = get_db()
        try:
            rows = conn.execute("""
                SELECT
                    p.id            AS product_id,
                    p.name          AS product_name,
                    p.category,
                    sr.sale_date,
                    SUM(sr.units_sold) AS units_sold,
                    AVG(sr.sale_price) AS avg_price
                FROM sales_records sr
                JOIN products p ON p.id = sr.product_id
                GROUP BY p.id, sr.sale_date
                ORDER BY sr.sale_date DESC
                LIMIT ?
            """, (limit,)).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_top_products(limit=10, metric="revenue"):
        allowed = {"revenue": "SUM(revenue)", "units": "SUM(units_sold)", "profit": "SUM(profit)"}
        agg = allowed.get(metric, "SUM(revenue)")
        conn = get_db()
        try:
            rows = conn.execute(f"""
                SELECT
                    p.id            AS product_id,
                    p.name          AS product_name,
                    p.category,
                    {agg}           AS metric_value,
                    SUM(revenue)    AS total_revenue,
                    SUM(units_sold) AS total_units,
                    SUM(profit)     AS total_profit
                FROM sales_records sr
                JOIN products p ON p.id = sr.product_id
                GROUP BY p.id
                ORDER BY metric_value DESC
                LIMIT ?
            """, (limit,)).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_dashboard_stats():
        conn = get_db()
        try:
            stats = {}

            row = conn.execute("""
                SELECT
                    SUM(revenue)    AS total_revenue,
                    SUM(profit)     AS total_profit,
                    SUM(units_sold) AS total_units
                FROM sales_records
            """).fetchone()
            stats.update(dict(row) if row else {})

            row = conn.execute("SELECT COUNT(*) AS total_products FROM products WHERE is_active=1").fetchone()
            stats["total_products"] = row["total_products"] if row else 0

            row = conn.execute("""
                SELECT SUM(revenue) AS revenue_7d
                FROM sales_records
                WHERE sale_date >= date('now', '-7 days')
            """).fetchone()
            stats["revenue_last_7d"] = row["revenue_7d"] if row and row["revenue_7d"] else 0

            row = conn.execute("""
                SELECT COUNT(*) AS predictions_today
                FROM pricing_predictions
                WHERE DATE(created_at) = date('now')
            """).fetchone()
            stats["predictions_today"] = row["predictions_today"] if row else 0

            row = conn.execute("""
                SELECT COUNT(DISTINCT competitor_name) AS num_competitors
                FROM competitor_prices
            """).fetchone()
            stats["num_competitors"] = row["num_competitors"] if row else 0

            return stats
        finally:
            conn.close()
