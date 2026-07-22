import sqlite3
import unittest

from app.repositories.brand_repository import BrandRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.product_repository import ProductRepository
from app.services.product_import_service import build_bulk_import_template, parse_products_from_csv_bytes


class BulkProductImportTests(unittest.TestCase):
    def test_parse_products_from_csv(self):
        payload = (
            "category_id,name,slug,price,images\n"
            "1,Test Product,test-product,100000,img1.jpg;img2.jpg\n"
        ).encode("utf-8")

        result = parse_products_from_csv_bytes(payload, "products.csv")

        self.assertEqual(result["imported_rows"], 1)
        self.assertEqual(result["products"][0]["product"]["name"], "Test Product")
        self.assertEqual(result["products"][0]["product"]["images"], ["img1.jpg", "img2.jpg"])

    def test_parse_products_from_csv_with_optional_fields(self):
        payload = (
            "category_id,name,slug,price,stock,rating\n"
            "2,Another Product,another-product,50000,10,4.8\n"
        ).encode("utf-8")

        result = parse_products_from_csv_bytes(payload, "products.csv")

        self.assertEqual(result["imported_rows"], 1)
        self.assertEqual(result["products"][0]["product"]["slug"], "another-product")
        self.assertEqual(result["products"][0]["product"]["stock"], 10)
        self.assertEqual(result["products"][0]["product"]["rating"], 4.8)


class BulkImportTemplateTests(unittest.TestCase):
    def test_sample_template_imports_successfully_with_seeded_lookup_values(self):
        category_repo = CategoryRepository()
        brand_repo = BrandRepository()

        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        category_repo._conn = conn
        brand_repo._conn = conn

        conn.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, slug TEXT, description TEXT, image TEXT)")
        conn.execute("CREATE TABLE brands (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, description TEXT)")
        conn.execute("INSERT INTO categories (name, slug, description, image) VALUES (?, ?, ?, ?)", ("Sữa rửa mặt", "sua-rua-mat", "Cleanser", None))
        conn.execute("INSERT INTO brands (name, description) VALUES (?, ?)", ("Lua Cosmetics", "Default brand"))
        conn.commit()

        template = build_bulk_import_template()
        result = parse_products_from_csv_bytes(template, "products.csv", category_repo=category_repo, brand_repo=brand_repo)

        self.assertEqual(result["failed_rows"], 0)
        self.assertEqual(result["total_rows"], 1)
        self.assertEqual(result["imported_rows"], 1)
        self.assertEqual(result["products"][0]["product"]["category_id"], 1)
        self.assertEqual(result["products"][0]["product"]["brand_id"], 1)
        self.assertEqual(result["products"][0]["product"]["usage"], "Apply to wet skin, massage gently, then rinse.")
        self.assertEqual(result["products"][0]["product"]["images"], [
            "https://images.unsplash.com/photo-1571875257727-256c39da42af?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=800&q=80",
        ])

    def test_images_column_is_supported_in_csv(self):
        payload = (
            "name,slug,category_id,brand_id,price,images\n"
            "Test Product,test-product,1,1,100000,https://a.com/img1.jpg|https://a.com/img2.jpg\n"
        ).encode("utf-8")

        result = parse_products_from_csv_bytes(payload, "products.csv")

        self.assertEqual(result["imported_rows"], 1)
        self.assertEqual(result["products"][0]["product"]["images"], ["https://a.com/img1.jpg", "https://a.com/img2.jpg"])
        self.assertEqual(result["products"][0]["product"]["is_featured"], 1)
        self.assertEqual(result["products"][0]["product"]["is_best_seller"], 1)
        self.assertEqual(result["products"][0]["product"]["is_new"], 0)


class AdminCategoryBrandSearchTests(unittest.TestCase):
    def test_search_admin_categories_by_query(self):
        from app.repositories.category_repository import CategoryRepository

        repo = CategoryRepository()
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        repo._conn = conn

        conn.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, slug TEXT, description TEXT)")
        conn.execute("INSERT INTO categories (name, slug, description) VALUES (?, ?, ?)", ("Kem Chống Nắng", "kem-chong-nang", "Sun care"))
        conn.execute("INSERT INTO categories (name, slug, description) VALUES (?, ?, ?)", ("Sữa Rửa Mặt", "sua-rua-mat", "Cleanser"))
        conn.commit()

        items = repo.search_admin(q="kem")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["slug"], "kem-chong-nang")
        self.assertEqual(repo.count_search_admin(q="kem"), 1)

    def test_search_admin_brands_by_query(self):
        from app.repositories.brand_repository import BrandRepository

        repo = BrandRepository()
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        repo._conn = conn

        conn.execute("CREATE TABLE brands (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, description TEXT)")
        conn.execute("INSERT INTO brands (name, description) VALUES (?, ?)", ("L'Oréal", "Beauty brand"))
        conn.execute("INSERT INTO brands (name, description) VALUES (?, ?)", ("Maybelline", "Makeup brand"))
        conn.commit()

        items = repo.search_admin(q="l'oréal")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["name"], "L'Oréal")
        self.assertEqual(repo.count_search_admin(q="l'oréal"), 1)


class AdminProductSearchTests(unittest.TestCase):
    def test_search_admin_products_filters_by_text_and_ids(self):
        repo = ProductRepository()
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        repo._conn = conn

        conn.execute(
            """
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER,
                brand_id INTEGER,
                name TEXT,
                slug TEXT,
                short_description TEXT,
                description TEXT,
                price INTEGER,
                created_at DATETIME
            )
            """
        )
        conn.execute(
            "INSERT INTO products (category_id, brand_id, name, slug, short_description, description, price, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (1, 2, "Glow Serum", "glow-serum", "Brightening", "A serum", 120000, "2024-01-01"),
        )
        conn.execute(
            "INSERT INTO products (category_id, brand_id, name, slug, short_description, description, price, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (1, 3, "Hydra Cleanser", "hydra-cleanser", "Gentle", "A cleanser", 80000, "2024-01-02"),
        )
        conn.commit()

        products = repo.search_admin_products(q="serum", category_id=1, brand_id=2)

        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["name"], "Glow Serum")
        self.assertEqual(repo.count_search_admin_products(q="serum", category_id=1, brand_id=2), 1)


if __name__ == "__main__":
    unittest.main()
