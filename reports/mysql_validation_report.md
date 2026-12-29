# MySQL Validation Report — Biryani Business Analytics Platform

- **MySQL Database:** `biryani_business_analytics`
- **Reference SQLite DB:** `data/biryani_real_analytics.db`

## 1. Row Count & Primary Key Integrity

| Table | CSV Rows | SQLite Rows | MySQL Rows | Distinct PK (MySQL) | Status |
|---|---:|---:|---:|---:|---|
| `swiggy_india_restaurants` | 160,621 | 160,621 | 160,621 | 160,621 | **PASS** |
| `swiggy_india_menus` | 48,948 | 48,948 | 48,948 | 48,948 | **PASS** |
| `zomato_bengaluru` | 7,105 | 7,105 | 7,105 | 7,105 | **PASS** |
| `uk_indian_takeaway_orders` | 74,818 | 74,818 | 74,818 | 74,818 | **PASS** |

## 2. Analytical Query Reconciliation (MySQL vs SQLite)

| Query | Status | Notes |
|---|---|---|
| Q1: Top 12 Indian Cities — Swiggy Market Share (INR) | **EXACT MATCH** | Identical cell-by-cell |
| Q2: Swiggy India — Biryani-Tagged vs Other Benchmark (INR) | **EXACT MATCH** | Identical cell-by-cell |
| Q3: Swiggy Menus — Biryani Pricing by City & Veg/Non-Veg (INR) | **EXACT MATCH** | Identical cell-by-cell |
| Q4: Zomato Bengaluru — Online Ordering vs Table Booking (INR) | **EXACT MATCH** | Identical cell-by-cell |
| Q5: UK POS — Top 10 Biryani Dishes by Revenue (GBP) | **EXACT MATCH** | Identical cell-by-cell |
| Q6: UK POS — Top 10 Overall Dishes by Revenue (GBP) | **EXACT MATCH** | Identical cell-by-cell |
| Q7: UK POS — Weekend vs Weekday Daily Average (GBP) | **EXACT MATCH** | Identical cell-by-cell |
| Q8: UK POS — Monthly Revenue & MoM Growth % (Jul 2018 – Jul 2019, GBP) | **EXACT MATCH** | Identical cell-by-cell |
| Q9: UK POS — Peak Ordering Hours (Top 8, GBP) | **EXACT MATCH** | Identical cell-by-cell |

## 3. Difference Details
Zero discrepancies across all 9 analytical queries.

## 4. Overall Result
- Row count & PK integrity: **PASS**
