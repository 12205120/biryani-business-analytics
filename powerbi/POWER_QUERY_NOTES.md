# Power Query (M) Transformation Notes

All 4 imported tables in `BiryaniBusinessAnalytics.pbip` connect directly to the local **MySQL 8.0** database:

```powerquery
Source = MySQL.Database("localhost:3306", "biryani_business_analytics", [ReturnSingleDatabase=true])
```

## Transformations Applied Per Table
1. **Navigation:** Selects each exact source table (`swiggy_india_restaurants`, `swiggy_india_menus`, `zomato_bengaluru`, `uk_indian_takeaway_orders`).
2. **Explicit Type Enforcement (`Table.TransformColumnTypes`):**
   - Primary keys & IDs → `Int64.Type`
   - Boolean flags (`is_biryani_tagged`, `is_biryani_restaurant`, `is_biryani_item`, `is_weekend`) → `type logical`
   - Currency (`cost_for_two_inr`, `cost_per_person_inr`, `price_inr`, `avg_cost_for_two_inr`, `unit_price_gbp`, `line_revenue_gbp`) & ratings → `type number`
   - Dates (`order_date` → `type date`, `order_datetime` → `type datetime`)
   - All text fields preserved as UTF-8 (`utf8mb4` from MySQL).
3. **Zero Fabricated Columns / Zero Synthetic Rows:** All prior forensic cleaning (duplicate ID removal, malformed Swiggy summary-row exclusion, invalid cost/rating → `NULL`, POS duplicate preservation) was already performed deterministically in `src/clean_real_data.py` and loaded into MySQL.

## Credentials & First Refresh
- **Power BI Desktop does NOT store passwords inside `.pbip`/`.tmdl` files.**
- On first open in Power BI Desktop, click **Refresh** → choose **Database** authentication → enter your local MySQL username (`root`) and password → click **Connect**.
- Power BI stores the credential securely inside Windows' encrypted credential cache.

## Fallback Note (If Power BI Desktop Reports a Connector/NET Version Mismatch)
If a specific MySQL Connector/NET version (e.g., `26.10.0`) is not recognized by Power BI Desktop's legacy MySQL connector loader:
1. Either install **MySQL Connector/NET 8.0.x** (x64) and restart Power BI Desktop, **or**
2. Switch each table's `Source` step in Power Query to `Csv.Document(File.Contents("C:\Dell\Biryani_Business_Analytics\data\cleaned\<file>.csv"), [Delimiter=",", Encoding=65001])` (identical verified rows).
