-- ============================================================================
-- 01_create_tables.sql
-- Biryani Business Analytics Platform — REAL PUBLIC DATA SCHEMA (SQLite / ANSI SQL)
--
-- IMPORTANT DATA INTEGRITY PRINCIPLE:
-- These 4 tables come from 4 INDEPENDENT real-world sources.
-- There are NO artificial foreign keys joining unrelated sources together
-- (for example, UK takeaway orders in GBP are NEVER joined to Swiggy India in INR,
-- and Swiggy.csv local `restaurant_no` is NEVER joined to rest.json IDs).
-- ============================================================================

DROP TABLE IF EXISTS swiggy_india_restaurants;
DROP TABLE IF EXISTS swiggy_india_menus;
DROP TABLE IF EXISTS zomato_bengaluru;
DROP TABLE IF EXISTS uk_indian_takeaway_orders;

-- 1. Swiggy India Nationwide Restaurant Listings (INR) — CC0-1.0
CREATE TABLE swiggy_india_restaurants (
    swiggy_restaurant_id TEXT PRIMARY KEY,
    restaurant_name      TEXT NOT NULL,
    city                 TEXT NOT NULL,
    sub_area             TEXT,
    cuisines             TEXT,
    is_biryani_tagged    INTEGER NOT NULL CHECK (is_biryani_tagged IN (0, 1)),
    rating               REAL CHECK (rating IS NULL OR (rating > 0 AND rating <= 5)),
    cost_for_two_inr     REAL CHECK (cost_for_two_inr IS NULL OR cost_for_two_inr > 0),
    swiggy_slug          TEXT
);

-- 2. Swiggy India Menu Items — Bangalore & Ahmedabad (INR)
CREATE TABLE swiggy_india_menus (
    menu_line_id          INTEGER PRIMARY KEY,
    restaurant_no         INTEGER NOT NULL,
    restaurant_name       TEXT NOT NULL,
    city                  TEXT NOT NULL,
    address               TEXT,
    rating                REAL,
    cost_per_person_inr   REAL,
    cuisine               TEXT,
    is_biryani_restaurant INTEGER NOT NULL CHECK (is_biryani_restaurant IN (0, 1)),
    menu_category         TEXT,
    item_name             TEXT NOT NULL,
    is_biryani_item       INTEGER NOT NULL CHECK (is_biryani_item IN (0, 1)),
    price_inr             REAL NOT NULL CHECK (price_inr > 0),
    veg_or_non_veg        TEXT,
    restaurant_link       TEXT
);

-- 3. Zomato Bengaluru Restaurant Listings (INR)
CREATE TABLE zomato_bengaluru (
    zomato_id            INTEGER PRIMARY KEY,
    restaurant_name      TEXT NOT NULL,
    restaurant_type      TEXT,
    rating               REAL CHECK (rating IS NULL OR (rating > 0 AND rating <= 5)),
    num_ratings          INTEGER CHECK (num_ratings >= 0),
    avg_cost_for_two_inr REAL CHECK (avg_cost_for_two_inr IS NULL OR avg_cost_for_two_inr > 0),
    online_order         TEXT,
    table_booking        TEXT,
    cuisines             TEXT,
    area                 TEXT,
    local_address        TEXT,
    is_biryani_tagged    INTEGER NOT NULL CHECK (is_biryani_tagged IN (0, 1))
);

-- 4. Independent UK Indian Takeaway POS Orders (London, UK — GBP £)
-- NOTE: No COGS, gross profit, discount, customer_id, or inventory exists in source.
CREATE TABLE uk_indian_takeaway_orders (
    order_line_id             INTEGER PRIMARY KEY,
    order_number              INTEGER NOT NULL,
    order_datetime            TEXT NOT NULL,
    order_date                TEXT NOT NULL,
    order_year_month          TEXT NOT NULL,
    day_of_week               TEXT NOT NULL,
    is_weekend                INTEGER NOT NULL CHECK (is_weekend IN (0, 1)),
    order_hour                INTEGER NOT NULL CHECK (order_hour BETWEEN 0 AND 23),
    item_name                 TEXT NOT NULL,
    is_biryani_item           INTEGER NOT NULL CHECK (is_biryani_item IN (0, 1)),
    quantity                  INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_gbp            REAL NOT NULL CHECK (unit_price_gbp > 0),
    line_revenue_gbp          REAL NOT NULL CHECK (line_revenue_gbp > 0),
    reported_order_line_count INTEGER
);

-- Helpful indexes for analytical speed
CREATE INDEX idx_sw_rest_city ON swiggy_india_restaurants(city);
CREATE INDEX idx_sw_rest_biryani ON swiggy_india_restaurants(is_biryani_tagged);
CREATE INDEX idx_sw_menu_city ON swiggy_india_menus(city);
CREATE INDEX idx_sw_menu_biryani ON swiggy_india_menus(is_biryani_item);
CREATE INDEX idx_zo_area ON zomato_bengaluru(area);
CREATE INDEX idx_uk_ym ON uk_indian_takeaway_orders(order_year_month);
CREATE INDEX idx_uk_order ON uk_indian_takeaway_orders(order_number);
