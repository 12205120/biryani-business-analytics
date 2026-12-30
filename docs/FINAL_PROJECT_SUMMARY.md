# Final Project Summary & Resume Bullets

## 1. Actual Verified Dataset Row Counts (Zero Synthetic Data)

| Dataset / Table | Geography & Currency | Nature of Data | Raw Rows | Cleaned Rows | MySQL Rows | Power BI Live Rows |
|---|---|---|---:|---:|---:|---:|
| `swiggy_india_restaurants` | India, 554 cities (**INR ₹**) | Public listings *(NOT sales)* | 181,404 | **160,621** | **160,621** | **160,621** |
| `swiggy_india_menus` | Bangalore & Ahmedabad (**INR ₹**) | Menu prices *(NOT sales)* | 50,046 | **48,948** | **48,948** | **48,948** |
| `zomato_bengaluru` | Bengaluru (**INR ₹**) | Public listings *(NOT sales)* | 7,105 | **7,105** | **7,105** | **7,105** |
| `uk_indian_takeaway_orders` | London, UK (**GBP £**) | Real POS orders (`2015-09`–`2019-08`) | 74,818 | **74,818** | **74,818** | **74,818** |
| **Total Real Records** | — | — | **313,373** | **291,492** | **291,492** | **291,492** |

*(Plus `DimDate_UK` calculated calendar table in Power BI: `1,433` days strictly for `uk_indian_takeaway_orders`.)*

---

## 2. Verified Analytical Findings
- **Swiggy India (INR ₹, listings):** `24,830` / `160,621` (**15.46%**) restaurants are Biryani-tagged. Highest Biryani share among top-12 metros: **Hyderabad (22.3%)**, **Bangalore (21.9%)**, **Chennai (20.1%)**; lowest: **Ahmedabad (6.9%)**, **Jaipur (7.2%)**, **Delhi (10.6%)**. Rated Biryani restaurants average **3.77★** vs **3.93★** for others (Welch *p* < 0.0001) despite higher mean cost for two (**₹309 vs ₹281**). **52.0%** of Biryani listings are unrated.
- **Swiggy Menus (INR ₹):** `1,747` Biryani items across 350 restaurants (median **₹335.00**, mean **₹476.48** — skewed upward by family/handi packs). Veg Biryani mean **₹380.36** vs Non-Veg Biryani mean **₹516.66**.
- **Zomato Bengaluru (INR ₹):** `954` / `7,105` (**13.43%**) Biryani-tagged. Online ordering enabled on **52.46%** of all listings; table booking on **10.47%**. Biryani venues offering both average **3.91★** across 545 ratings (₹828 for two) vs **3.29★** across 65 ratings (₹396) with neither *(correlation, not causation)*.
- **London, UK Takeaway POS (GBP £, separate source):** **£446,517.45** across **13,397** orders (**93,041** units, **£33.33** AOV, **1,207** active days). Biryani generated **£28,463.10** (**6.37%**, `2,146` orders), led by **Chicken Biryani (£7,671.45)**. Weekends average **£521.25/day** vs weekdays **£309.38/day** (**+68.5%**, Welch *p* < 0.0001). Peak hour: **18:00** (**3,800** orders, **£132,945.50**).

---

## 3. Technology & Validation Matrix
- **Python (Pandas, NumPy, SciPy, Matplotlib, Seaborn, Jinja2, nbformat):** Forensic audit, cleaning, Welch t-tests, 11 PNG charts, HTML EDA report, Markdown insights report, validated Jupyter notebook.
- **SQLite + MySQL 8.0.46 (`utf8mb4`):** Exact `DECIMAL` schemas, `CHECK` constraints, composite indexes, CTEs, `LAG()`, `DENSE_RANK()`, 7-day rolling averages. **9 / 9 comparable queries = `EXACT MATCH`** (`reports/mysql_validation_report.md`).
- **Python vs SQL:** **14 / 14 metrics = `EXACT MATCH`** (`reports/eda_metrics_summary.json`).
- **Power BI Desktop v2.161.851.0 (`.pbip` / TMDL v1600 / PBIR):** Live connection to MySQL `biryani_business_analytics` (`291,492` rows refreshed), **43 DAX measures**, **1 active relationship** (`DimDate_UK[Date]` → `UKTakeawayOrders[order_date]`), **6 themed pages** (India INR vs UK GBP). **Live DAX checks = `100% EXACT MATCH`** (`reports/powerbi_dax_validation.md`).

---

## 4. Known Limitations (Honest & Transparent)
- **No COGS / gross profit / margin / discount data** in available public sources.
- **No kitchen inventory, stockout, or restaurant food wastage records.**
- **No multi-branch Indian chain P&L or customer IDs / retention cohorts.**
- **India Swiggy/Zomato datasets are listing/menu snapshots — NOT sales transactions.**
- **Manual GUI final step pending:** Save the open `.pbip` as `.pbix` (`File → Save As`) and capture actual Power BI Desktop screenshots into `reports/dashboard_screenshots/`.

---

## 5. Two Professional Resume Bullet Versions

### Version A — Concise / Impact-Focused (3 bullets — best for 1-page resumes)
- **Biryani Business Analytics Platform** | *Python, MySQL 8.0, SQLite, Power BI, DAX*
  - Engineered an end-to-end analytics pipeline over **291,492 verified public records** across 4 independent Indian food-delivery (INR) and UK takeaway POS (GBP) sources — resolving a cross-source ID collision, preserving 73 valid POS duplicate-item orders, and excluding **21,881** duplicate/malformed entries (`20,783` + `1,082` + `16`).
  - Built a `utf8mb4` **MySQL 8.0** database (exact `DECIMAL` schemas, `CHECK` constraints, composite indexes, CTEs, `LAG`/`DENSE_RANK` window queries) and reconciled **100%** of KPIs across **SQLite, MySQL, Python (Pandas/SciPy), and 43 live Power BI DAX measures**.
  - Designed a 6-page **Power BI** (`.pbip`/TMDL/PBIR) dashboard and automated HTML/Markdown EDA reports with 11 Matplotlib/Seaborn visuals — uncovering a **+68.5% weekend revenue lift** (UK POS, *p* < 0.0001), **52% unrated Biryani listings**, and city-level Biryani saturation gaps across **554 Indian cities** (Hyderabad **22.3%** vs Ahmedabad **6.9%**).

### Version B — Detailed / Technical (5 bullets — best for BI / Data Engineer roles)
- **Biryani Business Analytics Platform** | *Python (Pandas, NumPy, SciPy, Matplotlib, Seaborn), MySQL 8.0, SQLite, Power BI (TMDL, PBIR, DAX)*
  - Audited and cleaned **313,373 raw records → 291,492 verified rows** from 4 real-world sources (`Swiggy India` CC0-1.0, `Swiggy Menus`, `Zomato Bengaluru`, and London UK POS orders), strictly isolating INR market snapshots from GBP transactional sales and documenting unavailable metrics (COGS, inventory, retention) without fabrication.
  - Prevented a **silent false join** via forensic key validation after discovering `Swiggy.csv`'s URL suffix collided with true Swiggy IDs in `rest.json`, and validated `Total products` counts to retain legitimate repeated POS line items instead of blindly dropping revenue.
  - Architected `biryani_business_analytics` in **MySQL 8.0 (`utf8mb4_0900_ai_ci`)** with automated batched Python ETL (`PyMySQL`, `.env` secret management), `etl_load_audit` tracking, `CHECK` constraints, composite indexes, and 14 analytical queries using CTEs, `LAG()`, `DENSE_RANK()`, and 7-day rolling averages (**9/9 `EXACT MATCH`** vs SQLite).
  - Executed statistical EDA (IQR outlier profiling, Welch *t*-tests) and automated delivery of **11 publication-grade charts**, a self-contained **HTML report (`Jinja2`)**, a validated **Jupyter notebook (`nbformat`)**, and an evidence-based recommendations brief separating measured facts from hypotheses.
  - Delivered a live-connected **Power BI Desktop `.pbip` project** (TMDL compatibility 1600, 6-page PBIR report with distinct India/INR and UK/GBP themes, `DimDate_UK` hierarchy, **43 DAX measures**, single genuine active relationship), verified live via `powerbi-modeling-mcp` (`dax_query_operations`) at **100% match** against MySQL.
