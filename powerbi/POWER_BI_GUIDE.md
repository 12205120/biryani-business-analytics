# Power BI Preparation Guide (Real Public Data Only)

This guide translates our **4 verified real-world datasets** into a truthful, recruiter-ready Power BI model — **without forcing fake relationships** between unrelated sources or fabricating unavailable metrics (like COGS, gross profit, branch revenue, or inventory).

---

## 1. Data Model Architecture (Truthful Multi-Source Model)

Because our 4 datasets come from **independent real-world sources** (3 Indian listing/menu snapshots in **INR** + 1 London, UK takeaway POS dataset in **GBP**), **DO NOT** merge them into one fake Star Schema! Instead, build a clean **multi-area Power BI semantic model**:

1. **Star Schema #1 — Real Sales Transactions (London, UK — GBP £)**
   - **Fact Table:** `FactUKTakeawayOrders` (`uk_indian_takeaway_orders_clean.csv`, 74,818 rows)
   - **Dimension Table:** `DimDate` (generated Calendar table from `2015-09-01` to `2019-08-03`)
   - **Relationship:** `DimDate[Date]` (`1`) → (`*`) `FactUKTakeawayOrders[order_date]` (Single-direction filter)
2. **Independent Table — Swiggy India Nationwide Listings (India — INR ₹)**
   - `SwiggyIndiaRestaurants` (`swiggy_india_restaurants_clean.csv`, 160,621 rows)
3. **Independent Table — Swiggy India Menu Pricing (Bangalore & Ahmedabad — INR ₹)**
   - `SwiggyIndiaMenus` (`swiggy_india_menus_clean.csv`, 48,948 rows)
4. **Independent Table — Zomato Bengaluru Listings (India — INR ₹)**
   - `ZomatoBengaluru` (`zomato_bengaluru_clean.csv`, 7,105 rows)

> **Interview talking point:** Explaining *why* you kept UK GBP sales disconnected from Swiggy India INR listings (and why you rejected the colliding `restaurant_no` join!) immediately demonstrates real senior-level data modeling judgment.

---

## 2. Core DAX Measures (Strictly Supported by Real Data)

### Page Group A — Swiggy India Market (INR ₹)
```dax
Total Swiggy Restaurants =
COUNTROWS(SwiggyIndiaRestaurants)

Biryani Restaurants =
CALCULATE(
    COUNTROWS(SwiggyIndiaRestaurants),
    SwiggyIndiaRestaurants[is_biryani_tagged] = TRUE()
)

Biryani Market Share % =
DIVIDE([Biryani Restaurants], [Total Swiggy Restaurants], 0)

Avg Swiggy Rating (Rated Only) =
AVERAGE(SwiggyIndiaRestaurants[rating])

Avg Cost For Two (INR) =
AVERAGE(SwiggyIndiaRestaurants[cost_for_two_inr])
```

### Page Group B — Swiggy Menu Pricing (Bangalore & Ahmedabad, INR ₹)
```dax
Total Menu Items =
COUNTROWS(SwiggyIndiaMenus)

Biryani Menu Items =
CALCULATE(
    COUNTROWS(SwiggyIndiaMenus),
    SwiggyIndiaMenus[is_biryani_item] = TRUE()
)

Median Biryani Price (INR) =
CALCULATE(
    MEDIAN(SwiggyIndiaMenus[price_inr]),
    SwiggyIndiaMenus[is_biryani_item] = TRUE()
)
```

### Page Group C — Zomato Bengaluru (INR ₹)
```dax
Zomato Biryani Restaurants =
CALCULATE(
    COUNTROWS(ZomatoBengaluru),
    ZomatoBengaluru[is_biryani_tagged] = TRUE()
)

Zomato Avg Rating =
AVERAGE(ZomatoBengaluru[rating])
```

### Page Group D — Real POS Sales (London, UK — GBP £)
```dax
UK Total Revenue (GBP) =
SUM(FactUKTakeawayOrders[line_revenue_gbp])

UK Total Orders =
DISTINCTCOUNT(FactUKTakeawayOrders[order_number])

UK Avg Order Value (GBP) =
DIVIDE([UK Total Revenue (GBP)], [UK Total Orders], 0)

UK Units Sold =
SUM(FactUKTakeawayOrders[quantity])

UK Biryani Revenue (GBP) =
CALCULATE(
    [UK Total Revenue (GBP)],
    FactUKTakeawayOrders[is_biryani_item] = TRUE()
)

UK Biryani Revenue Share % =
DIVIDE([UK Biryani Revenue (GBP)], [UK Total Revenue (GBP)], 0)

UK Revenue MoM Growth % =
VAR PrevMonthRev =
    CALCULATE(
        [UK Total Revenue (GBP)],
        DATEADD(DimDate[Date], -1, MONTH)
    )
RETURN
    DIVIDE([UK Total Revenue (GBP)] - PrevMonthRev, PrevMonthRev, BLANK())
```

---

## 3. Recommended Dashboard Pages

| Page | Source & Currency | KPI Cards | Key Visuals & Slicers | Business Questions Answered |
|---|---|---|---|---|
| **1. Executive Data Overview** | All 4 Sources (clearly labeled) | Total Swiggy Listings, Biryani Share %, UK POS Orders, UK Revenue (£) | Scope/Limitations banner + Data Freshness table | What real data do we have, what countries/currencies apply, and what is *not* measurable? |
| **2. India Biryani Market (Swiggy)** | Swiggy India (INR ₹) | Total Restaurants, Biryani-Tagged, Share %, Avg Cost for Two | Top-15 Cities clustered bar, Rating histogram, Biryani vs Other comparison; Slicers: `city`, `is_biryani_tagged` | Which Indian cities have the highest Biryani density and price positioning? |
| **3. Menu Pricing & Veg/Non-Veg** | Swiggy Menus (INR ₹) | Total Items, Biryani Items, Median Biryani Price | Price distribution box/bar by `city` & `veg_or_non_veg`, Drill-through page to Restaurant Menu | How are Biryani dishes priced across Veg vs Non-Veg in Bangalore vs Ahmedabad? |
| **4. Zomato Bengaluru Competition** | Zomato Bengaluru (INR ₹) | Biryani Listings, Avg Rating, Online Order % | Scatter: Avg Cost vs Rating (bubble = votes), Matrix: `online_order` × `table_booking`; Slicer: `area` | Does online ordering or table booking correlate with higher ratings/votes? |
| **5. Real POS Sales (London, UK)** | UK Takeaway POS (GBP £) | Revenue (£), Orders, AOV (£), Biryani Share % | Monthly Revenue + MoM Growth line/column chart, Weekend vs Weekday bar, Hourly order curve, Top-10 Biryani dishes; Slicers: `Year`, `is_weekend`, `is_biryani_item` | When do real Indian takeaway customers order, which Biryani dishes drive revenue, and how much do weekends lift sales? |

---

## 4. What Cannot Be Built (And Why We Refuse To Fake It)
- **Branch-level P&L / Gross Profit / COGS / Discounts:** Unavailable in public real datasets.
- **Inventory Turnover / Stockout / Food Wastage Dashboard:** No genuine public Indian restaurant kitchen inventory/wastage ledger is available.
- **Customer Cohort / Retention / LTV:** Real POS data contains `order_number` only — no customer identifier.
