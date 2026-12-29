# SQL Queries & Database Documentation

All SQL assets live in `sql/` and run against **4 independent source-specific tables** — zero fake cross-source joins and zero fabricated cost/profit/inventory columns.

---

## 1. Script Inventory

| File | Engine | Purpose |
|---|---|---|
| `sql/01_create_tables.sql` | SQLite | Creates reference schema + indexes for `data/biryani_real_analytics.db` |
| `sql/02_analytics_queries.sql` | SQLite | Reference analytical queries (`Q1–Q9`) |
| `sql/mysql_create_database.sql` | MySQL 8.0 | Creates `biryani_business_analytics` with `utf8mb4` / `utf8mb4_0900_ai_ci` |
| `sql/mysql_create_tables.sql` | MySQL 8.0 | Creates 4 `InnoDB` tables + `etl_load_audit`, `DECIMAL` types, `CHECK` constraints & composite indexes |
| `sql/mysql_load_data.py` | Python + PyMySQL | Batched `utf8mb4` CSV loader reading credentials from `.env` + auditing counts |
| `sql/mysql_analytics_queries.sql` | MySQL 8.0 | Full analytical suite (`Q1–Q14`) with CTEs, window functions, and readable aliases |
| `sql/mysql_validation.py` | Python | Reconciles CSV ↔ SQLite ↔ MySQL row counts, PK uniqueness & `Q1–Q9` cell-by-cell |

---

## 2. MySQL Analytical Query Reference (`Q1–Q14`)

Full live outputs are saved in [reports/mysql_analysis_results.txt](../reports/mysql_analysis_results.txt).

| Query | Source Table & Currency | Business Question | Key SQL Technique | Verified Headline Result |
|---|---|---|---|---|
| **Q1** | `swiggy_india_restaurants` (INR) | Which top Indian cities have the highest Biryani listing share? | CTE + `HAVING` + `ROUND` | Hyderabad **22.3%**, Bangalore **21.9%**, Chennai **20.1%** |
| **Q2** | `swiggy_india_restaurants` (INR) | How do Biryani-tagged listings compare to other restaurants? | Conditional `CASE` + `GROUP BY` | Biryani **3.77★ / ₹309** vs Other **3.93★ / ₹281** |
| **Q3** | `swiggy_india_menus` / `restaurants` (INR) | How are Biryani listings distributed by rating band? | CTE + `SUM(COUNT(*)) OVER ()` | **52.0%** Unrated; only **1.2%** rate 4.5–5.0 |
| **Q4** | `swiggy_india_menus` (INR) | How do Veg vs Non-Veg Biryani prices compare by city? | `MIN` / `AVG` / `MAX` | Non-Veg avg **₹504.94** (BLR), **₹573.39** (AMD) |
| **Q5** | `swiggy_india_menus` (INR) | What is the price-band mix per city? | CTE + `PARTITION BY city` | BLR peaks Mid-Range (**34.1%**); AMD peaks Premium (**39.4%**) |
| **Q6** | `zomato_bengaluru` (INR) | Does online ordering / table booking correlate with ratings? | Multi-column `GROUP BY` | Both Yes = **3.91★** (545 ratings); Both No = **3.29★** (65) |
| **Q7** | `zomato_bengaluru` (INR) | Which Bengaluru areas hold the most Biryani listings? | Conditional `AVG(CASE ...)` | *Byresandra, Tavarekere, Madiwala* leads (**115**, 14.4%) |
| **Q8** | `uk_indian_takeaway_orders` (GBP) | What are the overall UK takeaway headline KPIs? | Distinct counts + conditional `SUM` | **£446,517.45**, **13,397** orders, **£33.33** AOV, **6.37%** Biryani |
| **Q9** | `uk_indian_takeaway_orders` (GBP) | Which Biryani dishes generate the most revenue? | `SUM(...) OVER ()` share % | Chicken Biryani **£7,671.45** (27.0% of Biryani rev) |
| **Q10** | `uk_indian_takeaway_orders` (GBP) | What are the top 10 dishes overall? | `DENSE_RANK()` window function | #1 Chicken Tikka Masala (**£22,133.35**) |
| **Q11** | `uk_indian_takeaway_orders` (GBP) | How do weekends compare to weekdays? | Daily CTE + `AVG` | Weekend **£521.25/day** vs Weekday **£309.38/day** (**+68.5%**) |
| **Q12** | `uk_indian_takeaway_orders` (GBP) | What is monthly revenue & MoM growth %? | `LAG()` window function | Jul 2018 – Jul 2019 series verified (`2019-05` peak **£17,099.65**) |
| **Q13** | `uk_indian_takeaway_orders` (GBP) | Which hours drive the most orders? | `GROUP BY order_hour` | Peak hour **18:00** (**3,800** orders, **£132,945.50**) |
| **Q14** | `uk_indian_takeaway_orders` (GBP) | What does July 2019 daily + 7-day rolling revenue look like? | `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` | Peak Sat `2019-07-06` (**31** orders, **£1,242.65**) |

## 3. Indexing & Optimization Strategy
- Composite indexes aligned to actual `WHERE`/`GROUP BY` predicates (e.g., `(city, is_biryani_tagged)`, `(is_biryani_item, city, veg_or_non_veg)`, `(is_biryani_tagged, online_order, table_booking)`, `(order_date, is_weekend)`).
- Exact `DECIMAL` columns prevent IEEE-754 floating-point drift on monetary totals.
- Validation check: **9 / 9 comparable queries = `EXACT MATCH`** between MySQL 8.0 and SQLite (see [reports/mysql_validation_report.md](../reports/mysql_validation_report.md)).
