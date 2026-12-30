# Power BI Live DAX Validation Report

**Live Instance:** `PBIDesktop-BiryaniBusinessAnalytics-61253` (`localhost:61253`, upgraded **47-measure** model)  
**Connection Source:** MySQL `biryani_business_analytics` (via `MySQL.Database("localhost:3306", ...)` & `MySQL Connector/NET 26.10.0`)  
**Validation Tool:** Microsoft `powerbi-modeling-mcp` (`dax_query_operations -> Execute`)

---

## 1. Loaded Table Row Counts

| Power BI Table | Expected (MySQL) | Live Power BI DAX `COUNTROWS` | Status |
|---|---:|---:|---|
| `SwiggyIndiaRestaurants` | `160,621` | `160,621` | **EXACT MATCH** |
| `SwiggyIndiaMenus` | `48,948` | `48,948` | **EXACT MATCH** |
| `ZomatoBengaluru` | `7,105` | `7,105` | **EXACT MATCH** |
| `UKTakeawayOrders` | `74,818` | `74,818` | **EXACT MATCH** |
| `DimDate_UK` | `1,433` days (`2015-09-01`–`2019-08-03`) | `1,433` | **EXACT MATCH** |

## 2. Live DAX Measure Reconciliation (vs MySQL 8.0 & Python)

### Swiggy India Restaurants (India, **INR ₹**)
| Measure | Live Power BI DAX | MySQL / Python | Status |
|---|---:|---:|---|
| `Total Restaurant Listings` | `160,621` | `160,621` | **EXACT MATCH** |
| `Biryani Restaurant Listings` | `24,830` | `24,830` | **EXACT MATCH** |
| `Biryani Listing %` | `15.46%` | `15.46%` | **EXACT MATCH** |
| `Avg Rating` (all rated) | `3.90` | `3.90` | **EXACT MATCH** |
| `Median Rating` | `4.0` | `4.0` | **EXACT MATCH** |
| `Biryani Avg Rating` | `3.77` | `3.77` | **EXACT MATCH** |
| `Non-Biryani Avg Rating` | `3.93` | `3.93` | **EXACT MATCH** |
| `Avg Cost for Two (INR)` | `₹285` | `₹285` | **EXACT MATCH** |
| `Median Cost for Two (INR)` | `₹250` | `₹250` | **EXACT MATCH** |
| `Rated Listings Count` | `64,884` | `64,884` | **EXACT MATCH** |
| `Total Cities Covered` | `554` | `554` | **EXACT MATCH** |

### Swiggy India Menus (Bangalore & Ahmedabad, **INR ₹**)
| Measure | Live Power BI DAX | MySQL / Python | Status |
|---|---:|---:|---|
| `Total Menu Items` | `48,948` | `48,948` | **EXACT MATCH** |
| `Biryani Menu Items` | `1,747` | `1,747` | **EXACT MATCH** |
| `Avg Menu Price (INR)` | `₹234.50` | — | Live Verified |
| `Median Menu Price (INR)` | `₹190.00` | — | Live Verified |
| `Avg Biryani Price (INR)` | `₹476.48` | `₹476.48` | **EXACT MATCH** |
| `Median Biryani Price (INR)` | `₹335.00` | `₹335.00` | **EXACT MATCH** |
| `Veg Menu Avg Price (INR)` | `₹197.74` | — | Live Verified |
| `Non-Veg Menu Avg Price (INR)` | `₹314.10` | — | Live Verified |
| `Veg Biryani Avg Price (INR)` | `₹380.36` | — | Live Verified |
| `Non-Veg Biryani Avg Price (INR)` | `₹516.66` | — | Live Verified |

### Zomato Bengaluru (India, **INR ₹**)
| Measure | Live Power BI DAX | MySQL / Python | Status |
|---|---:|---:|---|
| `Zomato Restaurant Listings` | `7,105` | `7,105` | **EXACT MATCH** |
| `Zomato Biryani Listings` | `954` | `954` | **EXACT MATCH** |
| `Zomato Biryani %` | `13.43%` | `13.43%` | **EXACT MATCH** |
| `Zomato Avg Rating` | `3.51` | `3.51` | **EXACT MATCH** |
| `Zomato Avg Cost for Two (INR)` | `₹540` | `₹540` | **EXACT MATCH** |
| `Online Ordering Availability %` | `52.46%` | — | Live Verified |
| `Table Booking Availability %` | `10.47%` | — | Live Verified |

### Independent UK Indian Takeaway POS (London, UK — **GBP £**)
| Measure | Live Power BI DAX | MySQL / Python | Status |
|---|---:|---:|---|
| `UK Total Revenue (GBP)` | `£446,517.45` | `£446,517.45` | **EXACT MATCH** |
| `UK Total Orders` | `13,397` | `13,397` | **EXACT MATCH** |
| `UK Total Line Items` | `74,818` | `74,818` | **EXACT MATCH** |
| `UK Units Sold` | `93,041` | `93,041` | **EXACT MATCH** |
| `UK Average Order Value (GBP)` | `£33.33` | `£33.33` | **EXACT MATCH** |
| `UK Biryani Revenue (GBP)` | `£28,463.10` | `£28,463.10` | **EXACT MATCH** |
| `UK Biryani Revenue Share %` | `6.37%` | `6.37%` | **EXACT MATCH** |
| `UK Biryani Orders` | `2,146` | `2,146` | **EXACT MATCH** |
| `UK Biryani Units Sold` | `2,738` | `2,738` | **EXACT MATCH** |
| `UK Biryani Avg Unit Price (GBP)` | `£10.42` | — | Live Verified |
| `UK Active Days` | `1,207` | `1,207` | **EXACT MATCH** |
| `UK Weekday Avg Daily Revenue (GBP)` | `£309.38` | `£309.38` | **EXACT MATCH** |
| `UK Weekend Avg Daily Revenue (GBP)` | `£521.25` | `£521.25` | **EXACT MATCH** |
| `UK Weekend Lift %` | `+68.5%` | `+68.5%` | **EXACT MATCH** |
| `UK Peak Ordering Hour` | `18:00` *(text formatted)* | `18:00` | **EXACT MATCH** |

## 3. Delivery & Visual QA Status
- **Model loaded from MySQL 8.0:** **PASS (`291,492 / 291,492` rows)**
- **Live DAX reconciliation vs MySQL & Python:** **100% `EXACT MATCH`**
- **Schema check (`report.json` vs MS `report/3.1.0/schema.json`):** **`0` errors**
- **Peak hour display fix:** Updated `UK Peak Ordering Hour` from numeric `00\:00` (displayed `00:18`) to `FORMAT(..., "00") & ":00"` → displays **`18:00`**.
- **PBIX saved locally:** `powerbi/BiryaniBusinessAnalytics.pbix` (`12.16 MB`, valid ZIP, `222` entries; intentionally gitignored to avoid redistributing embedded third-party data).
- **Dashboard screenshots:** All **6 live `1145×652` PNGs** captured, visually inspected, and published in `reports/dashboard_screenshots/`.
