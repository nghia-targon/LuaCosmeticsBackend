import sqlite3
import unittest

from app.repositories import order_repository as order_repo_module
from app.repositories.order_repository import OrderRepository


class OrderStockValidationTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute(
            """
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                slug TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                brand_id INTEGER,
                stock INTEGER DEFAULT 0,
                price INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                province TEXT NOT NULL,
                district TEXT NOT NULL,
                ward TEXT NOT NULL,
                street_address TEXT NOT NULL,
                payment_method TEXT NOT NULL DEFAULT 'cod',
                subtotal INTEGER NOT NULL,
                shipping_fee INTEGER NOT NULL DEFAULT 30000,
                total_amount INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                product_image TEXT NOT NULL,
                product_price INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                subtotal INTEGER NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE CASCADE
            )
            """
        )
        self.conn.execute(
            "INSERT INTO products (name, slug, category_id, brand_id, stock, price) VALUES (?, ?, ?, ?, ?, ?)",
            ("Glow Serum", "glow-serum", 1, 1, 2, 120000),
        )
        self.conn.commit()
        order_repo_module.get_connection = lambda: self.conn

    def test_rejects_order_when_quantity_exceeds_stock_and_rolls_back(self):
        repo = OrderRepository()
        payload = {
            "customer_name": "Alice",
            "phone": "0900000000",
            "email": "alice@example.com",
            "province": "HCM",
            "district": "District 1",
            "ward": "Ward 1",
            "street_address": "123 Main",
            "payment_method": "cod",
            "subtotal": 120000,
            "shipping_fee": 30000,
            "total_amount": 150000,
            "items": [
                {
                    "product_id": 1,
                    "product_name": "Glow Serum",
                    "product_image": "https://example.com/a.jpg",
                    "product_price": 120000,
                    "quantity": 3,
                    "subtotal": 360000,
                }
            ],
        }

        with self.assertRaises(ValueError) as cm:
            repo.create_order(payload)

        self.assertEqual(str(cm.exception), "The requested quantity exceeds the available stock.")
        self.assertEqual(self.conn.execute("SELECT COUNT(*) AS total FROM orders").fetchone()["total"], 0)
        self.assertEqual(self.conn.execute("SELECT stock FROM products WHERE id = 1").fetchone()["stock"], 2)

    def test_deducts_stock_after_successful_order_creation(self):
        repo = OrderRepository()
        payload = {
            "customer_name": "Bob",
            "phone": "0900000001",
            "email": "bob@example.com",
            "province": "HCM",
            "district": "District 2",
            "ward": "Ward 2",
            "street_address": "456 Main",
            "payment_method": "cod",
            "subtotal": 240000,
            "shipping_fee": 30000,
            "total_amount": 270000,
            "items": [
                {
                    "product_id": 1,
                    "product_name": "Glow Serum",
                    "product_image": "https://example.com/a.jpg",
                    "product_price": 120000,
                    "quantity": 2,
                    "subtotal": 240000,
                }
            ],
        }

        order = repo.create_order(payload)

        self.assertIsNotNone(order)
        self.assertEqual(order["items"][0]["quantity"], 2)
        self.assertEqual(self.conn.execute("SELECT stock FROM products WHERE id = 1").fetchone()["stock"], 0)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) AS total FROM orders").fetchone()["total"], 1)
