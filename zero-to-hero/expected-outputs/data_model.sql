-- ============================================================================
-- Unified Commerce Data Model - Gold Layer DDL
-- Merges Meridian Commerce (Lakebase) + Apex Retail (Snowflake/federated)
-- ============================================================================

CREATE CATALOG IF NOT EXISTS unified_commerce;
CREATE SCHEMA IF NOT EXISTS unified_commerce.gold;

-- ============================================================================
-- dim_customer: Deduplicated customer dimension (matched by email)
-- ============================================================================
CREATE OR REPLACE TABLE unified_commerce.gold.dim_customer (
    customer_key         BIGINT GENERATED ALWAYS AS IDENTITY,
    meridian_customer_id INT,
    apex_client_code     STRING,
    customer_name        STRING NOT NULL,
    email                STRING NOT NULL,
    phone                STRING,
    region               STRING,
    customer_type        STRING,
    loyalty_tier         STRING,
    signup_date          DATE,
    is_active            BOOLEAN,
    source_system        STRING NOT NULL,
    _loaded_at           TIMESTAMP DEFAULT current_timestamp(),
    _is_current          BOOLEAN DEFAULT TRUE,
    _valid_from          TIMESTAMP DEFAULT current_timestamp(),
    _valid_to            TIMESTAMP
);

-- ============================================================================
-- dim_product: Combined product catalog (no dedup, separate inventories)
-- ============================================================================
CREATE OR REPLACE TABLE unified_commerce.gold.dim_product (
    product_key    BIGINT GENERATED ALWAYS AS IDENTITY,
    product_id     STRING NOT NULL,
    product_name   STRING NOT NULL,
    category       STRING,
    subcategory    STRING,
    retail_price   DOUBLE,
    cost_price     DOUBLE,
    margin_pct     DOUBLE,
    brand          STRING,
    supplier_name  STRING,
    source_system  STRING NOT NULL,
    _loaded_at     TIMESTAMP DEFAULT current_timestamp()
);

-- ============================================================================
-- dim_date: Standard calendar dimension
-- ============================================================================
CREATE OR REPLACE TABLE unified_commerce.gold.dim_date AS
WITH dates AS (
    SELECT explode(sequence(DATE '2020-01-01', DATE '2030-12-31', INTERVAL 1 DAY)) AS calendar_date
)
SELECT
    CAST(date_format(calendar_date, 'yyyyMMdd') AS INT) AS date_key,
    calendar_date,
    year(calendar_date) AS year,
    quarter(calendar_date) AS quarter,
    month(calendar_date) AS month,
    date_format(calendar_date, 'MMMM') AS month_name,
    dayofweek(calendar_date) AS day_of_week,
    date_format(calendar_date, 'EEEE') AS day_name,
    CASE WHEN dayofweek(calendar_date) IN (1, 7) THEN TRUE ELSE FALSE END AS is_weekend
FROM dates;

-- ============================================================================
-- fact_orders: Unified order line items from both systems
-- ============================================================================
CREATE OR REPLACE TABLE unified_commerce.gold.fact_orders (
    order_line_key     BIGINT GENERATED ALWAYS AS IDENTITY,
    customer_key       BIGINT NOT NULL,
    product_key        BIGINT NOT NULL,
    date_key           INT NOT NULL,
    order_id           STRING NOT NULL,
    order_date         DATE NOT NULL,
    quantity           INT,
    unit_price_local   DOUBLE,
    currency           STRING,
    exchange_rate_usd  DOUBLE,
    amount_usd         DOUBLE,
    discount_amount_usd DOUBLE,
    cost_amount_usd    DOUBLE,
    margin_usd         DOUBLE,
    order_status       STRING,
    payment_method     STRING,
    source_system      STRING NOT NULL,
    _loaded_at         TIMESTAMP DEFAULT current_timestamp()
);
