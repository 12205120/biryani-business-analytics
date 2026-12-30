# Technical Interview Preparation — 10 Likely Questions & Strong Answers

Grounded strictly in the real code, SQL, statistics, and Power BI model of **Biryani Intelligence Studio**:

---

### 1. *Why didn't you join `Swiggy.csv` and `rest.json` when both have Swiggy URLs ending in numbers?*
**Answer:** I ran a forensic key check in `src/inspect_real_structures.py` before trusting any join. Although `46 / 350` numeric suffixes overlapped, comparing restaurant names and cities caught a silent collision: ID `258` was *Pizza Hut (Ahmedabad)* in `Swiggy.csv` vs *Chinita Real Mexican Food (Bangalore)* in `rest.json`. The suffix in `Swiggy.csv` was just a sequential `restaurant_no`, not a true Swiggy platform ID. Avoiding that join prevented corrupting the entire analysis.

### 2. *You found 97 exact duplicate rows in the UK POS orders file — why didn't you drop them?*
**Answer:** In transactional POS data, identical lines inside the same order can be genuine separate entries (e.g., mild vs spicy customizations where the modifier column wasn't exported). I cross-checked the source `Total products` column against actual row counts per `Order Number`: **73 of the 78 affected orders** matched `Total products` exactly. Dropping them would have deleted real paid revenue.

### 3. *Why did you use `DECIMAL` instead of `FLOAT` in MySQL, and why `utf8mb4`?*
**Answer:** `FLOAT` uses IEEE-754 binary approximation, which can introduce penny-level rounding drift when summing `74,818` order lines (`£446,517.45`). `DECIMAL(10,2)` / `(12,2)` stores exact base-10 decimals. Profiling also showed non-ASCII characters in `Swiggy.csv` (`menu_category`: 49 rows, `item_name`: 43 rows) and `zomato_bengaluru` (`restaurant_name`: 61 rows, up to 287 UTF-8 bytes), so `utf8mb4` / `utf8mb4_0900_ai_ci` prevents silent truncation or garbled characters.

### 4. *Walk me through a window function you used in MySQL.*
**Answer:** In query `Q12` (`sql/mysql_analytics_queries.sql`), I used `LAG(revenue_gbp) OVER (ORDER BY order_year_month)` inside a monthly CTE to calculate exact Month-over-Month revenue growth % (`NULLIF` guards against divide-by-zero). In `Q14`, I used `AVG(revenue_gbp) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` for a 7-day rolling revenue trend, and in `Q10` I used `DENSE_RANK()` to rank dishes.

### 5. *Why did you report the median (`₹335`) alongside the mean (`₹476.48`) for Biryani menu prices?*
**Answer:** Menu prices are strongly right-skewed because family/handi packs reach `₹4,049`. That upper tail drags the mean **42% above** the median. For benchmarking a typical single-serve Biryani item, the median is far more representative — and flagging both prevents pricing decisions based on distorted averages.

### 6. *How did you verify that the weekend lift (+68.5%) and rating gap (3.77 vs 3.93) aren't random noise?*
**Answer:** Using `scipy.stats.ttest_ind(..., equal_var=False)` (Welch's *t*-test, which does not assume equal variance or equal sample sizes across weekday vs weekend or Biryani vs other listings). Both differences were statistically significant at **`p < 0.0001`**. I also explicitly noted *statistical significance ≠ practical causation* (e.g., on Zomato, table-booking venues have higher ratings due to maturity/format, not because turning on a booking toggle magically improves food).

### 7. *Why does your Power BI semantic model have only ONE relationship instead of connecting all 5 tables into one star schema?*
**Answer:** Because only **one** genuine relational link exists: `DimDate_UK[Date]` (`1`) → (`*`) `UKTakeawayOrders[order_date]`. Swiggy India and Zomato Bengaluru are independent point-in-time listing snapshots in **INR ₹**, while UK POS orders are multi-year transactions in **GBP £** from a different country and business. Forcing them into one star schema would violate modeling fundamentals and risk double-counting or mixing currencies.

### 8. *What PBIR / TMDL schema bug did you diagnose and fix in Power BI?*
**Answer:** When opening the project under `report/3.1.0/schema.json`, validation failed on `themeCollection.baseTheme.reportVersionAtImport` and `customTheme.reportVersionAtImport` because legacy string `"5.59"` is invalid in schema `3.1.0`. I fetched the official Microsoft JSON schema, confirmed `ThemeVersion` requires an object (`{"visual": "2.5.0", "report": "3.1.0", "page": "2.0.0"}`), applied a minimal fix backed up outside the PBIR folder, and confirmed `0` errors via `jsonschema.Draft7Validator`.

### 9. *How did you handle database security in Python and Git?*
**Answer:** Zero credentials are hardcoded in any script. `sql/mysql_load_data.py` and `sql/mysql_validation.py` read from a local gitignored `.env` via `python-dotenv` (with `getpass` interactive fallback), and `.env.example` contains blank keys only. Before pushing to GitHub, I ran a regex & literal password scan across all publishable files (`0` leaks) and gitignored `data/raw_sources/`, `data/cleaned/`, `data/*.db`, `powerbi/*.pbix`, and `**/.pbi/cache.abf`.

### 10. *What are the biggest limitations of this project, and what would you add if given internal restaurant data?*
**Answer:** Because public datasets don't expose proprietary financials or kitchen operations, this project cannot measure **COGS, gross profit/margin, discounts, inventory turnover, food wastage, multi-branch Indian chain P&L, or customer retention/LTV**. Given real POS + ERP + inventory exports, I would add a `FactInventory` daily stock ledger reconciled to `FactSales` (`closing = opening + received - sold - wastage`), ingredient recipe costing for gross margin %, and hashed `customer_id` cohorts for repeat-rate and LTV analysis.
