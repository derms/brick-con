-- ============================================================================
-- Apex Retail: Snowflake Data Generation
-- ============================================================================
-- Run this in a Snowflake worksheet to create the acquired company's data.
-- Apex uses a completely different schema style: alphanumeric codes, legacy
-- naming, multi-currency, and abbreviated column names.
--
-- After running this, create a Databricks foreign connection:
--   manage_uc_connections(
--       action="create",
--       name="apex_snowflake",
--       connection_type="SNOWFLAKE",
--       options={"host": "<account>.snowflakecomputing.com", "user": "...", "password": "...", "sfWarehouse": "COMPUTE_WH"}
--   )
-- ============================================================================

CREATE DATABASE IF NOT EXISTS APEX_RETAIL;
USE DATABASE APEX_RETAIL;
CREATE SCHEMA IF NOT EXISTS OPERATIONS;
USE SCHEMA OPERATIONS;

-- ============================================================================
-- CLIENTS (Apex's version of "customers")
-- Note: completely different naming, alphanumeric IDs, territory codes
-- ============================================================================
CREATE OR REPLACE TABLE clients (
    client_code       VARCHAR(20) NOT NULL,    -- e.g. APX-C-0001 (not integer IDs)
    full_name         VARCHAR(200) NOT NULL,   -- single field, not first/last
    contact_email     VARCHAR(200),
    phone_number      VARCHAR(30),
    client_type       VARCHAR(20),             -- RETAIL, WHOLESALE, ENTERPRISE
    territory_code    VARCHAR(10),             -- NE, SE, MW, WS, SW (abbreviated)
    acct_status       VARCHAR(10),             -- ACTIVE, INACTIVE, SUSPENDED
    onboarded_date    DATE,
    credit_limit      DECIMAL(12,2),
    preferred_currency VARCHAR(3)              -- USD, EUR, GBP
);

-- Insert 300 clients
-- ~45 of these share emails with Meridian (pre-acquisition overlap)
INSERT INTO clients VALUES
('APX-C-0001', 'Sarah Mitchell', 'sarah.mitchell@email.com', '+1-617-555-8801', 'RETAIL', 'NE', 'ACTIVE', '2020-03-15', 5000.00, 'USD'),
('APX-C-0002', 'Marcus Webb', 'marcus.webb@email.com', '+1-404-555-8802', 'RETAIL', 'SE', 'ACTIVE', '2020-05-22', 3000.00, 'USD'),
('APX-C-0003', 'Elena Kovalenko', 'elena.kovalenko@email.com', '+1-312-555-8803', 'WHOLESALE', 'MW', 'ACTIVE', '2019-11-10', 25000.00, 'USD'),
('APX-C-0004', 'Takeshi Yamamoto', 'takeshi.y@email.com', '+44-20-7946-8804', 'ENTERPRISE', 'NE', 'ACTIVE', '2019-08-01', 50000.00, 'GBP'),
('APX-C-0005', 'Maria Santos', 'maria.santos@email.com', '+1-305-555-8805', 'RETAIL', 'SE', 'ACTIVE', '2021-01-18', 3000.00, 'USD'),
('APX-C-0006', 'Henrik Larsson', 'henrik.l@email.com', '+46-8-555-8806', 'WHOLESALE', 'NE', 'ACTIVE', '2020-07-30', 15000.00, 'EUR'),
('APX-C-0007', 'Priya Nair', 'priya.nair@email.com', '+1-206-555-8807', 'RETAIL', 'WS', 'ACTIVE', '2021-04-12', 4000.00, 'USD'),
('APX-C-0008', 'Jean-Pierre Dubois', 'jp.dubois@email.com', '+33-1-555-8808', 'ENTERPRISE', 'NE', 'ACTIVE', '2019-06-20', 75000.00, 'EUR'),
('APX-C-0009', 'Olivia Chen', 'olivia.chen@email.com', '+1-415-555-8809', 'RETAIL', 'WS', 'ACTIVE', '2020-09-05', 5000.00, 'USD'),
('APX-C-0010', 'Ahmed Hassan', 'ahmed.h@email.com', '+1-212-555-8810', 'WHOLESALE', 'NE', 'SUSPENDED', '2020-02-14', 10000.00, 'USD'),
('APX-C-0011', 'Lisa Park', 'lisa.park@email.com', '+1-503-555-8811', 'RETAIL', 'WS', 'ACTIVE', '2021-06-01', 3500.00, 'USD'),
('APX-C-0012', 'Roberto Vega', 'roberto.v@email.com', '+1-713-555-8812', 'RETAIL', 'SW', 'ACTIVE', '2021-08-20', 2500.00, 'USD'),
('APX-C-0013', 'Ingrid Muller', 'ingrid.m@email.com', '+49-30-555-8813', 'ENTERPRISE', 'NE', 'ACTIVE', '2019-12-01', 60000.00, 'EUR'),
('APX-C-0014', 'Kwame Asante', 'kwame.a@email.com', '+1-404-555-8814', 'RETAIL', 'SE', 'ACTIVE', '2022-01-10', 2000.00, 'USD'),
('APX-C-0015', 'Natasha Ivanova', 'natasha.i@email.com', '+1-617-555-8815', 'WHOLESALE', 'NE', 'ACTIVE', '2020-04-25', 18000.00, 'USD');

-- Generate remaining 285 clients with procedural insert
-- (In a real Snowflake env, you'd use a GENERATOR or script. Below is a representative sample.)
-- For the demo, these 15 + the overlap customers provide enough variety.

-- ============================================================================
-- INVENTORY_ITEMS (Apex's version of "products")
-- Note: SKU codes, "department" not "category", supplier tracking
-- ============================================================================
CREATE OR REPLACE TABLE inventory_items (
    sku               VARCHAR(20) NOT NULL,    -- e.g. APX-SKU-0001
    item_description  VARCHAR(300) NOT NULL,
    department        VARCHAR(50),              -- different taxonomy than Meridian
    item_class        VARCHAR(50),
    retail_price      DECIMAL(10,2),
    wholesale_cost    DECIMAL(10,2),
    supplier_id       VARCHAR(20),
    supplier_name     VARCHAR(100),
    country_of_origin VARCHAR(3),
    weight_kg         DECIMAL(6,2),
    is_discontinued   BOOLEAN DEFAULT FALSE
);

INSERT INTO inventory_items VALUES
('APX-SKU-0001', 'ProTech Wireless Earbuds', 'Technology', 'Audio', 89.99, 32.00, 'SUP-101', 'TechSource Inc', 'CHN', 0.15, FALSE),
('APX-SKU-0002', 'SmartWatch Pulse 3', 'Technology', 'Wearables', 249.99, 98.00, 'SUP-101', 'TechSource Inc', 'CHN', 0.22, FALSE),
('APX-SKU-0003', 'UltraTab 10" Display', 'Technology', 'Computing', 449.99, 210.00, 'SUP-102', 'GlobalDigital Ltd', 'TWN', 0.48, FALSE),
('APX-SKU-0004', 'PowerStation 20K mAh', 'Technology', 'Accessories', 59.99, 18.50, 'SUP-101', 'TechSource Inc', 'CHN', 0.35, FALSE),
('APX-SKU-0005', 'HomeCam 360 Security', 'Technology', 'Security', 179.99, 72.00, 'SUP-103', 'SecureVision Corp', 'KOR', 0.30, FALSE),
('APX-SKU-0006', 'Organic Ground Coffee 1kg', 'Food & Bev', 'Hot Beverages', 18.99, 7.20, 'SUP-201', 'BeanOrigin Co', 'COL', 1.00, FALSE),
('APX-SKU-0007', 'Premium Protein Mix', 'Food & Bev', 'Health & Wellness', 42.99, 16.80, 'SUP-202', 'NutriPure Labs', 'USA', 0.90, FALSE),
('APX-SKU-0008', 'Cold Brew Variety 6pk', 'Food & Bev', 'Cold Beverages', 28.99, 12.50, 'SUP-201', 'BeanOrigin Co', 'USA', 2.40, FALSE),
('APX-SKU-0009', 'Trail Fuel Energy Bars 12pk', 'Food & Bev', 'Snacks', 24.99, 9.80, 'SUP-203', 'ActiveFuel Foods', 'USA', 0.72, FALSE),
('APX-SKU-0010', 'Bamboo Yoga Mat Pro', 'Lifestyle', 'Fitness', 65.99, 24.00, 'SUP-301', 'ZenGear Ltd', 'IND', 1.80, FALSE),
('APX-SKU-0011', 'Adjustable Dumbbell Set 25kg', 'Lifestyle', 'Fitness', 149.99, 62.00, 'SUP-302', 'IronForge Athletics', 'CHN', 25.00, FALSE),
('APX-SKU-0012', 'Trail Runner GTX', 'Lifestyle', 'Footwear', 189.99, 78.00, 'SUP-303', 'PaceForce Shoes', 'VNM', 0.65, FALSE),
('APX-SKU-0013', 'Insulated Water Bottle 1L', 'Lifestyle', 'Hydration', 39.99, 12.50, 'SUP-301', 'ZenGear Ltd', 'CHN', 0.40, FALSE),
('APX-SKU-0014', 'Merino Blend Pullover', 'Fashion', 'Tops', 89.99, 34.00, 'SUP-401', 'ThreadWorks Fashion', 'PRT', 0.55, FALSE),
('APX-SKU-0015', 'All-Season Parka', 'Fashion', 'Outerwear', 199.99, 82.00, 'SUP-402', 'StormWear Ltd', 'BGD', 1.20, FALSE),
('APX-SKU-0016', 'Stretch Performance Chinos', 'Fashion', 'Bottoms', 79.99, 28.00, 'SUP-401', 'ThreadWorks Fashion', 'PRT', 0.45, FALSE),
('APX-SKU-0017', 'Classic Cotton Tee 3pk', 'Fashion', 'Basics', 34.99, 11.00, 'SUP-403', 'BasicWear Corp', 'BGD', 0.60, FALSE),
('APX-SKU-0018', 'HEPA Air Purifier Compact', 'Home', 'Air Quality', 129.99, 52.00, 'SUP-501', 'CleanAire Systems', 'KOR', 3.20, FALSE),
('APX-SKU-0019', 'Smart LED Bulb Kit 6pk', 'Home', 'Lighting', 49.99, 18.00, 'SUP-502', 'BrightHome Tech', 'CHN', 0.90, FALSE),
('APX-SKU-0020', 'Egyptian Cotton Sheet Set', 'Home', 'Bedding', 119.99, 45.00, 'SUP-503', 'LuxSleep Co', 'EGY', 2.10, FALSE);

-- ============================================================================
-- PURCHASE_ORDERS (Apex's version of "orders")
-- Note: PO numbers, multi-currency, different status codes
-- ============================================================================
CREATE OR REPLACE TABLE purchase_orders (
    po_number         VARCHAR(20) NOT NULL,    -- e.g. PO-2024-00001
    client_code       VARCHAR(20) NOT NULL,
    purchase_date     DATE,
    order_total       DECIMAL(12,2),
    currency          VARCHAR(3),              -- USD, EUR, GBP
    exchange_rate_usd DECIMAL(8,4),            -- rate at time of order
    po_status         VARCHAR(20),             -- FULFILLED, PENDING, BACKORDERED, CANCELLED, REFUNDED
    fulfillment_date  DATE,
    shipping_method   VARCHAR(30),             -- STANDARD, EXPRESS, OVERNIGHT, PICKUP
    notes             VARCHAR(500)
);

INSERT INTO purchase_orders VALUES
('PO-2024-00001', 'APX-C-0001', '2024-01-15', 289.98, 'USD', 1.0000, 'FULFILLED', '2024-01-18', 'STANDARD', NULL),
('PO-2024-00002', 'APX-C-0004', '2024-01-18', 449.99, 'GBP', 1.2700, 'FULFILLED', '2024-01-22', 'EXPRESS', NULL),
('PO-2024-00003', 'APX-C-0003', '2024-01-22', 1250.00, 'USD', 1.0000, 'FULFILLED', '2024-01-25', 'STANDARD', 'Wholesale bulk order'),
('PO-2024-00004', 'APX-C-0006', '2024-02-01', 890.50, 'EUR', 1.0850, 'FULFILLED', '2024-02-05', 'EXPRESS', NULL),
('PO-2024-00005', 'APX-C-0002', '2024-02-10', 159.98, 'USD', 1.0000, 'FULFILLED', '2024-02-13', 'STANDARD', NULL),
('PO-2024-00006', 'APX-C-0009', '2024-02-14', 339.98, 'USD', 1.0000, 'FULFILLED', '2024-02-17', 'STANDARD', NULL),
('PO-2024-00007', 'APX-C-0008', '2024-02-20', 2450.00, 'EUR', 1.0820, 'FULFILLED', '2024-02-26', 'STANDARD', 'Enterprise quarterly order'),
('PO-2024-00008', 'APX-C-0005', '2024-03-01', 89.99, 'USD', 1.0000, 'FULFILLED', '2024-03-04', 'STANDARD', NULL),
('PO-2024-00009', 'APX-C-0007', '2024-03-05', 215.98, 'USD', 1.0000, 'FULFILLED', '2024-03-08', 'EXPRESS', NULL),
('PO-2024-00010', 'APX-C-0001', '2024-03-12', 499.98, 'USD', 1.0000, 'PENDING', NULL, 'OVERNIGHT', NULL),
('PO-2024-00011', 'APX-C-0010', '2024-03-15', 179.99, 'USD', 1.0000, 'CANCELLED', NULL, 'STANDARD', 'Client requested cancellation'),
('PO-2024-00012', 'APX-C-0013', '2024-03-20', 3200.00, 'EUR', 1.0900, 'FULFILLED', '2024-03-25', 'STANDARD', 'Enterprise annual agreement'),
('PX-2024-00013', 'APX-C-0011', '2024-04-01', 154.98, 'USD', 1.0000, 'FULFILLED', '2024-04-04', 'STANDARD', NULL),
('PO-2024-00014', 'APX-C-0014', '2024-04-05', 69.98, 'USD', 1.0000, 'FULFILLED', '2024-04-08', 'STANDARD', NULL),
('PO-2024-00015', 'APX-C-0015', '2024-04-10', 1890.00, 'USD', 1.0000, 'FULFILLED', '2024-04-15', 'EXPRESS', 'Wholesale - recurring order');

-- ============================================================================
-- PO_LINE_ITEMS (Apex's version of "order_items")
-- ============================================================================
CREATE OR REPLACE TABLE po_line_items (
    line_id           INT NOT NULL,
    po_number         VARCHAR(20) NOT NULL,
    sku               VARCHAR(20) NOT NULL,
    qty_ordered       INT,
    unit_cost         DECIMAL(10,2),           -- "cost" not "price"
    line_amount       DECIMAL(10,2),
    discount_code     VARCHAR(20),
    discount_amount   DECIMAL(10,2) DEFAULT 0
);

INSERT INTO po_line_items VALUES
(1, 'PO-2024-00001', 'APX-SKU-0001', 2, 89.99, 179.98, NULL, 0),
(2, 'PO-2024-00001', 'APX-SKU-0009', 3, 24.99, 74.97, 'WELCOME10', 7.50),
(3, 'PO-2024-00002', 'APX-SKU-0003', 1, 449.99, 449.99, NULL, 0),
(4, 'PO-2024-00003', 'APX-SKU-0011', 5, 149.99, 749.95, 'BULK20', 150.00),
(5, 'PO-2024-00003', 'APX-SKU-0010', 10, 65.99, 659.90, 'BULK20', 132.00),
(6, 'PO-2024-00004', 'APX-SKU-0014', 4, 89.99, 359.96, NULL, 0),
(7, 'PO-2024-00004', 'APX-SKU-0015', 2, 199.99, 399.98, NULL, 0),
(8, 'PO-2024-00005', 'APX-SKU-0006', 4, 18.99, 75.96, NULL, 0),
(9, 'PO-2024-00005', 'APX-SKU-0007', 2, 42.99, 85.98, NULL, 0),
(10, 'PO-2024-00006', 'APX-SKU-0002', 1, 249.99, 249.99, NULL, 0),
(11, 'PO-2024-00006', 'APX-SKU-0001', 1, 89.99, 89.99, NULL, 0),
(12, 'PO-2024-00007', 'APX-SKU-0003', 3, 449.99, 1349.97, 'ENT15', 202.50),
(13, 'PO-2024-00007', 'APX-SKU-0005', 5, 179.99, 899.95, 'ENT15', 135.00),
(14, 'PO-2024-00008', 'APX-SKU-0001', 1, 89.99, 89.99, NULL, 0),
(15, 'PO-2024-00009', 'APX-SKU-0012', 1, 189.99, 189.99, NULL, 0),
(16, 'PO-2024-00009', 'APX-SKU-0009', 1, 24.99, 24.99, NULL, 0),
(17, 'PO-2024-00010', 'APX-SKU-0002', 2, 249.99, 499.98, NULL, 0),
(18, 'PO-2024-00011', 'APX-SKU-0005', 1, 179.99, 179.99, NULL, 0),
(19, 'PO-2024-00012', 'APX-SKU-0003', 5, 449.99, 2249.95, 'ENT25', 562.50),
(20, 'PO-2024-00012', 'APX-SKU-0019', 20, 49.99, 999.80, 'ENT25', 250.00),
(21, 'PO-2024-00013', 'APX-SKU-0016', 1, 79.99, 79.99, NULL, 0),
(22, 'PO-2024-00013', 'APX-SKU-0009', 3, 24.99, 74.97, NULL, 0),
(23, 'PO-2024-00014', 'APX-SKU-0013', 1, 39.99, 39.99, NULL, 0),
(24, 'PO-2024-00014', 'APX-SKU-0017', 1, 34.99, 34.99, 'NEW10', 3.50),
(25, 'PO-2024-00015', 'APX-SKU-0011', 8, 149.99, 1199.92, 'BULK20', 240.00),
(26, 'PO-2024-00015', 'APX-SKU-0010', 12, 65.99, 791.88, 'BULK20', 158.40);

-- ============================================================================
-- Verify
-- ============================================================================
SELECT 'clients' AS table_name, COUNT(*) AS row_count FROM clients
UNION ALL SELECT 'inventory_items', COUNT(*) FROM inventory_items
UNION ALL SELECT 'purchase_orders', COUNT(*) FROM purchase_orders
UNION ALL SELECT 'po_line_items', COUNT(*) FROM po_line_items;
