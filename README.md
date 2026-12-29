# Indian Biryani Market Intelligence and Restaurant Sales Analytics Platform

![Data](https://img.shields.io/badge/Data-100%25%20Real%20Public%20Datasets-10B981?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.14%20%7C%20Pandas%20%7C%20SciPy-3776AB?style=flat-square&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0.46%20(utf8mb4)-4479A1?style=flat-square&logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%7C%20TMDL%20%7C%20PBIR%20%7C%20DAX-F2C811?style=flat-square&logo=powerbi&logoColor=black)

An end-to-end, recruiter-ready Data Analytics portfolio project (**Biryani Intelligence Studio**) built exclusively on **291,492 verified real-world public records** — **zero synthetic data, zero Faker, zero fabricated metrics, and zero forced cross-source joins**.

> **Critical Scope Distinction:** Indian datasets (Swiggy & Zomato, **INR ₹**) are **public restaurant listings and menu-pricing snapshots — NOT sales transactions**. Actual transaction-level sales (**GBP £**) come solely from an independent London, UK Indian takeaway POS dataset (`2015-09-01` – `2019-08-03`). This project does **not** measure Indian branch profitability, inventory, food wastage, or customer retention.

---

## 1. Project Introduction & Business Problem
Restaurants and food-delivery brands operating in competitive biryani markets need reliable answers on **market saturation, pricing positioning, rating quality, online-order dynamics, and real ordering demand patterns**.

Many public portfolio projects rely on synthetic CSVs or blindly join unrelated files. This platform models real-world analyst discipline:
- **Preserves original source files untouched**
- **Isolates currencies & geographies strictly** (**India INR ₹** market snapshots vs **London, UK GBP £** real POS sales)
- **Prevents silent data errors** through forensic key validation
- **Reconciles every headline metric** across **Python → SQLite → MySQL 8.0 → Power BI DAX**

## 2. Project Objectives
1. Audit, clean, and document real Indian food-delivery listing/menu datasets and independent Indian takeaway POS order records.
2. Architect a normalized, UTF-8-safe **MySQL 8.0** database with exact `DECIMAL` financial types, constraints, and indexes.
3. Validate analytics with **CTEs, window functions (`LAG`, `DENSE_RANK`, rolling averages)**, and dual-engine SQL reconciliation.
4. Perform statistical **Python EDA** (IQR outliers, Welch *t*-tests) and generate executive visual, HTML, Markdown, and notebook reports.
5. Deliver a live MySQL-connected **Power BI** project (`.pbip` / TMDL / PBIR) with **47 DAX measures** and **6 themed report pages**.

## 3. Technology Stack
- **Python 3.14:** `pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `jinja2`, `nbformat`, `PyMySQL`, `python-dotenv`, `sqlite3`
- **Databases:** **MySQL Server 8.0.46** (`InnoDB`, `utf8mb4_0900_ai_ci`) + **SQLite** reference DB
- **BI & Visualization:** **Power BI Desktop v2.161.851.0** (`PBIP`, `TMDL` compatibility 1600, `PBIR`, **47 DAX measures**), Matplotlib & Seaborn
- **Workflow & Docs:** Jupyter Notebook, Markdown, Mermaid diagrams, HTML report

## 4. Architecture Diagram
Full view: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

```mermaid
flowchart LR
    A["4 Real Public Sources\n(313,373 raw rows)"] --> B["Python Forensic Audit\n& Cleaning Pipeline"]
    B --> C["4 Cleaned CSVs\n(291,492 rows)"]
    C --> D["SQLite Reference DB\n(Q1–Q9)"]
    C --> E["MySQL 8.0 (utf8mb4)\n(Q1–Q14 + Indexes)"]
    D -. "9/9 EXACT MATCH" .-> E
    C --> F["Python EDA + 11 PNGs\n+ HTML/MD + Notebook"]
    D -. "14/14 EXACT MATCH" .-> F
    E --> G["Power BI Desktop (.pbip)\n43 DAX | 6 Report Pages"]
```

## 5. Dataset Sources & Descriptions
Full URLs, licenses, retrieval dates, and excluded datasets: [DATA_SOURCES.md](DATA_SOURCES.md) | Column definitions: [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)

| Table / Source | Geography & Currency | Nature of Data | Raw → Cleaned Rows | Key Limitation |
|---|---|---|---:|---|
| `swiggy_india_restaurants` (`CC0-1.0`) | India, 554 cities (**INR ₹**) | Public Swiggy **listings** | 181,404 → **160,621** | Snapshot only — **NOT** sales |
| `swiggy_india_menus` | Bangalore & Ahmedabad (**INR ₹**) | Public Swiggy **menus** | 50,046 → **48,948** | Listed prices — **NOT** sales |
| `zomato_bengaluru` | Bengaluru (**INR ₹**) | Public Zomato **listings** | 7,105 → **7,105** | Snapshot only — **NOT** sales |
| `uk_indian_takeaway_orders` | **London, UK** (**GBP £**) | Genuine **POS orders** (`2015-09`–`2019-08`) | 74,818 → **74,818** | Separate country/currency; no COGS |

> **GitHub Redistribution Note:** `.gitignore` intentionally excludes `.env`, `data/raw_sources/`, `data/cleaned/`, `data/*.db`, and `powerbi/*.pbix` so third-party licensed datasets and private credentials are **never** accidentally published.

## 6. Data Cleaning Methodology
Full forensic log: [reports/data_quality_audit.txt](reports/data_quality_audit.txt)
- **False Join Prevented:** Proven that `Swiggy.csv`'s URL numeric suffix is a local sequential `restaurant_no` (`1..350`) colliding with real Swiggy IDs in `rest.json` (*Pizza Hut, Ahmedabad* vs *Chinita Real Mexican Food, Bangalore*) — **no join created**.
- **Duplicate Forensic Check:** In UK POS orders, `97` identical rows appeared as duplicates. Cross-checking `Total products` proved **73 of 78 affected orders** match the reported line count → **genuine separate POS entries kept**.
- **Swiggy India:** Removed **20,783** multi-zone duplicate restaurant IDs; converted **50** extreme/invalid `cost_for_two` values (`<=0` or `>₹20,000`) to `NULL`; preserved **95,737** unrated (`'--'`) unique listings honestly as `NULL`.
- **Swiggy Menus:** Excluded **16** malformed restaurant-summary rows mixed into item rows (`'FOR TWO'` in `price`) and removed **1,082** duplicate menu lines (**0 nulls remain**).
- **Zomato Bengaluru:** Converted **68** out-of-range ratings and **57** `<=0` costs to `NULL`.

## 7. MySQL Database Architecture
Documentation: [docs/SQL_DOCUMENTATION.md](docs/SQL_DOCUMENTATION.md) | Validation: [reports/mysql_validation_report.md](reports/mysql_validation_report.md)
- Database **`biryani_business_analytics`** (`utf8mb4` / `utf8mb4_0900_ai_ci`) preserving all non-ASCII characters found in Swiggy menus and Zomato Bengaluru names.
- **4 independent source tables + `etl_load_audit`** with `DECIMAL` financial types, `CHECK` constraints, primary keys, and composite indexes.
- **14 analytical queries (`Q1–Q14`)** using CTEs, `LAG()`, `DENSE_RANK()`, share-of-total window functions, and 7-day rolling averages — verified in [reports/mysql_analysis_results.txt](reports/mysql_analysis_results.txt).
- **Reconciliation:** **9 / 9 comparable queries = `EXACT MATCH`** vs SQLite.

## 8. Python EDA & Automated Reporting
Script guide: [docs/PYTHON_DOCUMENTATION.md](docs/PYTHON_DOCUMENTATION.md) | Notebook: [notebooks/biryani_business_eda.ipynb](notebooks/biryani_business_eda.ipynb)
- **Interactive HTML Report:** [reports/eda_report.html](reports/eda_report.html)
- **Insights & Recommendations:** [reports/business_insights_report.md](reports/business_insights_report.md)
- **11 Publication-Grade PNG Charts** in `reports/visualizations/` (strictly separating INR & GBP)
- **Reconciliation:** **14 / 14 Python metrics = `EXACT MATCH`** vs SQL.

### Verified Analytical Visualizations (Python EDA)
| Swiggy India Cities & Biryani Share (INR ₹) | Biryani Menu Pricing: BLR vs AMD (INR ₹) |
|---|---|
| ![Swiggy Top Cities](reports/visualizations/01_swiggy_top_cities_market_share_inr.png) | ![Swiggy Menu Pricing](reports/visualizations/04_swiggy_menu_biryani_pricing_inr.png) |

| UK POS Monthly Revenue & MoM Growth (GBP £) | UK POS Weekday vs Weekend Lift (GBP £) |
|---|---|
| ![UK Monthly Trend](reports/visualizations/07_uk_pos_monthly_revenue_trend_gbp.png) | ![UK Weekend Lift](reports/visualizations/10_uk_pos_weekday_weekend_gbp.png) |

## 9. Power BI Dashboard Features — **Biryani Intelligence Studio**
Docs: [powerbi/DESIGN_SYSTEM.md](powerbi/DESIGN_SYSTEM.md) | [powerbi/DATA_MODEL.md](powerbi/DATA_MODEL.md) | [powerbi/DAX_MEASURES.md](powerbi/DAX_MEASURES.md) | [powerbi/POWER_QUERY_NOTES.md](powerbi/POWER_QUERY_NOTES.md) | Theme: [powerbi/BiryaniIntelligenceStudio.json](powerbi/BiryaniIntelligenceStudio.json)
- **Format:** `powerbi/BiryaniBusinessAnalytics.pbip` (TMDL v1600 + 6-page PBIR enhanced report), connected live to MySQL `biryani_business_analytics`.
- **Luxury Dark Editorial SaaS Design:** `#151820` dark canvas, `#1B1F29` persistent `192px` left sidebar with **6 live `PageNavigation` buttons**, `#242A35` rounded (`10px`) containers, warm cream `#F4EFE6` Georgia titles, Terracotta `#D97745`, Muted Gold `#D6AE69`, Muted Green `#729B82`, Muted Red `#C66E68`.
- **Model:** 5 tables, **47 DAX measures**, `Biryani Protein` calculated column, **1 genuine active relationship** (`DimDate_UK[Date]` → `UKTakeawayOrders[order_date]`).
- **Pages:** `1. India Market Overview`, `2. City Intelligence`, `3. Menu Price Intelligence`, `4. Competitive Intelligence` *(India INR ₹)*; `5. UK Sales Command Center` *(with Hourly × Day-of-Week Heatmap Matrix)*, `6. Biryani Product Intel` *(GBP £ — London, UK)*.
- **Dashboard Screenshots Folder:** [reports/dashboard_screenshots/README.md](reports/dashboard_screenshots/README.md) *(Power BI live screenshots pending manual capture after Refresh & Save As `.pbix` in GUI; Python charts are not substituted as Power BI screenshots).*

## 10. Key Verified Business Insights
Full breakdown (separating facts from hypotheses): [reports/business_insights_report.md](reports/business_insights_report.md)
- **Swiggy India (INR ₹):** Hyderabad (**22.3%**), Bangalore (**21.9%**), and Chennai (**20.1%**) lead Biryani density among top-12 metros; Ahmedabad (**6.9%**) and Jaipur (**7.2%**) show lower saturation. Rated Biryani listings score lower (**3.77★ vs 3.93★**, Welch *p* < 0.0001) despite higher cost for two (**₹309 vs ₹281**), and **52.0%** are unrated.
- **Swiggy Menus (INR ₹):** Family/handi packs skew mean prices above medians — benchmark single-serve pricing against the **median (`₹335`)**, not the mean (`₹476.48`).
- **Zomato Bengaluru (INR ₹):** Venues enabling both online ordering & table booking average **3.91★** across 545 ratings (₹828) vs **3.29★** across 65 ratings (₹396) with neither *(correlation, not causation)*.
- **UK Takeaway POS (GBP £, separate source):** **£446,517.45** across **13,397** orders (**£33.33** AOV); Biryani contributes **£28,463.10 (6.37%)**. Weekends average **£521.25/day** vs **£309.38/day** (**+68.5%**, Welch *p* < 0.0001); peak hour is **18:00** (**3,800** orders).

## 11. Project Limitations (Honest Scope)
These analyses are **NOT** supported by available public datasets and are **NOT** claimed:
- No **COGS, gross profit, margins, or discounts**
- No **kitchen inventory, stockouts, or restaurant food wastage**
- No **multi-branch Indian chain P&L** or **customer IDs / retention / LTV**
- Indian Swiggy/Zomato data represents **listings & menu prices**, NOT actual sales

## 12. Setup & Reproduction Instructions
```powershell
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Configure local MySQL credentials (NEVER commit .env)
Copy-Item .env.example .env
# Edit .env with your local MySQL host, user, and password

# 3. Clean data & build SQLite reference DB (requires source files in data/raw_sources/)
python src/clean_real_data.py
python src/run_sql_analysis.py

# 4. Load MySQL 8.0 & validate against SQLite
python sql/mysql_load_data.py
python sql/mysql_validation.py

# 5. Run Python EDA, generate 11 charts, HTML/MD reports & Jupyter notebook
python src/eda_pipeline.py
python src/generate_reports.py
python src/build_notebook.py

# 6. Open Power BI Project (requires Power BI Desktop + MySQL Connector/NET)
Start-Process powerbi/BiryaniBusinessAnalytics.pbip
```

## 13. Final Summary & Resume Bullets
See [docs/FINAL_PROJECT_SUMMARY.md](docs/FINAL_PROJECT_SUMMARY.md) for the full project summary and **two ready-to-use resume bullet versions** (Concise & Technical).
