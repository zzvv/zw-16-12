CREATE DATABASE IF NOT EXISTS wms_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE wms_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    real_name VARCHAR(50),
    phone VARCHAR(20),
    role ENUM('admin','warehouse_keeper','picker','finance') DEFAULT 'warehouse_keeper',
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS warehouse_areas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(50) NOT NULL,
    zone ENUM('receiving','storage','picking','packing','shipping','cold','dangerous') NOT NULL,
    parent_id INT,
    x_coord INT DEFAULT 0,
    y_coord INT DEFAULT 0,
    width INT DEFAULT 1,
    height INT DEFAULT 1,
    capacity INT DEFAULT 100,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_id) REFERENCES warehouse_areas(id)
);

CREATE TABLE IF NOT EXISTS skus (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    barcode VARCHAR(50) UNIQUE,
    category VARCHAR(50),
    spec VARCHAR(100),
    unit VARCHAR(20) DEFAULT '件',
    weight_kg DECIMAL(10,3) DEFAULT 0,
    shelf_life_days INT DEFAULT 0,
    warning_days INT DEFAULT 7,
    low_stock_threshold INT DEFAULT 10,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS inventory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sku_id INT NOT NULL,
    location_id INT NOT NULL,
    batch_no VARCHAR(50) NOT NULL,
    quantity INT DEFAULT 0,
    available_qty INT DEFAULT 0,
    locked_qty INT DEFAULT 0,
    production_date DATETIME,
    expiry_date DATETIME,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (sku_id) REFERENCES skus(id),
    FOREIGN KEY (location_id) REFERENCES warehouse_areas(id),
    UNIQUE KEY uk_sku_loc_batch (sku_id, location_id, batch_no)
);

CREATE TABLE IF NOT EXISTS inbound_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE,
    order_type ENUM('purchase','return','transfer_in','adjustment') NOT NULL,
    supplier VARCHAR(100),
    reference_no VARCHAR(50),
    total_qty INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending',
    operator_id INT,
    remark TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,
    FOREIGN KEY (operator_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS inbound_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    inbound_id INT NOT NULL,
    sku_id INT NOT NULL,
    location_id INT,
    batch_no VARCHAR(50),
    expected_qty INT DEFAULT 0,
    actual_qty INT DEFAULT 0,
    production_date DATETIME,
    expiry_date DATETIME,
    status VARCHAR(20) DEFAULT 'pending',
    FOREIGN KEY (inbound_id) REFERENCES inbound_orders(id),
    FOREIGN KEY (sku_id) REFERENCES skus(id),
    FOREIGN KEY (location_id) REFERENCES warehouse_areas(id)
);

CREATE TABLE IF NOT EXISTS outbound_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE,
    order_type ENUM('sales','return_out','transfer_out','scrap') NOT NULL,
    customer VARCHAR(100),
    reference_no VARCHAR(50),
    total_qty INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending',
    operator_id INT,
    remark TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,
    FOREIGN KEY (operator_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS outbound_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    outbound_id INT NOT NULL,
    sku_id INT NOT NULL,
    location_id INT,
    batch_no VARCHAR(50),
    expected_qty INT DEFAULT 0,
    actual_qty INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending',
    FOREIGN KEY (outbound_id) REFERENCES outbound_orders(id),
    FOREIGN KEY (sku_id) REFERENCES skus(id),
    FOREIGN KEY (location_id) REFERENCES warehouse_areas(id)
);

CREATE TABLE IF NOT EXISTS pick_waves (
    id INT AUTO_INCREMENT PRIMARY KEY,
    wave_no VARCHAR(50) NOT NULL UNIQUE,
    picker_id INT,
    total_orders INT DEFAULT 0,
    total_skus INT DEFAULT 0,
    total_qty INT DEFAULT 0,
    status ENUM('pending','picking','completed','cancelled') DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    started_at DATETIME,
    completed_at DATETIME,
    FOREIGN KEY (picker_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS pick_wave_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    wave_id INT NOT NULL,
    outbound_item_id INT NOT NULL,
    sku_id INT NOT NULL,
    location_id INT NOT NULL,
    batch_no VARCHAR(50),
    pick_qty INT DEFAULT 0,
    picked_qty INT DEFAULT 0,
    pick_seq INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending',
    FOREIGN KEY (wave_id) REFERENCES pick_waves(id),
    FOREIGN KEY (outbound_item_id) REFERENCES outbound_items(id),
    FOREIGN KEY (sku_id) REFERENCES skus(id),
    FOREIGN KEY (location_id) REFERENCES warehouse_areas(id)
);

CREATE TABLE IF NOT EXISTS inventory_checks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    check_no VARCHAR(50) NOT NULL UNIQUE,
    check_type VARCHAR(20) DEFAULT 'cycle',
    location_id INT,
    sku_id INT,
    system_qty INT DEFAULT 0,
    actual_qty INT DEFAULT 0,
    diff_qty INT DEFAULT 0,
    operator_id INT,
    status VARCHAR(20) DEFAULT 'pending',
    remark TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,
    FOREIGN KEY (location_id) REFERENCES warehouse_areas(id),
    FOREIGN KEY (sku_id) REFERENCES skus(id),
    FOREIGN KEY (operator_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS stock_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sku_id INT NOT NULL,
    location_id INT NOT NULL,
    batch_no VARCHAR(50),
    change_qty INT DEFAULT 0,
    before_qty INT DEFAULT 0,
    after_qty INT DEFAULT 0,
    biz_type VARCHAR(50),
    biz_no VARCHAR(50),
    operator_id INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sku_id) REFERENCES skus(id),
    FOREIGN KEY (location_id) REFERENCES warehouse_areas(id),
    FOREIGN KEY (operator_id) REFERENCES users(id)
);

-- Initial data
INSERT INTO users (username, password_hash, real_name, phone, role) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '系统管理员', '13800138000', 'admin'),
('keeper1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '库管员张', '13800138001', 'warehouse_keeper'),
('picker1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '拣货员李', '13800138002', 'picker'),
('finance1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '财务王', '13800138003', 'finance');

INSERT INTO warehouse_areas (code, name, zone, x_coord, y_coord, width, height, capacity) VALUES
('A01', '收货区-A01', 'receiving', 1, 1, 2, 2, 200),
('A02', '收货区-A02', 'receiving', 4, 1, 2, 2, 200),
('B01', '存储区-B01', 'storage', 1, 5, 2, 3, 300),
('B02', '存储区-B02', 'storage', 4, 5, 2, 3, 300),
('B03', '存储区-B03', 'storage', 7, 5, 2, 3, 300),
('C01', '拣货区-C01', 'picking', 1, 10, 3, 2, 250),
('C02', '拣货区-C02', 'picking', 5, 10, 3, 2, 250),
('D01', '包装区-D01', 'packing', 1, 14, 2, 1, 100),
('E01', '发货区-E01', 'shipping', 4, 14, 2, 1, 150),
('F01', '冷链区-F01', 'cold', 8, 1, 1, 3, 100),
('F02', '冷链区-F02', 'cold', 8, 5, 1, 3, 100);

INSERT INTO skus (code, name, barcode, category, spec, unit, weight_kg, shelf_life_days, warning_days, low_stock_threshold) VALUES
('SKU001', '无线蓝牙耳机', '6901234567890', '数码', '白色/降噪', '件', '0.120', 730, 30, 50),
('SKU002', '机械键盘', '6901234567891', '数码', '87键/青轴', '件', '0.850', 0, 7, 30),
('SKU003', 'Type-C数据线', '6901234567892', '数码', '1.5m/快充', '件', '0.050', 0, 7, 100),
('SKU004', '坚果礼盒', '6901234567893', '食品', '1.2kg混合', '盒', '1.500', 180, 15, 40),
('SKU005', '纯牛奶', '6901234567894', '食品', '250ml*12', '箱', '3.200', 180, 7, 80),
('SKU006', '抽纸', '6901234567895', '日用品', '3层120抽*6', '提', '0.400', 1095, 30, 60),
('SKU007', '洗衣液', '6901234567896', '日用品', '3kg瓶装', '瓶', '3.100', 730, 30, 25),
('SKU008', '维生素C片', '6901234567897', '保健品', '100片/瓶', '瓶', '0.080', 730, 60, 35),
('SKU009', '进口红酒', '6901234567898', '酒水', '750ml/瓶', '瓶', '1.200', 3650, 90, 20),
('SKU010', '冻虾仁', '6901234567899', '生鲜', '500g/袋', '袋', '0.550', 365, 7, 45),
('SKU011', '无线充电器', '6901234567900', '数码', '15W快充', '件', '0.080', 0, 7, 40),
('SKU012', '手机支架', '6901234567901', '数码', '折叠款', '件', '0.120', 0, 7, 50),
('SKU013', '收纳盒', '6901234567902', '日用品', '大号/透明', '个', '0.350', 3650, 30, 30);

INSERT INTO inventory (sku_id, location_id, batch_no, quantity, available_qty, locked_qty, production_date, expiry_date) VALUES
(1, 3, 'B20240601', 120, 120, 0, '2024-06-01', '2026-06-01'),
(1, 4, 'B20240515', 80, 80, 0, '2024-05-15', '2026-05-15'),
(2, 3, 'B20240610', 45, 20, 25, '2024-06-10', NULL),
(3, 5, 'B20240620', 300, 300, 0, '2024-06-20', NULL),
(4, 3, 'B20240501', 50, 25, 25, '2024-05-01', '2024-11-01'),
(5, 10, 'B20240605', 200, 200, 0, '2024-06-05', '2024-12-05'),
(6, 4, 'B20240301', 150, 150, 0, '2024-03-01', '2027-03-01'),
(7, 5, 'B20240615', 80, 15, 65, '2024-06-15', '2026-06-15'),
(8, 3, 'B20240101', 60, 60, 0, '2024-01-01', '2026-01-01'),
(9, 4, 'B20230101', 24, 12, 12, '2023-01-01', '2033-01-01'),
(10, 11, 'B20240601', 40, 40, 0, '2024-06-01', '2025-06-01');
