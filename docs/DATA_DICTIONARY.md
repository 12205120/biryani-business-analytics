# Data Dictionary — Cleaned Datasets, MySQL Tables & Power BI Model

All **4 active tables** come from independent real-world public sources. No artificial foreign keys connect unrelated sources.

---

## 1. `swiggy_india_restaurants` (`swiggy_india_restaurants_clean.csv`)
- **Rows:** `160,621` | **Grain:** 1 unique Swiggy India restaurant listing | **Currency:** **INR ₹** | **Type:** Listing snapshot *(NOT sales)*
- **MySQL Engine/Charset:** `InnoDB`, `utf8mb4_0900_ai_ci` | **Power BI Table:** `SwiggyIndiaRestaurants`

| Column | MySQL Type | Nullable | Key / Constraint | Description |
|---|---|---|---|---|
| `swiggy_restaurant_id` | `INT UNSIGNED` | NO | **PK** | Unique numeric Swiggy platform restaurant ID |
| `restaurant_name` | `VARCHAR(150)` | NO | — | Official listed restaurant name |
| `city` | `VARCHAR(60)` | NO | Index | Indian city name (`554` unique cities) |
| `sub_area` | `VARCHAR(80)` | NO | — | Sub-zone / neighborhood (`City-Wide` for flat cities) |
| `cuisines` | `VARCHAR(200)` | YES | — | Comma-separated cuisine tags (`7` nulls) |
| `is_biryani_tagged` | `TINYINT(1) UNSIGNED` | NO | `IN (0, 1)`, Index | `1` if `biryani`/`biriyani`/`briyani` appears in name or cuisines |
| `rating` | `DECIMAL(3,1)` | YES | `(0, 5]`, Index | Customer rating (`95,737` unrated → `NULL`) |
| `cost_for_two_inr` | `DECIMAL(10,2)` | YES | `> 0`, Index | Listed approximate cost for two in INR (`47` invalid → `NULL`) |
| `swiggy_slug` | `VARCHAR(255)` | NO | — | Original Swiggy URL slug |

---

## 2. `swiggy_india_menus` (`swiggy_india_menus_clean.csv`)
- **Rows:** `48,948` | **Grain:** 1 listed menu item | **Currency:** **INR ₹** | **Scope:** Bangalore & Ahmedabad | **Type:** Menu snapshot *(NOT sales)*
- **Power BI Table:** `SwiggyIndiaMenus`

| Column | MySQL Type | Nullable | Key / Constraint | Description |
|---|---|---|---|---|
| `menu_line_id` | `INT UNSIGNED` | NO | **PK** | Surrogate row ID (`1..48,948`) |
| `restaurant_no` | `SMALLINT UNSIGNED` | NO | Index | Local CSV sequence ID (`1..350`) — **NOT** global Swiggy ID |
| `restaurant_name` | `VARCHAR(120)` | NO | — | Restaurant name |
| `city` | `VARCHAR(50)` | NO | Index | `Bangalore` (`34,255`) or `Ahmedabad` (`14,693`) |
| `address` | `VARCHAR(300)` | NO | — | Listed street address |
| `rating` | `DECIMAL(3,1)` | NO | `(0, 5]` | Restaurant rating |
| `cost_per_person_inr` | `DECIMAL(10,2)` | NO | `> 0` | Approximate cost per person (INR) |
| `cuisine` | `VARCHAR(100)` | NO | — | Listed cuisine category |
| `is_biryani_restaurant` | `TINYINT(1) UNSIGNED` | NO | `IN (0, 1)` | `1` if restaurant name/cuisine mentions biryani |
| `menu_category` | `VARCHAR(120)` | NO | — | Menu section (e.g., Biryanis, Starters; UTF-8 preserved) |
| `item_name` | `VARCHAR(255)` | NO | — | Dish name (UTF-8 preserved) |
| `is_biryani_item` | `TINYINT(1) UNSIGNED` | NO | `IN (0, 1)`, Index | `1` if dish name mentions biryani (`1,747` items) |
| `price_inr` | `DECIMAL(10,2)` | NO | `> 0`, Index | Listed menu item price in INR |
| `veg_or_non_veg` | `VARCHAR(20)` | NO | Index | `Veg` or `Non-veg` |
| `restaurant_link` | `VARCHAR(255)` | NO | — | Source Swiggy restaurant URL |

---

## 3. `zomato_bengaluru` (`zomato_bengaluru_clean.csv`)
- **Rows:** `7,105` | **Grain:** 1 Zomato Bengaluru listing | **Currency:** **INR ₹** | **Type:** Listing snapshot *(NOT sales)*
- **Power BI Table:** `ZomatoBengaluru`

| Column | MySQL Type | Nullable | Key / Constraint | Description |
|---|---|---|---|---|
| `zomato_id` | `INT UNSIGNED` | NO | **PK** | Surrogate ID (`1..7,105`) |
| `restaurant_name` | `VARCHAR(255)` | NO | — | Restaurant name (up to 287 UTF-8 bytes; `utf8mb4` required) |
| `restaurant_type` | `VARCHAR(60)` | NO | — | Venue format (Quick Bites, Casual Dining, etc.) |
| `rating` | `DECIMAL(3,1)` | YES | `(0, 5]`, Index | Rating out of 5 (`68` invalid → `NULL`) |
| `num_ratings` | `INT UNSIGNED` | NO | — | Total review/rating count |
| `avg_cost_for_two_inr` | `DECIMAL(10,2)` | YES | `> 0` | Average cost for two in INR (`57` `<=0` → `NULL`) |
| `online_order` | `VARCHAR(10)` | NO | `IN ('Yes','No')` | Whether online ordering is available |
| `table_booking` | `VARCHAR(10)` | NO | `IN ('Yes','No')` | Whether table booking is available |
| `cuisines` | `VARCHAR(200)` | NO | — | Cuisine tags |
| `area` | `VARCHAR(80)` | NO | Index | Bengaluru locality group |
| `local_address` | `VARCHAR(80)` | NO | — | Neighborhood / street label |
| `is_biryani_tagged` | `TINYINT(1) UNSIGNED` | NO | `IN (0, 1)`, Index | `1` if name/cuisines mention biryani (`954` listings) |

---

## 4. `uk_indian_takeaway_orders` (`uk_indian_takeaway_orders_clean.csv`)
- **Rows:** `74,818` | **Grain:** 1 real POS order line item | **Currency:** **GBP £** | **Geography:** **London, UK** *(Separate from India!)*
- **Period:** `2015-09-01` to `2019-08-03` (`1,207` active days, `13,397` orders) | **Power BI Table:** `UKTakeawayOrders`

| Column | MySQL Type | Nullable | Key / Constraint | Description |
|---|---|---|---|---|
| `order_line_id` | `INT UNSIGNED` | NO | **PK** | Surrogate ID (`1..74,818`) |
| `order_number` | `INT UNSIGNED` | NO | Index | Original POS order ticket number |
| `order_datetime` | `DATETIME` | NO | — | Exact order date & time |
| `order_date` | `DATE` | NO | **FK → `DimDate_UK[Date]` (Power BI only)** | Order date |
| `order_year_month` | `CHAR(7)` | NO | Index | `YYYY-MM` period key |
| `day_of_week` | `VARCHAR(12)` | NO | — | `Monday`–`Sunday` |
| `is_weekend` | `TINYINT(1) UNSIGNED` | NO | `IN (0, 1)`, Index | `1` for Saturday/Sunday |
| `order_hour` | `TINYINT UNSIGNED` | NO | `BETWEEN 0 AND 23`, Index | Hour of day (`0..23`) |
| `item_name` | `VARCHAR(80)` | NO | Index | Ordered dish name (`248` distinct items) |
| `is_biryani_item` | `TINYINT(1) UNSIGNED` | NO | `IN (0, 1)`, Index | `1` if dish name mentions biryani (`10` varieties) |
| `quantity` | `SMALLINT UNSIGNED` | NO | `> 0` | Units ordered |
| `unit_price_gbp` | `DECIMAL(10,2)` | NO | `> 0` | Unit selling price in **GBP £** |
| `line_revenue_gbp` | `DECIMAL(12,2)` | NO | `> 0` | `quantity × unit_price_gbp` (**GBP £**) |
| `reported_order_line_count` | `SMALLINT UNSIGNED` | NO | — | Source `Total products` count used to verify legitimate duplicates |

---

## 5. Supporting Metadata & Power BI Dimension Tables
- **`etl_load_audit` (MySQL only):** `audit_id` (PK), `table_name`, `source_csv`, `country_currency`, `csv_row_count`, `mysql_row_count`, `count_match`, `loaded_at`.
- **`DimDate_UK` (Power BI calculated DAX table only):** `1,433` days (`2015-09-01` – `2019-08-03`) with `Date` (PK), `Year`, `Quarter`, `MonthNumber`, `MonthName`, `YearMonth`, `DayOfWeek`, `DayOfWeekNumber`, `DayType`, and `UK Date Hierarchy`.
