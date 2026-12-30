# Project Walkthrough — Biryani Intelligence Studio

## 1. Why This Project Was Created
Most beginner restaurant analytics portfolios rely on **synthetic CSVs** generated with Faker or random numbers. Those projects rarely teach the hard realities of professional analytics: messy encodings, ambiguous duplicates, misleading keys, missing values, schema mismatches, and strict scope limits.

**Biryani Intelligence Studio** was rebuilt from the ground up using **100% genuine, verifiable public datasets** to demonstrate real end-to-end analyst rigor across **Python → SQLite → MySQL 8.0 → Power BI (PBIP/TMDL/PBIR/DAX)**.

---

## 2. Dataset Selection & Rejected Sources
Full provenance, URLs, and licenses live in [`DATA_SOURCES.md`](../DATA_SOURCES.md).

### Selected (4 Independent Real-World Sources)
1. **Swiggy India Nationwide Restaurant Listings (`rest.json.zip`, `CC0-1.0`):** Chosen for nationwide coverage (`554` Indian cities, `160,621` deduplicated restaurants) — answers market density, Biryani share, rating quality, and cost-for-two positioning (**INR ₹**).
2. **Swiggy India Menus (`Swiggy.csv`, Bangalore & Ahmedabad):** Chosen for dish-level pricing (`48,948` cleaned items, `1,747` Biryani dishes) — enables Veg vs Non-Veg and price-band analysis (**INR ₹**).
3. **Zomato Bengaluru (`zomato_bangalore.csv`):** Chosen for competitive service-capability signals (`online_order`, `table_booking`, `num_ratings`, `7,105` listings) in India's largest Biryani hub (**INR ₹**).
4. **UK Indian Takeaway POS (`restaurant-1-orders.csv`):** Chosen because it provides **genuine multi-year Point-of-Sale transactions** (`2015-09-01` – `2019-08-03`, `74,818` lines, `13,397` orders, `10` Biryani varieties) — strictly labeled **London, UK · GBP £**, never blended with Indian INR data.

### Explicitly Rejected / Excluded
- **`swiggy_bangalore.csv` (`pranavmunusamy` repo):** Audit revealed **596 exact duplicates out of 650 rows** (only 31 unique restaurants) — unreliable sample.
- **`gauravmalik26/food-delivery-dataset` & `saurabhbadole/zomato-delivery-operations-analytics-dataset` (Kaggle):** Rejected due to opaque provenance and proxy/synthetic origins rather than verified production logs.
- **Mendeley `10.17632/4gdpmmk2yy.1` (Delhi household food waste):** Measures *household* waste rather than restaurant kitchen wastage, and direct API file download was unavailable.
- **`indian_food.csv` (`lovnishverma`, `BSD-2-Clause`):** Kept untouched as reference only (255 Indian dishes, only 1 Biryani row).

---

## 3. Data Cleaning Challenges & Forensic Discoveries
Full audit: [`reports/data_quality_audit.txt`](../reports/data_quality_audit.txt)
- **Cross-source ID collision:** `Swiggy.csv`'s URL suffix (`-258`) is a sequential `restaurant_no`, *not* a true Swiggy platform ID — joining it to `rest.json` would have paired *Pizza Hut, Ahmedabad* with *Chinita Real Mexican Food, Bangalore*.
- **Legitimate POS duplicates:** `97` identical rows appeared in UK POS orders. Cross-checking `Total products` proved **73 of 78 affected orders** match the reported line count → kept as valid separate entries (e.g., dish customizations).
- **Malformed rows mixed into menus:** `16` rows in `Swiggy.csv` held `'₹600 FOR TWO'` inside item `price` with `NaN` item names — excluded and logged.
- **Unrated & extreme values:** `95,737` unique Swiggy restaurants had `'--'` ratings (preserved as `NULL`, never imputed); `50` raw Swiggy costs (`<=0` or `>₹20,000`), `68` Zomato ratings, and `57` Zomato costs were set to `NULL`.
- **Unicode / `utf8mb4`:** Non-ASCII characters appeared in `Swiggy.csv` (`menu_category`: 49 rows, `item_name`: 43 rows) and `zomato_bengaluru` (`restaurant_name`: 61 rows, up to 287 UTF-8 bytes) — required `utf8mb4_0900_ai_ci` in MySQL.

---

## 4. End-to-End Implementation Flow
1. **Python Cleaning (`src/clean_real_data.py`):** Produces 4 clean CSVs (`291,492` rows) while preserving `data/raw_sources/` untouched.
2. **SQLite Reference (`src/run_sql_analysis.py`):** Loads clean CSVs and executes `Q1–Q9` for a fast portable benchmark.
3. **MySQL 8.0 (`sql/mysql_load_data.py`, `mysql_analytics_queries.sql`, `mysql_validation.py`):** Batched `utf8mb4` ETL using `.env` secrets, `DECIMAL` financial types, `CHECK` constraints, composite indexes, `Q1–Q14` (CTEs, `LAG()`, `DENSE_RANK()`, 7-day rolling averages), and **9 / 9 `EXACT MATCH`** vs SQLite.
4. **Python Statistical EDA (`src/eda_pipeline.py`, `generate_reports.py`, `build_notebook.py`):** IQR outlier checks, Welch *t*-tests, `11` Matplotlib/Seaborn PNG charts, `eda_report.html`, `business_insights_report.md`, validated Jupyter notebook, and **14 / 14 `EXACT MATCH`** vs SQL.
5. **Power BI Desktop (`Biryani Intelligence Studio`):** Live MySQL-connected `.pbip` (TMDL v1600 + 6-page PBIR report), custom dark SaaS theme JSON, `192px` left sidebar with `PageNavigation` action buttons, **47 DAX measures**, `1` genuine active relationship (`DimDate_UK[Date]` → `UKTakeawayOrders[order_date]`), **0 schema errors**, saved locally as `BiryaniBusinessAnalytics.pbix` (`12.16 MB`), and **6 live `1145×652` screenshots** published.

---

## 5. Honest Scope & Limitations
No legitimate public dataset in this project provides **COGS, gross profit/margins, discounts, kitchen inventory, restaurant food wastage, multi-branch Indian chain P&L, or customer IDs / retention cohorts**. Those metrics are deliberately omitted rather than fabricated.
