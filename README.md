<div align="center">

# 🍛 Indian Biryani Market Intelligence & Restaurant Sales Analytics Platform

**Biryani Intelligence Studio** — An end-to-end Data Analytics portfolio project built exclusively on **291,492 verified real-world public records**.

![Data](https://img.shields.io/badge/Data-100%25%20Real%20Public%20Datasets-10B981?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.14%20%7C%20Pandas%20%7C%20SciPy-3776AB?style=flat-square&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0.46%20(utf8mb4)-4479A1?style=flat-square&logo=mysql&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Reference%20DB-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%7C%20TMDL%20%7C%20PBIR%20%7C%20DAX-F2C811?style=flat-square&logo=powerbi&logoColor=black)

[Architecture](#-architecture) · [Datasets](#-dataset-sources--scope) · [Insights](#-key-verified-insights) · [Power BI](#-power-bi-dashboard--biryani-intelligence-studio) · [Screenshots](#-power-bi-dashboard-screenshots) · [Setup](#-setup--reproduction)

</div>

> **⚠️ Critical Scope & Integrity Distinction:**  
> Indian datasets (Swiggy & Zomato, **INR ₹**) are **public restaurant listings and menu-pricing snapshots — NOT sales transactions**. Actual transaction-level sales (**GBP £**) come solely from an independent **London, UK** Indian takeaway POS dataset (`2015-09-01` – `2019-08-03`). This project does **not** fabricate or claim Indian branch profitability, COGS, inventory, food wastage, or customer retention.

---

## 📊 At-a-Glance Verified Metrics

| India Market Snapshots (**INR ₹** · *Listings & Menus, NOT Sales*) | | Independent UK POS (**GBP £** · *Real Sales, Separate Source*) | |
|---|---:|---|---:|
| Swiggy India Unique Restaurants (`554` cities) | **160,621** | Total POS Orders (`2015-09` – `2019-08`) | **13,397** |
| Biryani-Tagged Swiggy Listings (`15.46%`) | **24,830** | Total POS Revenue (`GBP`) | **£446,517.45** |
| Swiggy Menu Items (`BLR & AMD` · `1,747` Biryani) | **48,948** | Biryani Revenue (`6.37%` · `2,146` orders) | **£28,463.10** |
| Zomato Bengaluru Listings (`954` Biryani) | **7,105** | Average Order Value (`AOV`) | **£33.33** |
| Swiggy Biryani Median Menu Price | **₹335.00** | Weekend Daily Revenue Lift (*p* < 0.0001) | **+68.5%** |

---

## 🧭 Business Problem & Objectives
Food-delivery brands and restaurant analysts need trustworthy answers on **market saturation, pricing positioning, rating quality, service capabilities, and real ordering demand**. Instead of relying on synthetic CSVs or blindly joining unrelated files, this platform models real-world senior analyst discipline:

1. **Forensic Data Governance:** Preserve raw source files untouched, verify every join key, and isolate currencies/geographies (`INR ₹` vs `GBP £`).
2. **Production-Style SQL:** Build a `utf8mb4` **MySQL 8.0** database with exact `DECIMAL` currency types, `CHECK` constraints, composite indexes, CTEs, and window functions (`LAG`, `DENSE_RANK`, rolling averages).
3. **Statistical Python EDA:** Profile distributions, detect IQR outliers, run Welch *t*-tests, and automate HTML, Markdown, PNG, and Jupyter deliverables.
4. **Modern Power BI Engineering:** Deliver a dark executive **PBIP / TMDL / PBIR** project (`Biryani Intelligence Studio`) with a custom theme JSON, **47 DAX measures**, and **6 themed report pages**.
5. **Cross-Stack Verification:** Reconcile every KPI across **Python → SQLite → MySQL 8.0 → Power BI DAX**.

---

## 🛠 Technology Stack

| Layer | Tools & Techniques |
|---|---|
| **Python 3.14** | `pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `jinja2`, `nbformat`, `PyMySQL`, `python-dotenv`, `sqlite3` |
| **Databases** | **MySQL Server 8.0.46** (`InnoDB`, `utf8mb4_0900_ai_ci`) + **SQLite** reference database |
| **Business Intelligence** | **Power BI Desktop v2.161.851.0** (`PBIP`, `TMDL v1600`, `PBIR`, **47 DAX measures**, custom theme JSON) |
| **Documentation & Reports** | Jupyter Notebook, Mermaid diagrams, styled HTML report, Markdown |

---

## 🏗 Architecture
Full diagram & design principles: **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**

```mermaid
flowchart LR
    A["4 Real Public Sources\n(313,373 raw rows)"] --> B["Python Forensic Audit\n& Cleaning Pipeline"]
    B --> C["4 Cleaned CSVs\n(291,492 rows)"]
    C --> D["SQLite Reference DB\n(Q1–Q9)"]
    C --> E["MySQL 8.0 (utf8mb4)\n(Q1–Q14 + Indexes)"]
    D -. "9/9 EXACT MATCH" .-> E
    C --> F["Python EDA + 11 PNGs\n+ HTML/MD + Notebook"]
    D -. "14/14 EXACT MATCH" .-> F
    E --> G["Power BI Desktop (.pbip)\n47 DAX | 6 Report Pages"]
```

---

## 📁 Dataset Sources & Scope
Full URLs, licenses, retrieval dates, and rejected datasets: **[DATA_SOURCES.md](DATA_SOURCES.md)** · Column definitions: **[docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)**

| Table / Source | Geography & Currency | Nature of Data | Raw → Cleaned Rows | Key Limitation |
|---|---|---|---:|---|
| `swiggy_india_restaurants` (`CC0-1.0`) | India, `554` cities (**INR ₹**) | Public Swiggy **listings** | `181,404` → **`160,621`** | Snapshot only — **NOT** sales |
| `swiggy_india_menus` | Bangalore & Ahmedabad (**INR ₹**) | Public Swiggy **menus** | `50,046` → **`48,948`** | Listed prices — **NOT** sales |
| `zomato_bengaluru` | Bengaluru (**INR ₹**) | Public Zomato **listings** | `7,105` → **`7,105`** | Snapshot only — **NOT** sales |
| `uk_indian_takeaway_orders` | **London, UK** (**GBP £**) | Genuine **POS orders** (`2015-09`–`2019-08`) | `74,818` → **`74,818`** | Separate country/currency; no COGS |

> **🔒 GitHub Redistribution & Security Note:** `.gitignore` excludes `.env`, `data/raw_sources/`, `data/cleaned/`, `data/*.db`, `powerbi/*.pbix`, and `**/.pbi/cache.abf` so private credentials and third-party datasets are **never** published without permission.

---

## 🧹 Forensic Data Cleaning & Validation Highlights
Full cleaning log: **[reports/data_quality_audit.txt](reports/data_quality_audit.txt)**

- **Silent False Join Prevented:** Verified that `Swiggy.csv`'s URL numeric suffix is a local sequence ID (`1..350`) colliding with real Swiggy IDs in `rest.json` (*Pizza Hut, Ahmedabad* vs *Chinita Real Mexican Food, Bangalore*) — **refused to join**.
- **Legitimate POS Duplicates Preserved:** Of `97` identical rows in UK POS orders, cross-checking `Total products` proved **73 of 78 affected orders** match the reported line count — **real separate POS entries kept** instead of blindly deleting revenue.
- **Swiggy India:** Removed **20,783** multi-zone duplicate IDs; converted **50** invalid `cost_for_two` values (`<=0` or `>₹20,000`) to `NULL`; preserved **95,737** unrated (`'--'`) unique listings honestly as `NULL`.
- **Swiggy Menus:** Excluded **16** malformed summary rows (`'FOR TWO'` in `price`) and removed **1,082** duplicate menu lines (**0 nulls remain**).
- **Zomato Bengaluru:** Converted **68** out-of-range ratings and **57** `<=0` costs to `NULL`.

### Cross-Stack Reconciliation Scorecard
| Verification Check | Result | Report |
|---|---|---|
| SQLite ↔ MySQL 8.0 (`Q1–Q9`) | **9 / 9 `EXACT MATCH`** | [reports/mysql_validation_report.md](reports/mysql_validation_report.md) |
| Python Pandas ↔ SQL (`14` metrics) | **14 / 14 `EXACT MATCH`** | [reports/eda_metrics_summary.json](reports/eda_metrics_summary.json) |
| Power BI `report.json` vs MS `report/3.1.0` schema | **`0` validation errors** | Fixed `reportVersionAtImport` object format |
| Power BI Live DAX (`47`-measure model) | **100% `EXACT MATCH`** | [reports/powerbi_dax_validation.md](reports/powerbi_dax_validation.md) |

---

## 🗄 MySQL Database & Python EDA
- **SQL Docs:** [docs/SQL_DOCUMENTATION.md](docs/SQL_DOCUMENTATION.md) · **Live Outputs (`Q1–Q14`):** [reports/mysql_analysis_results.txt](reports/mysql_analysis_results.txt)
- **Python Docs:** [docs/PYTHON_DOCUMENTATION.md](docs/PYTHON_DOCUMENTATION.md) · **Notebook:** [notebooks/biryani_business_eda.ipynb](notebooks/biryani_business_eda.ipynb)
- **Reports:** [reports/eda_report.html](reports/eda_report.html) · [reports/business_insights_report.md](reports/business_insights_report.md)

### Verified Python EDA Visualizations (`reports/visualizations/`)
| Swiggy India Cities & Biryani Share (**INR ₹**) | Biryani Menu Pricing: BLR vs AMD (**INR ₹**) |
|---|---|
| ![Swiggy Top Cities](reports/visualizations/01_swiggy_top_cities_market_share_inr.png) | ![Swiggy Menu Pricing](reports/visualizations/04_swiggy_menu_biryani_pricing_inr.png) |

| UK POS Monthly Revenue & MoM Growth (**GBP £**) | UK POS Weekday vs Weekend Lift (**GBP £**) |
|---|---|
| ![UK Monthly Trend](reports/visualizations/07_uk_pos_monthly_revenue_trend_gbp.png) | ![UK Weekend Lift](reports/visualizations/10_uk_pos_weekday_weekend_gbp.png) |

---

## 🎨 Power BI Dashboard — *Biryani Intelligence Studio*
Docs: [DESIGN_SYSTEM.md](powerbi/DESIGN_SYSTEM.md) · [DATA_MODEL.md](powerbi/DATA_MODEL.md) · [DAX_MEASURES.md](powerbi/DAX_MEASURES.md) · [POWER_QUERY_NOTES.md](powerbi/POWER_QUERY_NOTES.md) · Theme: [BiryaniIntelligenceStudio.json](powerbi/BiryaniIntelligenceStudio.json)

- **Format:** `powerbi/BiryaniBusinessAnalytics.pbip` (TMDL v1600 + 6-page PBIR report), connected live to MySQL `biryani_business_analytics`.
- **Design System:** Dark executive SaaS theme (`#151820` canvas, `#1B1F29` persistent `192px` left sidebar with **6 live `PageNavigation` buttons**, `#242A35` rounded cards, `#F4EFE6` Georgia titles, Terracotta `#D97745`, Gold `#D6AE69`, Green `#729B82`, Red `#C66E68`).
- **Semantic Model:** `5` tables, **47 DAX measures**, `Biryani Protein` calculated column, **`1` genuine active relationship** (`DimDate_UK[Date]` → `UKTakeawayOrders[order_date]`).

---

## 🖼 Power BI Dashboard Screenshots
Live captures directly from **Power BI Desktop (`BIRYANI INTELLIGENCE STUDIO`)** connected to MySQL `biryani_business_analytics` (`291,492` verified rows — **INR ₹** and **GBP £** strictly separated).

| Page 1 — India Market Overview (**INR ₹**) | Page 2 — City Intelligence (**INR ₹**) |
|---|---|
| ![India Market Overview](reports/dashboard_screenshots/01_india_market_overview.png) | ![City Intelligence](reports/dashboard_screenshots/02_city_market_analysis.png) |
| *Swiggy India hero KPIs (`161K` listings, `25K` Biryani, `15.5%` share, `3.90` avg rating), Top Cities bar, Donut & segment table.* | *`554` Indian cities, `15.5%` Biryani concentration, `₹285` avg / `₹250` median cost for two & sub-area intelligence matrix.* |

| Page 3 — Menu Price Intelligence (**INR ₹**) | Page 4 — Competitive Intelligence (**INR ₹**) |
|---|---|
| ![Menu Price Intelligence](reports/dashboard_screenshots/03_biryani_menu_pricing.png) | ![Bengaluru Competitive Intelligence](reports/dashboard_screenshots/04_bengaluru_competitive_intelligence.png) |
| *Median (`₹335.00`) vs Mean (`₹476.48`) Biryani pricing, Veg (`₹380.36`) vs Non-Veg (`₹516.66`), Bangalore vs Ahmedabad & Price Bands.* | *Zomato Bengaluru (`7,105` listings, `954` Biryani), online ordering (`52.5%`), table booking (`10.5%`), top areas & positioning table.* |

| Page 5 — UK Sales Command Center (**GBP £**) | Page 6 — Biryani Product Intelligence (**GBP £**) |
|---|---|
| ![UK Sales Command Center](reports/dashboard_screenshots/05_uk_restaurant_sales.png) | ![UK Biryani Product Intelligence](reports/dashboard_screenshots/06_uk_biryani_product_analysis.png) |
| *London, UK POS (`£446.52K`, `13K` orders, `£33.33` AOV, `18:00` peak), Monthly trend, Weekday vs Weekend & Hourly × Day-of-Week Matrix.* | *Biryani revenue (`£28.46K`, `6.37%` share, `2,146` orders, `£10.42` avg unit price), Top varieties & Chicken/Lamb/Seafood/Veg donut.* |

Screenshot inventory: **[reports/dashboard_screenshots/README.md](reports/dashboard_screenshots/README.md)**

---

## 💡 Key Verified Insights
Full analysis (clearly separating **Observations**, **Hypotheses**, and **Recommendations**): **[reports/business_insights_report.md](reports/business_insights_report.md)**

- **India Market Saturation (Swiggy, INR ₹):** Hyderabad (**22.3%**), Bangalore (**21.9%**), and Chennai (**20.1%**) lead Biryani density among top-12 metros, while Ahmedabad (**6.9%**), Jaipur (**7.2%**), and Delhi (**10.6%**) are less saturated.
- **Rating Quality Gap (Swiggy, INR ₹):** Rated Biryani restaurants average **3.77★** vs **3.93★** for non-Biryani listings (Welch *p* < 0.0001) despite higher cost for two (**₹309 vs ₹281**), and **52.0%** remain unrated.
- **Menu Price Skew (Swiggy Menus, INR ₹):** Family/handi packs pull average prices far above medians — benchmark single-serve dishes against the **median (`₹335`)**, not the mean (`₹476.48`).
- **Service-Model Correlation (Zomato BLR, INR ₹):** Venues enabling both online ordering & table booking average **3.91★** (`545` ratings, `₹828`) vs **3.29★** (`65` ratings, `₹396`) with neither *(correlation reflecting maturity, not causation)*.
- **UK POS Demand Patterns (London, UK — GBP £):** **£446,517.45** across **13,397** orders (`£33.33` AOV); Biryani contributes **£28,463.10 (6.37%)**, led by Chicken & Chicken Tikka (`46.2%` of Biryani revenue). Weekends lift daily revenue by **+68.5%** (`£521.25` vs `£309.38`, Welch *p* < 0.0001); peak hour is **18:00** (`3,800` orders).

---

## ⚠️ Project Limitations (Honest Scope)
These analyses are **NOT** supported by available public datasets and are **NOT** claimed:
- No **COGS, gross profit, margins, or discounts**
- No **kitchen inventory, stockouts, or restaurant food wastage**
- No **multi-branch Indian chain P&L** or **customer IDs / retention / LTV**
- Indian Swiggy/Zomato datasets represent **public listings & menu prices**, NOT actual sales

---

## 🚀 Setup & Reproduction
```powershell
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Configure local MySQL credentials (NEVER commit .env)
Copy-Item .env.example .env
# Edit .env with your local MySQL host, user, and password

# 3. Clean source datasets & build SQLite reference DB (see DATA_SOURCES.md for download URLs)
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

---

## 📚 Portfolio, Technical & Interview Guides
| Guide | Purpose |
|---|---|
| [docs/PROJECT_WALKTHROUGH.md](docs/PROJECT_WALKTHROUGH.md) | Full end-to-end story: selection, rejected sources, cleaning & architecture |
| [docs/KEY_BUSINESS_INSIGHTS.md](docs/KEY_BUSINESS_INSIGHTS.md) | 5 verified business insights separating facts, interpretations & next steps |
| [docs/TECHNICAL_DECISIONS.md](docs/TECHNICAL_DECISIONS.md) | 10 ADR-style engineering decisions across SQL, Python, Git & Power BI |
| [docs/INTERVIEW_PREPARATION.md](docs/INTERVIEW_PREPARATION.md) | 10 likely technical interview questions with project-grounded answers |
| [docs/RESUME_PROJECT_DESCRIPTION.md](docs/RESUME_PROJECT_DESCRIPTION.md) | Concise 3-bullet resume entry, interview pitch, skills & verified metrics |
| [docs/FINAL_PROJECT_SUMMARY.md](docs/FINAL_PROJECT_SUMMARY.md) | Executive scorecard & cross-stack validation summary |
