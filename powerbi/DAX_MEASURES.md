# DAX Measures Reference — Biryani Business Analytics Platform

All **47** measures live inside their respective source tables (organized in Display Folders) and match our verified MySQL `biryani_business_analytics` SQL queries. Zero measures rely on unavailable data (no COGS, gross profit, discount, inventory, wastage, or customer retention).

---

## 1. `SwiggyIndiaRestaurants` (`Swiggy Market KPIs`, India — **INR ₹**)
| Measure | DAX Expression | Format |
|---|---|---|
| `Total Restaurant Listings` | `COUNTROWS(SwiggyIndiaRestaurants)` | `#,0` |
| `Biryani Restaurant Listings` | `CALCULATE(COUNTROWS(SwiggyIndiaRestaurants), SwiggyIndiaRestaurants[is_biryani_tagged] = TRUE())` | `#,0` |
| `Biryani Listing %` | `DIVIDE([Biryani Restaurant Listings], [Total Restaurant Listings], 0)` | `0.0%` |
| `Avg Rating` | `AVERAGE(SwiggyIndiaRestaurants[rating])` | `0.00` |
| `Median Rating` | `MEDIAN(SwiggyIndiaRestaurants[rating])` | `0.0` |
| `Biryani Avg Rating` | `CALCULATE([Avg Rating], SwiggyIndiaRestaurants[is_biryani_tagged] = TRUE())` | `0.00` |
| `Non-Biryani Avg Rating` | `CALCULATE([Avg Rating], SwiggyIndiaRestaurants[is_biryani_tagged] = FALSE())` | `0.00` |
| `Avg Cost for Two (INR)` | `AVERAGE(SwiggyIndiaRestaurants[cost_for_two_inr])` | `₹#,0` |
| `Median Cost for Two (INR)` | `MEDIAN(SwiggyIndiaRestaurants[cost_for_two_inr])` | `₹#,0` |
| `Rated Listings Count` | `COUNT(SwiggyIndiaRestaurants[rating])` | `#,0` |
| `Total Cities Covered` | `DISTINCTCOUNT(SwiggyIndiaRestaurants[city])` | `#,0` |

## 2. `SwiggyIndiaMenus` (`Menu Pricing KPIs`, India — **INR ₹**)
| Measure | DAX Expression | Format |
|---|---|---|
| `Total Menu Items` | `COUNTROWS(SwiggyIndiaMenus)` | `#,0` |
| `Biryani Menu Items` | `CALCULATE(COUNTROWS(SwiggyIndiaMenus), SwiggyIndiaMenus[is_biryani_item] = TRUE())` | `#,0` |
| `Avg Menu Price (INR)` | `AVERAGE(SwiggyIndiaMenus[price_inr])` | `₹#,0.00` |
| `Median Menu Price (INR)` | `MEDIAN(SwiggyIndiaMenus[price_inr])` | `₹#,0.00` |
| `Avg Biryani Price (INR)` | `CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[is_biryani_item] = TRUE())` | `₹#,0.00` |
| `Median Biryani Price (INR)` | `CALCULATE(MEDIAN(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[is_biryani_item] = TRUE())` | `₹#,0.00` |
| `Veg Menu Avg Price (INR)` | `CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[veg_or_non_veg] = "Veg")` | `₹#,0.00` |
| `Non-Veg Menu Avg Price (INR)` | `CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[veg_or_non_veg] = "Non-veg")` | `₹#,0.00` |
| `Veg Biryani Avg Price (INR)` | `CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[is_biryani_item] = TRUE(), SwiggyIndiaMenus[veg_or_non_veg] = "Veg")` | `₹#,0.00` |
| `Non-Veg Biryani Avg Price (INR)` | `CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[is_biryani_item] = TRUE(), SwiggyIndiaMenus[veg_or_non_veg] = "Non-veg")` | `₹#,0.00` |

## 3. `ZomatoBengaluru` (`Zomato BLR KPIs`, India — **INR ₹**)
| Measure | DAX Expression | Format |
|---|---|---|
| `Zomato Restaurant Listings` | `COUNTROWS(ZomatoBengaluru)` | `#,0` |
| `Zomato Biryani Listings` | `CALCULATE(COUNTROWS(ZomatoBengaluru), ZomatoBengaluru[is_biryani_tagged] = TRUE())` | `#,0` |
| `Zomato Biryani %` | `DIVIDE([Zomato Biryani Listings], [Zomato Restaurant Listings], 0)` | `0.0%` |
| `Zomato Avg Rating` | `AVERAGE(ZomatoBengaluru[rating])` | `0.00` |
| `Zomato Avg Cost for Two (INR)` | `AVERAGE(ZomatoBengaluru[avg_cost_for_two_inr])` | `₹#,0` |
| `Online Ordering Availability %` | `DIVIDE(CALCULATE(COUNTROWS(ZomatoBengaluru), ZomatoBengaluru[online_order] = "Yes"), [Zomato Restaurant Listings], 0)` | `0.0%` |
| `Table Booking Availability %` | `DIVIDE(CALCULATE(COUNTROWS(ZomatoBengaluru), ZomatoBengaluru[table_booking] = "Yes"), [Zomato Restaurant Listings], 0)` | `0.0%` |

## 4. `UKTakeawayOrders` (London, UK — **GBP £**)
| Measure | DAX Expression | Format |
|---|---|---|
| `UK Total Revenue (GBP)` | `SUM(UKTakeawayOrders[line_revenue_gbp])` | `£#,0.00` |
| `UK Total Orders` | `DISTINCTCOUNT(UKTakeawayOrders[order_number])` | `#,0` |
| `UK Total Line Items` | `COUNTROWS(UKTakeawayOrders)` | `#,0` |
| `UK Units Sold` | `SUM(UKTakeawayOrders[quantity])` | `#,0` |
| `UK Average Order Value (GBP)` | `DIVIDE([UK Total Revenue (GBP)], [UK Total Orders], 0)` | `£#,0.00` |
| `UK Biryani Revenue (GBP)` | `CALCULATE([UK Total Revenue (GBP)], UKTakeawayOrders[is_biryani_item] = TRUE())` | `£#,0.00` |
| `UK Biryani Revenue Share %` | `DIVIDE([UK Biryani Revenue (GBP)], [UK Total Revenue (GBP)], 0)` | `0.00%` |
| `UK Biryani Orders` | `CALCULATE(DISTINCTCOUNT(UKTakeawayOrders[order_number]), UKTakeawayOrders[is_biryani_item] = TRUE())` | `#,0` |
| `UK Biryani Units Sold` | `CALCULATE([UK Units Sold], UKTakeawayOrders[is_biryani_item] = TRUE())` | `#,0` |
| `UK Biryani Avg Unit Price (GBP)` | `CALCULATE(AVERAGE(UKTakeawayOrders[unit_price_gbp]), UKTakeawayOrders[is_biryani_item] = TRUE())` | `£#,0.00` |
| `UK Active Days` | `DISTINCTCOUNT(UKTakeawayOrders[order_date])` | `#,0` |
| `UK Daily Revenue (GBP)` | `DIVIDE([UK Total Revenue (GBP)], [UK Active Days], 0)` | `£#,0.00` |
| `UK Weekend Revenue (GBP)` | `CALCULATE([UK Total Revenue (GBP)], UKTakeawayOrders[is_weekend] = TRUE())` | `£#,0.00` |
| `UK Weekday Revenue (GBP)` | `CALCULATE([UK Total Revenue (GBP)], UKTakeawayOrders[is_weekend] = FALSE())` | `£#,0.00` |
| `UK Weekend Avg Daily Revenue (GBP)` | `CALCULATE([UK Daily Revenue (GBP)], UKTakeawayOrders[is_weekend] = TRUE())` | `£#,0.00` |
| `UK Weekday Avg Daily Revenue (GBP)` | `CALCULATE([UK Daily Revenue (GBP)], UKTakeawayOrders[is_weekend] = FALSE())` | `£#,0.00` |
| `UK Weekend Lift %` | `DIVIDE([UK Weekend Avg Daily Revenue (GBP)] - [UK Weekday Avg Daily Revenue (GBP)], [UK Weekday Avg Daily Revenue (GBP)], 0)` | `+0.0%;-0.0%;0.0%` |
| `UK Peak Ordering Hour` | `VAR HourTbl = SUMMARIZE(UKTakeawayOrders, UKTakeawayOrders[order_hour], "@Orders", [UK Total Orders]) RETURN FORMAT(MAXX(TopHour, UKTakeawayOrders[order_hour]), "00") & ":00"` | Text (`18:00`) |
| `UK Revenue MoM Growth %` | `VAR PrevRev = CALCULATE([UK Total Revenue (GBP)], DATEADD(DimDate_UK[Date], -1, MONTH)) RETURN DIVIDE([UK Total Revenue (GBP)] - PrevRev, PrevRev, BLANK())` | `+0.0%;-0.0%;0.0%` |
