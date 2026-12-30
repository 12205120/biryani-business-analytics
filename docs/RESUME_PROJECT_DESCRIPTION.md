# Resume Project Description — Biryani Intelligence Studio

> All metrics below are **100% verified** from real public datasets — zero fabricated revenue, cost savings, or performance claims.

---

## 1. Concise 3-Bullet Resume Version (Recommended for 1-Page Resumes)

**Indian Biryani Market Intelligence & Restaurant Sales Analytics Platform** | *Python, MySQL 8.0, SQLite, Power BI (PBIP/TMDL/DAX)*
- Audited, cleaned, and modeled **291,492 verified public records** (`313,373` raw) across 4 independent Indian delivery (INR) and London, UK takeaway POS (GBP) sources — preventing a cross-source ID collision, retaining 73 valid repeated POS order lines, and excluding **21,881** duplicate/malformed rows (`20,783` + `1,082` + `16`).
- Architected a `utf8mb4` **MySQL 8.0** database (exact `DECIMAL` currency types, `CHECK` constraints, composite indexes, CTEs, `LAG`/`DENSE_RANK`/rolling window queries) with `.env` secret management and reconciled **100%** of KPIs across **SQLite, MySQL, Python (Pandas/SciPy), and 47 live Power BI DAX measures**.
- Designed a dark-executive 6-page **Power BI** (`.pbip`/TMDL/PBIR) dashboard (*Biryani Intelligence Studio*) and automated HTML/Markdown/notebook EDA with 11 Matplotlib/Seaborn visuals — revealing **Hyderabad (22.3%) vs Ahmedabad (6.9%)** Biryani saturation gaps, **52.0% unrated** Swiggy Biryani listings, a **₹335 median vs ₹476.48 mean** price skew, and a **+68.5% UK weekend revenue lift** (*p* < 0.0001).

---

## 2. Detailed Project Explanation (For Interviews & LinkedIn)
I built **Biryani Intelligence Studio** as an end-to-end Data Analytics platform using **100% real-world public data** rather than synthetic CSVs. The project analyzes two strictly separated business lenses:
1. **Indian Market Intelligence (INR ₹ — Public Listings & Menus, NOT Sales):** Nationwide Swiggy listings (`160,621` unique restaurants across `554` cities), Swiggy menu pricing (`48,948` items across `350` restaurants in Bangalore & Ahmedabad), and Zomato Bengaluru (`7,105` listings with online-ordering and table-booking flags).
2. **Real Transactional Demand (GBP £ — London, UK Takeaway POS):** `74,818` order line items (`13,397` orders, `£446,517.45` revenue across `1,207` active days from Sep 2015 – Aug 2019), including `10` real Biryani varieties (`£28,463.10`, `6.37%` share).

I enforced strict real-world data governance throughout: preserving raw files untouched, running forensic duplicate/ID-collision checks before joining anything, documenting what public data *cannot* answer (COGS, profit, inventory, wastage, retention), reconciling all metrics across Python → SQLite → MySQL 8.0 → Power BI DAX, and automating GitHub-safe documentation without exposing secrets or redistributing third-party raw data.

---

## 3. Technical Skills Demonstrated
- **Data Engineering & Quality:** Forensic profiling, regex parsing, UTF-8/`utf8mb4` handling, ID-collision testing, PK/FK integrity checks, reproducible `.env`-based batched ETL (`PyMySQL`).
- **SQL (MySQL 8.0 & SQLite):** DDL design, `DECIMAL` financial typing, `CHECK` constraints, composite indexing, CTEs, `LAG()`, `DENSE_RANK()`, partition shares, 7-day rolling windows, dual-engine reconciliation.
- **Python Analytics & Visualization:** Pandas, NumPy, SciPy (Welch *t*-tests, IQR outliers), Matplotlib, Seaborn, Jinja2 HTML reporting, `nbformat` Jupyter notebook generation.
- **Power BI & BI Design:** `PBIP` source-controlled projects, `TMDL` semantic modeling (v1600), `PBIR` schema debugging (`report/3.1.0`), custom theme JSON, **47 DAX measures**, interactive `PageNavigation` sidebar, matrix heatmaps.
- **Git & Portfolio Hygiene:** Preserving commit history, `.gitignore` security & license governance, secret scanning, technical & executive storytelling.

---

## 4. Verified Quantifiable Achievements
| Metric | Value | Source |
|---|---:|---|
| Raw records audited → cleaned rows loaded | `313,373` → **`291,492`** | `data_quality_audit.txt` |
| Duplicate/malformed rows caught & resolved | **`21,881`** (`20,783` + `1,082` + `16`) | `clean_real_data.py` |
| False cross-source ID collisions prevented | `46` colliding local IDs | `inspect_real_structures.py` |
| Valid repeated POS order entries preserved | **`73` of `78`** affected orders | `clean_real_data.py` |
| Cross-engine SQL reconciliation | **`9 / 9` `EXACT MATCH`** | `mysql_validation_report.md` |
| Python vs SQL reconciliation | **`14 / 14` `EXACT MATCH`** | `eda_metrics_summary.json` |
| Live Power BI DAX measures verified | **`47` measures** (`0` schema errors) | `powerbi_dax_validation.md` |
| Charts & dashboard pages delivered | **`11` Python PNGs + `6` live Power BI pages** | `reports/` |
