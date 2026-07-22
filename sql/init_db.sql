PRAGMA foreign_keys = ON;

--------------------------------------------------
-- Danh mục
--------------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    description TEXT,
    image TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

--------------------------------------------------
-- Thương hiệu
--------------------------------------------------
CREATE TABLE IF NOT EXISTS brands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT
);

--------------------------------------------------
-- Sản phẩm
--------------------------------------------------
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    category_id INTEGER NOT NULL,
    brand_id INTEGER,

    name TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,

    short_description TEXT,
    description TEXT,

    ingredients TEXT,
    usage TEXT,

    origin TEXT,
    skin_type TEXT,
    volume TEXT,

    price INTEGER NOT NULL,
    original_price INTEGER,

    stock INTEGER DEFAULT 0,

    rating REAL DEFAULT 5,
    review_count INTEGER DEFAULT 0,

    discount_percent INTEGER DEFAULT 0,

    images TEXT,

    is_featured INTEGER DEFAULT 0,
    is_best_seller INTEGER DEFAULT 0,
    is_new INTEGER DEFAULT 0,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (category_id) REFERENCES categories(id),
    FOREIGN KEY (brand_id) REFERENCES brands(id)
);

--------------------------------------------------
-- Hình ảnh sản phẩm
--------------------------------------------------
CREATE TABLE IF NOT EXISTS product_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    product_id INTEGER NOT NULL,

    image TEXT NOT NULL,

    sort_order INTEGER DEFAULT 0,

    FOREIGN KEY(product_id) REFERENCES products(id)
);

--------------------------------------------------
-- Công dụng nổi bật
--------------------------------------------------
CREATE TABLE IF NOT EXISTS product_features (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    product_id INTEGER NOT NULL,

    feature TEXT NOT NULL,

    sort_order INTEGER DEFAULT 0,

    FOREIGN KEY(product_id) REFERENCES products(id)
);

--------------------------------------------------
-- Thành phần
--------------------------------------------------
CREATE TABLE IF NOT EXISTS product_ingredients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    product_id INTEGER NOT NULL,

    ingredient TEXT NOT NULL,

    FOREIGN KEY(product_id) REFERENCES products(id)
);

--------------------------------------------------
-- Hướng dẫn sử dụng
--------------------------------------------------
CREATE TABLE IF NOT EXISTS product_usages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    product_id INTEGER NOT NULL,

    instruction TEXT NOT NULL,

    sort_order INTEGER DEFAULT 0,

    FOREIGN KEY(product_id) REFERENCES products(id)
);

--------------------------------------------------
-- Thông số chi tiết
--------------------------------------------------
CREATE TABLE IF NOT EXISTS product_specifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    product_id INTEGER NOT NULL,

    spec_key TEXT NOT NULL,
    spec_value TEXT NOT NULL,

    sort_order INTEGER DEFAULT 0,

    FOREIGN KEY(product_id) REFERENCES products(id)
);

--------------------------------------------------
-- Đánh giá
--------------------------------------------------
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    product_id INTEGER NOT NULL,

    customer_name TEXT,

    rating INTEGER,

    comment TEXT,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(product_id) REFERENCES products(id)
);

--------------------------------------------------
-- Users
--------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    is_admin INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

INSERT OR IGNORE INTO users (name, username, password, is_admin) VALUES
('Admin', 'admin', '$2b$12$u8zupzLqTmwp3G9y7I.DMOFVg6kXSH1pdwCL6Usr7ltUzF640Ksxi', 1);

-- Init Categories
INSERT OR IGNORE INTO categories (name, slug, description, image) VALUES
('Kem chống nắng', 'kem-chong-nang', 'Các sản phẩm kem chống nắng', NULL),
('Sữa rửa mặt', 'sua-rua-mat', 'Các sản phẩm sữa rửa mặt', NULL),
('Serum', 'serum', 'Các loại serum chăm sóc da', NULL),
('Kem dưỡng', 'kem-duong', 'Các sản phẩm kem dưỡng da', NULL),
('Son môi', 'son-moi', 'Các loại son môi', NULL),
('Cushion', 'cushion', 'Các sản phẩm cushion', NULL),
('Phấn phủ', 'phan-phu', 'Các loại phấn phủ', NULL),
('Nước tẩy trang', 'nuoc-tay-trang', 'Các sản phẩm nước tẩy trang', NULL),
('Toner', 'toner', 'Các loại toner', NULL),
('Mặt nạ', 'mat-na', 'Các sản phẩm mặt nạ', NULL);

--------------------------------------------------
-- Brands seed
--------------------------------------------------
-- INSERT OR IGNORE INTO brands (name, description) VALUES
-- ('Lua Cosmetics', 'Brand mẫu cho dữ liệu khởi tạo');

-- delete brands name 'Lua Cosmetics'
-- DELETE FROM brands WHERE name = 'Lua Cosmetics'; 

--------------------------------------------------
-- Orders
--------------------------------------------------
-- | API Value | UI           |
-- | --------- | ------------ |
-- | pending   | Chờ xác nhận |
-- | confirmed | Đã xác nhận  |
-- | shipping  | Đang giao    |
-- | completed | Hoàn thành   |
-- | cancelled | Đã hủy       |
CREATE TABLE IF NOT EXISTS orders (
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
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,

    product_name TEXT NOT NULL,
    product_image TEXT NOT NULL,
    product_price INTEGER NOT NULL,

    quantity INTEGER NOT NULL,
    subtotal INTEGER NOT NULL,

    FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_order_items_order_id
ON order_items(order_id);

CREATE INDEX IF NOT EXISTS idx_orders_status
ON orders(status);

CREATE INDEX IF NOT EXISTS idx_orders_created_at
ON orders(created_at);