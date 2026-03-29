-- ══════════════════════════════════════════════════════════
-- 01_schema_setup.sql — Database Schema & Table Definitions
-- Target: PostgreSQL 14+
-- ══════════════════════════════════════════════════════════

-- Create schema
CREATE SCHEMA IF NOT EXISTS sales;

-- Drop existing tables (for re-runs)
DROP TABLE IF EXISTS sales.returns CASCADE;
DROP TABLE IF EXISTS sales.orders CASCADE;

-- ── Orders table ─────────────────────────────────────────
CREATE TABLE sales.orders (
    row_id              SERIAL PRIMARY KEY,
    order_id            VARCHAR(20)    NOT NULL,
    order_date          DATE           NOT NULL,
    ship_date           DATE           NOT NULL,
    ship_mode           VARCHAR(20)    NOT NULL,
    customer_id         VARCHAR(15)    NOT NULL,
    customer_name       VARCHAR(100)   NOT NULL,
    segment             VARCHAR(20)    NOT NULL,
    country             VARCHAR(50)    DEFAULT 'United States',
    city                VARCHAR(50)    NOT NULL,
    state               VARCHAR(50)    NOT NULL,
    postal_code         INTEGER,
    region              VARCHAR(10)    NOT NULL,
    product_id          VARCHAR(25)    NOT NULL,
    category            VARCHAR(20)    NOT NULL,
    sub_category        VARCHAR(20)    NOT NULL,
    product_name        VARCHAR(200)   NOT NULL,
    sales               NUMERIC(12,2)  NOT NULL CHECK (sales > 0),
    quantity            INTEGER        NOT NULL CHECK (quantity > 0),
    discount            NUMERIC(4,2)   NOT NULL CHECK (discount BETWEEN 0 AND 1),
    profit              NUMERIC(12,2)  NOT NULL,

    -- Derived columns (computed from cleaning)
    year                INTEGER,
    month               INTEGER,
    quarter             INTEGER,
    days_to_ship        INTEGER,
    profit_margin       NUMERIC(8,4),
    revenue_per_unit    NUMERIC(10,2),
    discount_pct        NUMERIC(5,1),
    is_profitable       BOOLEAN,
    is_discounted       BOOLEAN,
    is_outlier          BOOLEAN,
    returned            INTEGER        DEFAULT 0,
    discount_band       VARCHAR(20),
    margin_band         VARCHAR(25),
    order_size          VARCHAR(15)
);

-- ── Returns table ────────────────────────────────────────
CREATE TABLE sales.returns (
    order_id            VARCHAR(20)    NOT NULL,
    returned            VARCHAR(5)     DEFAULT 'Yes'
);

-- ── Indexes for performance ──────────────────────────────
CREATE INDEX idx_orders_date       ON sales.orders (order_date);
CREATE INDEX idx_orders_customer   ON sales.orders (customer_id);
CREATE INDEX idx_orders_category   ON sales.orders (category);
CREATE INDEX idx_orders_subcategory ON sales.orders (sub_category);
CREATE INDEX idx_orders_region     ON sales.orders (region);
CREATE INDEX idx_orders_year       ON sales.orders (year);
CREATE INDEX idx_orders_discount   ON sales.orders (discount);
CREATE INDEX idx_returns_orderid   ON sales.returns (order_id);

-- ── Load data (adjust paths as needed) ───────────────────
-- \copy sales.orders FROM 'data/cleaned/orders_clean.csv' CSV HEADER
-- \copy sales.returns FROM 'data/raw/superstore_returns.csv' CSV HEADER

-- ── Verify load ──────────────────────────────────────────
-- SELECT COUNT(*) AS total_orders FROM sales.orders;
-- SELECT COUNT(*) AS total_returns FROM sales.returns;
-- SELECT MIN(order_date) AS earliest, MAX(order_date) AS latest FROM sales.orders;
