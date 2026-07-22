from typing import Dict, List, Optional

from app.db import get_connection


class OrderRepository:
    def __init__(self):
        self._conn = get_connection()

    def create_order(self, payload: Dict) -> Dict:
        cursor = self._conn.cursor()
        try:
            cursor.execute("BEGIN IMMEDIATE")

            items = payload.get("items") or []
            if not items:
                raise ValueError("Order must contain at least one item")

            for it in items:
                product_id = it.get("product_id")
                quantity = it.get("quantity") or 0

                if product_id is None:
                    raise ValueError("Each item must include a product_id")
                if quantity <= 0:
                    raise ValueError("Quantity must be greater than zero")

                cursor.execute("SELECT stock FROM products WHERE id = ?", (product_id,))
                product_row = cursor.fetchone()
                if not product_row:
                    raise ValueError("Product not found")

                available_stock = int(product_row["stock"])
                if quantity > available_stock:
                    raise ValueError("The requested quantity exceeds the available stock.")

                cursor.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?",
                    (quantity, product_id, quantity),
                )
                if cursor.rowcount != 1:
                    raise ValueError("The requested quantity exceeds the available stock.")

            cursor.execute(
                """
                INSERT INTO orders (
                    customer_name, phone, email, province, district, ward, street_address,
                    payment_method, subtotal, shipping_fee, total_amount, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.get("customer_name"),
                    payload.get("phone"),
                    payload.get("email"),
                    payload.get("province"),
                    payload.get("district"),
                    payload.get("ward"),
                    payload.get("street_address"),
                    payload.get("payment_method", "cod"),
                    payload.get("subtotal"),
                    payload.get("shipping_fee", 30000),
                    payload.get("total_amount"),
                    payload.get("status", "pending"),
                ),
            )
            order_id = cursor.lastrowid

            for it in items:
                cursor.execute(
                    """
                    INSERT INTO order_items (
                        order_id, product_id, product_name, product_image, product_price, quantity, subtotal
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        it.get("product_id"),
                        it.get("product_name"),
                        it.get("product_image"),
                        it.get("product_price"),
                        it.get("quantity"),
                        it.get("subtotal"),
                    ),
                )

            self._conn.commit()
            return self.get_order(order_id)
        except Exception:
            self._conn.rollback()
            raise

    def get_order(self, order_id: int) -> Dict:
        cursor = self._conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        row = cursor.fetchone()
        if not row:
            return None
        order = dict(row)
        cursor.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,))
        items = [dict(r) for r in cursor.fetchall()]
        order["items"] = items
        return order

    def update_status(self, order_id: int, status: str) -> Dict:
        cursor = self._conn.cursor()
        cursor.execute(
            "UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (status, order_id),
        )
        self._conn.commit()
        return self.get_order(order_id)

    def update_order(self, order_id: int, payload: Dict) -> Optional[Dict]:
        fields = []
        values = []
        for key in [
            "customer_name",
            "phone",
            "email",
            "province",
            "district",
            "ward",
            "street_address",
            "payment_method",
            "subtotal",
            "shipping_fee",
            "total_amount",
            "status",
        ]:
            if key in payload:
                fields.append(f"{key} = ?")
                values.append(payload[key])

        if not fields:
            return self.get_order(order_id)

        query = f"UPDATE orders SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        values.append(order_id)
        cursor = self._conn.cursor()
        cursor.execute(query, tuple(values))
        self._conn.commit()
        return self.get_order(order_id)

    def delete_order(self, order_id: int) -> bool:
        cursor = self._conn.cursor()
        cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        self._conn.commit()
        return cursor.rowcount > 0

    def list_orders(self, offset: int = 0, limit: int = None) -> List[Dict]:
        cursor = self._conn.cursor()
        query = "SELECT * FROM orders ORDER BY created_at DESC"
        params: List[int] = []
        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)
            if offset:
                query += " OFFSET ?"
                params.append(offset)
        elif offset:
            query += " LIMIT -1 OFFSET ?"
            params.append(offset)
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    def list_orders_with_items(self, offset: int = 0, limit: int = None) -> List[Dict]:
        orders = self.list_orders(offset=offset, limit=limit)
        if not orders:
            return []
        order_ids = [order["id"] for order in orders]
        placeholders = ",".join(["?" for _ in order_ids])
        cursor = self._conn.cursor()
        cursor.execute(
            f"SELECT * FROM order_items WHERE order_id IN ({placeholders}) ORDER BY id",
            tuple(order_ids),
        )
        rows = cursor.fetchall()
        items_by_order = {}
        for row in rows:
            item = dict(row)
            items_by_order.setdefault(item["order_id"], []).append(item)
        for order in orders:
            order["items"] = items_by_order.get(order["id"], [])
        return orders

    def count_orders(self) -> int:
        cursor = self._conn.cursor()
        cursor.execute("SELECT COUNT(*) AS total FROM orders")
        row = cursor.fetchone()
        return int(row["total"]) if row else 0
