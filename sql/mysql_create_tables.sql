-- ============================================================================
-- mysql_create_tables.sql
-- Biryani Business Analytics Platform — Phase 4 (MySQL 8.0+)
--
-- Creates 4 INDEPENDENT source-specific tables + 1 load audit table.
--
-- CRITICAL DATA INTEGRITY RULES:
--   1. NO fake foreign keys joining unrelated real-world datasets.
--      - UK takeaway POS orders (London, UK, GBP) are NEVER joined to India/INR tables.
--      - swiggy_india_menus.restaurant_no is a local CSV sequence ID (1..350),
--        NOT a Swiggy platform ID, so it is NEVER joined to swiggy_india_restaurants.
--   2. Exact DECIMAL types are used for currency & rating columns (no float drift).
--   3. utf8mb4 preserves all non-ASCII characters verified in the CSV profiling step.
--   4. CHECK constraints enforce valid domain ranges (MySQL 8.0.16+ enforces CHECK).
-- ============================================================================

USE biryani_business_analytics;

DROP TABLE IF EXISTS swiggy_india_restaurants;
DROP TABLE IF EXISTS swiggy_india_menus;
DROP TABLE IF EXISTS zomato_bengaluru;
DROP TABLE IF EXISTS uk_indian_takeaway_orders;
DROP TABLE IF EXISTS etl_load_audit;

-- ----------------------------------------------------------------------------
-- 1. Swiggy India Nationwide Restaurant Listings (India, INR — CC0-1.0)
--    Source CSV: data/cleaned/swiggy_india_restaurants_clean.csv (160,621 rows)
--    Grain: 1 unique Swiggy India restaurant listing (NOT sales transactions)
-- ----------------------------------------------------------------------------
CREATE TABLE swiggy_india_restaurants (
    swiggy_restaurant_id INT UNSIGNED        NOT NULL,
    restaurant_name      VARCHAR(150)        NOT NULL,
    city                 VARCHAR(60)         NOT NULL,
    sub_area             VARCHAR(80)         NOT NULL,
    cuisines             VARCHAR(200)        NULL,
    is_biryani_tagged    TINYINT(1) UNSIGNED NOT NULL,
    rating               DECIMAL(3, 1)       NULL,
    cost_for_two_inr     DECIMAL(10, 2)      NULL,
    swiggy_slug          VARCHAR(255)        NOT NULL,
    PRIMARY KEY (swiggy_restaurant_id),
    CONSTRAINT chk_sw_rest_biryani CHECK (is_biryani_tagged IN (0, 1)),
    CONSTRAINT chk_sw_rest_rating  CHECK (rating IS NULL OR (rating > 0 AND rating <= 5)),
    CONSTRAINT chk_sw_rest_cost    CHECK (cost_for_two_inr IS NULL OR cost_for_two_inr > 0),
    INDEX idx_sw_rest_city_biryani (city, is_biryani_tagged),
    INDEX idx_sw_rest_biryani_rating (is_biryani_tagged, rating),
    INDEX idx_sw_rest_city_cost (city, cost_for_two_inr)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  COMMENT='Swiggy India nationwide restaurant listings (INR). Snapshot, not sales.';

-- ----------------------------------------------------------------------------
-- 2. Swiggy India Menu Items — Bangalore & Ahmedabad (India, INR)
--    Source CSV: data/cleaned/swiggy_india_menus_clean.csv (48,948 rows)
--    Grain: 1 menu item at 1 restaurant (NOT sales transactions)
-- ----------------------------------------------------------------------------
CREATE TABLE swiggy_india_menus (
    menu_line_id          INT UNSIGNED        NOT NULL,
    restaurant_no         SMALLINT UNSIGNED   NOT NULL,
    restaurant_name       VARCHAR(120)        NOT NULL,
    city                  VARCHAR(50)         NOT NULL,
    address               VARCHAR(300)        NOT NULL,
    rating                DECIMAL(3, 1)       NOT NULL,
    cost_per_person_inr   DECIMAL(10, 2)      NOT NULL,
    cuisine               VARCHAR(100)        NOT NULL,
    is_biryani_restaurant TINYINT(1) UNSIGNED NOT NULL,
    menu_category         VARCHAR(120)        NOT NULL,
    item_name             VARCHAR(255)        NOT NULL,
    is_biryani_item       TINYINT(1) UNSIGNED NOT NULL,
    price_inr             DECIMAL(10, 2)      NOT NULL,
    veg_or_non_veg        VARCHAR(20)         NOT NULL,
    restaurant_link       VARCHAR(255)        NOT NULL,
    PRIMARY KEY (menu_line_id),
    CONSTRAINT chk_sw_menu_bir_rest CHECK (is_biryani_restaurant IN (0, 1)),
    CONSTRAINT chk_sw_menu_bir_item CHECK (is_biryani_item IN (0, 1)),
    CONSTRAINT chk_sw_menu_rating   CHECK (rating > 0 AND rating <= 5),
    CONSTRAINT chk_sw_menu_cost_pp  CHECK (cost_per_person_inr > 0),
    CONSTRAINT chk_sw_menu_price    CHECK (price_inr > 0),
    INDEX idx_sw_menu_biryani_city_veg (is_biryani_item, city, veg_or_non_veg),
    INDEX idx_sw_menu_rest_no (restaurant_no),
    INDEX idx_sw_menu_city_price (city, price_inr)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  COMMENT='Swiggy India menu items & listed prices in Bangalore & Ahmedabad (INR). Not sales.';

-- ----------------------------------------------------------------------------
-- 3. Zomato Bengaluru Restaurant Listings (India, INR)
--    Source CSV: data/cleaned/zomato_bengaluru_clean.csv (7,105 rows)
--    Grain: 1 Zomato Bengaluru restaurant listing (NOT sales transactions)
-- ----------------------------------------------------------------------------
CREATE TABLE zomato_bengaluru (
    zomato_id            INT UNSIGNED        NOT NULL,
    restaurant_name      VARCHAR(255)        NOT NULL,
    restaurant_type      VARCHAR(60)         NOT NULL,
    rating               DECIMAL(3, 1)       NULL,
    num_ratings          INT UNSIGNED        NOT NULL,
    avg_cost_for_two_inr DECIMAL(10, 2)      NULL,
    online_order         VARCHAR(10)         NOT NULL,
    table_booking        VARCHAR(10)         NOT NULL,
    cuisines             VARCHAR(200)        NOT NULL,
    area                 VARCHAR(80)         NOT NULL,
    local_address        VARCHAR(80)         NOT NULL,
    is_biryani_tagged    TINYINT(1) UNSIGNED NOT NULL,
    PRIMARY KEY (zomato_id),
    CONSTRAINT chk_zo_biryani CHECK (is_biryani_tagged IN (0, 1)),
    CONSTRAINT chk_zo_rating  CHECK (rating IS NULL OR (rating > 0 AND rating <= 5)),
    CONSTRAINT chk_zo_cost    CHECK (avg_cost_for_two_inr IS NULL OR avg_cost_for_two_inr > 0),
    CONSTRAINT chk_zo_online  CHECK (online_order IN ('Yes', 'No')),
    CONSTRAINT chk_zo_table   CHECK (table_booking IN ('Yes', 'No')),
    INDEX idx_zo_biryani_online_table (is_biryani_tagged, online_order, table_booking),
    INDEX idx_zo_area (area),
    INDEX idx_zo_rating (rating)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  COMMENT='Zomato Bengaluru restaurant listings (INR). Snapshot, not sales.';

-- ----------------------------------------------------------------------------
-- 4. UK Indian Takeaway Real POS Orders (London, UK — GBP)
--    Source CSV: data/cleaned/uk_indian_takeaway_orders_clean.csv (74,818 rows)
--    Grain: 1 POS order line item (2015-09-01 to 2019-08-03)
--    Limitations: NO COGS, NO gross profit, NO discount, NO customer_id, NO inventory.
-- ----------------------------------------------------------------------------
CREATE TABLE uk_indian_takeaway_orders (
    order_line_id             INT UNSIGNED        NOT NULL,
    order_number              INT UNSIGNED        NOT NULL,
    order_datetime            DATETIME            NOT NULL,
    order_date                DATE                NOT NULL,
    order_year_month          CHAR(7)             NOT NULL,
    day_of_week               VARCHAR(12)         NOT NULL,
    is_weekend                TINYINT(1) UNSIGNED NOT NULL,
    order_hour                TINYINT UNSIGNED    NOT NULL,
    item_name                 VARCHAR(80)         NOT NULL,
    is_biryani_item           TINYINT(1) UNSIGNED NOT NULL,
    quantity                  SMALLINT UNSIGNED   NOT NULL,
    unit_price_gbp            DECIMAL(10, 2)      NOT NULL,
    line_revenue_gbp          DECIMAL(12, 2)      NOT NULL,
    reported_order_line_count SMALLINT UNSIGNED   NOT NULL,
    PRIMARY KEY (order_line_id),
    CONSTRAINT chk_uk_weekend CHECK (is_weekend IN (0, 1)),
    CONSTRAINT chk_uk_hour    CHECK (order_hour BETWEEN 0 AND 23),
    CONSTRAINT chk_uk_biryani CHECK (is_biryani_item IN (0, 1)),
    CONSTRAINT chk_uk_qty     CHECK (quantity > 0),
    CONSTRAINT chk_uk_price   CHECK (unit_price_gbp > 0),
    CONSTRAINT chk_uk_rev     CHECK (line_revenue_gbp > 0),
    INDEX idx_uk_order_number (order_number),
    INDEX idx_uk_year_month (order_year_month),
    INDEX idx_uk_date_weekend (order_date, is_weekend),
    INDEX idx_uk_biryani_item (is_biryani_item, item_name),
    INDEX idx_uk_hour (order_hour)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  COMMENT='Independent London, UK Indian takeaway POS orders (GBP). Do NOT mix with India/INR.';

-- ----------------------------------------------------------------------------
-- 5. Metadata Audit Table: Tracks exact real CSV loads (counts & source identity)
-- ----------------------------------------------------------------------------
CREATE TABLE etl_load_audit (
    audit_id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    table_name        VARCHAR(64)   NOT NULL,
    source_csv        VARCHAR(120)  NOT NULL,
    country_currency  VARCHAR(40)   NOT NULL,
    csv_row_count     INT UNSIGNED  NOT NULL,
    mysql_row_count   INT UNSIGNED  NOT NULL,
    count_match       TINYINT(1)    NOT NULL,
    loaded_at         TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  COMMENT='Tracks verified row counts loaded from genuine cleaned CSVs.';
