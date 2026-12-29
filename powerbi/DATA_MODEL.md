# Power BI Semantic Model Documentation — Biryani Business Analytics Platform

**Project File:** `powerbi/BiryaniBusinessAnalytics.pbip`  
**Brand / Theme:** **BIRYANI INTELLIGENCE STUDIO** (`powerbi/BiryaniIntelligenceStudio.json` dark luxury theme)  
**Semantic Model Format:** TMDL (Compatibility Level `1600`, validated via Microsoft `powerbi-modeling-mcp`)  
**Total Tables:** `5` (`4` imported from MySQL `biryani_business_analytics` + `1` calculated DAX date dimension)  
**Total Measures:** `47`  
**Total Relationships:** `1` (strictly genuine!)

---

## 1. Tables & Source Mapping

| Power BI Table | Source | Country / Currency | Mode | Expected Rows | Grain |
|---|---|---|---|---:|---|
| `SwiggyIndiaRestaurants` | MySQL `swiggy_india_restaurants` | India / **INR ₹** | Import | `160,621` | 1 unique Swiggy restaurant listing *(NOT sales)* |
| `SwiggyIndiaMenus` | MySQL `swiggy_india_menus` | India / **INR ₹** | Import | `48,948` | 1 listed menu item *(NOT sales)* |
| `ZomatoBengaluru` | MySQL `zomato_bengaluru` | India / **INR ₹** | Import | `7,105` | 1 Zomato Bengaluru listing *(NOT sales)* |
| `UKTakeawayOrders` | MySQL `uk_indian_takeaway_orders` | London, UK / **GBP £** | Import | `74,818` | 1 real POS order line item (`2015-09-01` – `2019-08-03`) |
| `DimDate_UK` | Calculated DAX (`CALENDAR`) | London, UK (dates only) | Import | `1,433` | 1 calendar day (`2015-09-01` – `2019-08-03`) |

---

## 2. Relationships

| From Table & Column | Cardinality | To Table & Column | Filter Direction | Status |
|---|---|---|---|---|
| `UKTakeawayOrders[order_date]` | `*` (Many) | `DimDate_UK[Date]` | Single (Dim → Fact) | **Active** |

### Intentionally Unrelated Tables (Data Integrity Rule)
- **`SwiggyIndiaRestaurants` ↔ `SwiggyIndiaMenus`:** **NO relationship.** Forensic audit proved `Swiggy.csv`'s URL numeric suffix is a local sequential `restaurant_no` (1–350) that collides with real Swiggy platform IDs in `rest.json`.
- **`UKTakeawayOrders` ↔ India tables:** **NO relationship.** Different country (London, UK vs India), different currency (GBP £ vs INR ₹), and completely independent business.
- **`DimDate_UK` ↔ India tables:** **NO relationship.** Swiggy/Zomato datasets are point-in-time snapshots without transaction dates.

---

## 3. Hierarchies & Calculated Columns
- **`DimDate_UK` → `UK Date Hierarchy`:** `Year` → `Quarter` → `Month` (`MonthName`, sorted by `MonthNumber`) → `Date`
- **`SwiggyIndiaRestaurants[Biryani Segment]`:** `"Biryani-Tagged"` vs `"Other Restaurants"`
- **`SwiggyIndiaRestaurants[Rating Band]`:** `4.5 - 5.0 (Top)`, `4.0 - 4.4 (Strong)`, `3.5 - 3.9 (Average)`, `Below 3.5`, `Unrated`
- **`SwiggyIndiaMenus[Price Band]`:** `Budget (< INR 200)`, `Mid-Range (INR 200-349)`, `Premium (INR 350-599)`, `Family / Luxury (INR 600+)`
- **`ZomatoBengaluru[Service Model]`:** `"Online: Yes/No | Booking: Yes/No"`
- **`UKTakeawayOrders[Biryani Protein]`:** `"Chicken"`, `"Lamb"`, `"Seafood"`, `"Vegetable"`, `"Other Biryani"`, `"Non-Biryani Dish"` (derived strictly from `item_name`)
