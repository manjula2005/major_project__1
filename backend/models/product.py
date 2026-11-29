from database import get_db


class Product:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    @classmethod
    def get_all(cls, active_only: bool = True):
        conn = get_db()
        try:
            query = "SELECT * FROM products"
            params = []
            if active_only:
                query += " WHERE is_active = 1"
            query += " ORDER BY name"
            rows = conn.execute(query, params).fetchall()
            return [cls._from_row(r) for r in rows]
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, product_id: int):
        conn = get_db()
        try:
            row = conn.execute(
                "SELECT * FROM products WHERE id = ?", (product_id,)
            ).fetchone()
            return cls._from_row(row) if row else None
        finally:
            conn.close()

    @classmethod
    def create(cls, name, category, current_price, cost_price,
               sku=None, min_price=None, max_price=None,
               inventory=0, description=None):
        conn = get_db()
        try:
            cur = conn.execute(
                """INSERT INTO products
                   (name, category, sku, current_price, cost_price,
                    min_price, max_price, inventory, description)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (name, category, sku, current_price, cost_price,
                 min_price, max_price, inventory, description),
            )
            conn.commit()
            return cls.get_by_id(cur.lastrowid)
        finally:
            conn.close()

    @classmethod
    def update(cls, product_id: int, **fields):
        allowed = {
            "name", "category", "sku", "current_price", "cost_price",
            "min_price", "max_price", "inventory", "description", "is_active",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return cls.get_by_id(product_id)
        updates["updated_at"] = "datetime('now')"
        set_clause = ", ".join(
            f"{k} = datetime('now')" if k == "updated_at" else f"{k} = ?"
            for k in updates
        )
        values = [v for k, v in updates.items() if k != "updated_at"]
        values.append(product_id)
        conn = get_db()
        try:
            conn.execute(
                f"UPDATE products SET {set_clause} WHERE id = ?", values
            )
            conn.commit()
            return cls.get_by_id(product_id)
        finally:
            conn.close()

    @classmethod
    def delete(cls, product_id: int):
        """Soft-delete by marking inactive."""
        conn = get_db()
        try:
            conn.execute(
                "UPDATE products SET is_active = 0, updated_at = datetime('now') WHERE id = ?",
                (product_id,),
            )
            conn.commit()
        finally:
            conn.close()

    @classmethod
    def update_price(cls, product_id: int, new_price: float, reason: str = None, changed_by: int = None):
        product = cls.get_by_id(product_id)
        if not product:
            return None
        old_price = product.current_price
        conn = get_db()
        try:
            conn.execute(
                "UPDATE products SET current_price = ?, updated_at = datetime('now') WHERE id = ?",
                (new_price, product_id),
            )
            conn.execute(
                """INSERT INTO price_history (product_id, old_price, new_price, reason, changed_by)
                   VALUES (?, ?, ?, ?, ?)""",
                (product_id, old_price, new_price, reason, changed_by),
            )
            conn.commit()
            return cls.get_by_id(product_id)
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @classmethod
    def _from_row(cls, row):
        return cls(**dict(row))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "sku": self.sku,
            "current_price": self.current_price,
            "cost_price": self.cost_price,
            "min_price": self.min_price,
            "max_price": self.max_price,
            "inventory": self.inventory,
            "description": self.description,
            "is_active": bool(self.is_active),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
