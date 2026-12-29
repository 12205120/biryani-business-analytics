# Data Sources & Provenance Register

All datasets used in the **Biryani Business Analytics Platform** are **genuine, real-world public datasets**.  
**Zero** synthetic rows, **zero** Faker/random records, **zero** augmented values, and **zero** fabricated joins are used.

Original downloaded source files are preserved **unchanged** in `data/raw_sources/`.

---

## Active Datasets Used in Analysis

### 1. Swiggy India Nationwide Restaurant Listings
- **Local Raw File:** `data/raw_sources/ashishjangra_swiggy_india/rest.json.zip`
- **Local Cleaned File:** `data/cleaned/swiggy_india_restaurants_clean.csv`
- **Source URL:** https://github.com/AshishJangra27/datasets/tree/main/Swiggy%20Restaurants
- **Original Platform / Origin:** Scraped from Swiggy India (`swiggy.com`); originally published by Ashish Jangra on Kaggle & mirrored on GitHub.
- **License:** `CC0-1.0` (Public Domain Dedication — repository `LICENSE` file).
- **Repo Created / Last Updated:** Created `2023-07-04` | Updated `2026-11-14` | Downloaded `2026-12-29`.
- **Data Period:** Point-in-time historical scraping snapshot (exact scrape timestamp not embedded in JSON; **not** a time series).
- **Geography & Currency:** India (554 cities after deduplication) | **INR (₹)**.
- **Data Type:** **Public restaurant listings** — **NOT** sales transactions, revenue, or order volumes.

### 2. Swiggy India Restaurant Menus (Bangalore & Ahmedabad)
- **Local Raw File:** `data/raw_sources/selvajenner_swiggy_menus/Swiggy.csv`
- **Local Cleaned File:** `data/cleaned/swiggy_india_menus_clean.csv`
- **Source URL:** https://github.com/SelvaJenner/SQL_Swiggy-Restaurant-Analysis-and-Insights
- **Original Platform / Origin:** Scraped from `swiggy.com` restaurant menu pages (each row includes its Swiggy URL).
- **License:** Not specified in GitHub repo (publicly shared for educational/portfolio analysis; verify rights before commercial redistribution).
- **Repo Created / Last Updated:** Created `2023-07-18` | Updated `2023-07-18` | Downloaded `2026-12-29`.
- **Data Period:** Point-in-time menu snapshot (exact scrape date not recorded in CSV).
- **Geography & Currency:** India — Bangalore & Ahmedabad only | **INR (₹)**.
- **Data Type:** **Public menu items & listed prices** — **NOT** actual sales transactions, quantities sold, or food costs.
- **Join Warning:** The numeric suffix on `restaurant_link` in `Swiggy.csv` is just a local sequential `restaurant_no` and collides with real Swiggy numeric IDs in `rest.json` (e.g., ID `258` is *Pizza Hut, Ahmedabad* in `Swiggy.csv` vs *Chinita Real Mexican Food, Bangalore* in `rest.json`). Therefore, these two files are **NOT joined**.

### 3. Zomato Bengaluru Restaurant Listings
- **Local Raw File:** `data/raw_sources/pranavmunusamy_swiggy_zomato_blr/zomato_bangalore.csv`
- **Local Cleaned File:** `data/cleaned/zomato_bengaluru_clean.csv`
- **Source URL:** https://github.com/pranavmunusamy/swiggy-vs-zomato-intelligence
- **Original Platform / Origin:** Public Kaggle Zomato Bengaluru release (documented in repository README).
- **License:** Not specified in GitHub repo (public educational dataset; verify original Kaggle license before commercial use).
- **Repo Created / Last Updated:** Created `2026-06-14` | Downloaded `2026-12-29`.
- **Data Period:** Point-in-time snapshot (exact scrape date not embedded in CSV).
- **Geography & Currency:** India — Bengaluru only | **INR (₹)**.
- **Data Type:** **Public restaurant listings** — **NOT** sales transactions.

### 4. Real Indian Takeaway Restaurant POS Orders (London, UK — Independent Source)
- **Local Raw File:** `data/raw_sources/kaggle_indian_takeaway_uk/restaurant-1-orders.csv`
- **Local Cleaned File:** `data/cleaned/uk_indian_takeaway_orders_clean.csv`
- **Source URL:** https://huggingface.co/datasets/CQ-AI/Financial_datasets/resolve/main/restaurant-1-orders.csv (mirror of Kaggle *"Takeaway Food Orders"*, London Indian takeaway POS export).
- **License:** Kaggle source marked `"Data files © Original Authors"` — educational/analytical use only.
- **Downloaded:** `2026-12-29`.
- **Data Period:** `2015-09-01` to `2019-08-03` (genuine multi-year POS order timestamps).
- **Geography & Currency:** **London, United Kingdom** | **GBP (£)** — **NOT India and NOT INR**.
- **Data Type:** **Genuine Point-of-Sale (POS) order line items** from one independent Indian takeaway restaurant.
- **Integration Rule:** **MUST be analyzed completely separately** from all Swiggy/Zomato India datasets.
- **Missing Fields (honestly unavailable):** No product cost/COGS, no gross profit, no discounts, no customer ID/PII, no branch ID, and no inventory/wastage counts.

---

## Downloaded But Excluded Sources

| File | Source | Reason Excluded |
|------|--------|-----------------|
| `swiggy_bangalore.csv` | `pranavmunusamy/swiggy-vs-zomato-intelligence` | Audit found **650 rows with 596 exact duplicates** and only **31 unique restaurants**. Too narrow and duplicated for reliable market analysis. |
| `indian_food.csv` | `lovnishverma/datasets` (`BSD-2-Clause`) | General Indian dish reference table (255 rows, only 1 biryani row). Preserved untouched as reference only. |

## Considered But Rejected Sources (Not Downloaded)
- **`gauravmalik26/food-delivery-dataset` & `saurabhbadole/zomato-delivery-operations-analytics-dataset` (Kaggle):** Rejected because community evaluations document opaque provenance and proxy/synthetic origins rather than verified real production logs.
- **Mendeley Data `10.17632/4gdpmmk2yy.1` ("Household Food waste in Delhi, India", CC BY 4.0):** Measures *household* food waste rather than restaurant kitchen wastage, and the Mendeley API did not expose downloadable files directly.

---

## Honest Coverage Matrix (Original Requirements vs Real Data Reality)

| Business Area | Available? | Source | Notes |
|---|---|---|---|
| Real sales volume, orders, AOV & revenue | **Yes (UK only, GBP)** | `uk_indian_takeaway_orders_clean.csv` | Sep 2015 – Aug 2019 from 1 UK Indian takeaway, including 10 real Biryani varieties. **Not** India/INR. |
| Real Indian market sizing & city Biryani share | **Yes (India, INR)** | `swiggy_india_restaurants_clean.csv` | 160,621 unique Swiggy restaurants across 554 cities; listing data only. |
| Real Indian Biryani menu pricing & Veg/Non-Veg | **Yes (India, INR)** | `swiggy_india_menus_clean.csv` | 48,948 menu items across 350 restaurants (Bangalore & Ahmedabad). |
| Real ratings, votes & online-order availability | **Yes (India, INR)** | `zomato_bengaluru_clean.csv` | 7,105 Bengaluru listings. |
| Multi-branch revenue (8 Indian branches) | **No** | — | Not publicly available; not fabricated. |
| Product cost (COGS) & Gross Profit | **No** | — | Not publicly available; not fabricated. |
| Inventory (opening/closing/received stock) | **No** | — | Not publicly available; not fabricated. |
| Restaurant food wastage | **No** | — | Not publicly available; not fabricated. |
| Discounts & customer personal details | **No** | — | Not publicly available; not fabricated. |
