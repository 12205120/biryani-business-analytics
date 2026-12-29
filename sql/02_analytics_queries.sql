-- ============================================================================
-- 02_analytics_queries.sql
-- Biryani Business Analytics Platform — REAL-DATA SQL ANALYSIS QUERIES
-- Every query runs directly against ONE verified source table at a time
-- (no fake cross-source joins, no fabricated cost/profit/inventory metrics).
-- ============================================================================

-- Q1: Top 12 Indian cities by Swiggy restaurant count & Biryani market share (India, INR)
SELECT
    city,
    COUNT(*) AS total_restaurants,
    SUM(is_biryani_tagged) AS biryani_restaurants,
    ROUND(100.0 * SUM(is_biryani_tagged) / COUNT(*), 1) AS biryani_share_pct,
    ROUND(AVG(rating), 2) AS avg_rating_rated_only,
    ROUND(AVG(cost_for_two_inr), 0) AS avg_cost_for_two_inr
FROM swiggy_india_restaurants
GROUP BY city
HAVING COUNT(*) >= 1000
ORDER BY total_restaurants DESC
LIMIT 12;

-- Q2: Swiggy India — Biryani-tagged vs Non-Biryani restaurants benchmark (India, INR)
SELECT
    CASE WHEN is_biryani_tagged = 1 THEN 'Biryani-Tagged' ELSE 'Other Restaurants' END AS segment,
    COUNT(*) AS restaurants,
    COUNT(rating) AS rated_count,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(cost_for_two_inr), 0) AS avg_cost_for_two_inr
FROM swiggy_india_restaurants
GROUP BY is_biryani_tagged;

-- Q3: Swiggy India Menus — Biryani dish pricing & Veg/Non-Veg split by city (Bangalore vs Ahmedabad, INR)
SELECT
    city,
    veg_or_non_veg,
    COUNT(*) AS biryani_menu_items,
    ROUND(MIN(price_inr), 2) AS min_price_inr,
    ROUND(AVG(price_inr), 2) AS avg_price_inr,
    ROUND(MAX(price_inr), 2) AS max_price_inr
FROM swiggy_india_menus
WHERE is_biryani_item = 1
GROUP BY city, veg_or_non_veg
ORDER BY city, veg_or_non_veg;

-- Q4: Zomato Bengaluru — Biryani restaurants: Online Ordering vs Ratings & Cost (India, INR)
SELECT
    online_order,
    table_booking,
    COUNT(*) AS biryani_restaurants,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(num_ratings), 0) AS avg_num_ratings,
    ROUND(AVG(avg_cost_for_two_inr), 0) AS avg_cost_for_two_inr
FROM zomato_bengaluru
WHERE is_biryani_tagged = 1
GROUP BY online_order, table_booking
ORDER BY biryani_restaurants DESC;

-- Q5: UK Indian Takeaway POS — Top 10 Biryani Dishes by Real Revenue (London, UK — GBP £)
SELECT
    item_name,
    COUNT(DISTINCT order_number) AS orders_with_dish,
    SUM(quantity) AS total_units_sold,
    ROUND(AVG(unit_price_gbp), 2) AS avg_unit_price_gbp,
    ROUND(SUM(line_revenue_gbp), 2) AS total_revenue_gbp
FROM uk_indian_takeaway_orders
WHERE is_biryani_item = 1
GROUP BY item_name
ORDER BY total_revenue_gbp DESC
LIMIT 10;

-- Q6: UK Indian Takeaway POS — Top 10 Overall Dishes by Real Revenue (London, UK — GBP £)
SELECT
    item_name,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(line_revenue_gbp), 2) AS total_revenue_gbp
FROM uk_indian_takeaway_orders
GROUP BY item_name
ORDER BY total_revenue_gbp DESC
LIMIT 10;

-- Q7: UK Indian Takeaway POS — Weekend vs Weekday Average Daily Revenue (GBP £)
WITH daily_sales AS (
    SELECT
        order_date,
        is_weekend,
        COUNT(DISTINCT order_number) AS daily_orders,
        SUM(line_revenue_gbp) AS daily_revenue_gbp
    FROM uk_indian_takeaway_orders
    GROUP BY order_date, is_weekend
)
SELECT
    CASE WHEN is_weekend = 1 THEN 'Weekend (Sat-Sun)' ELSE 'Weekday (Mon-Fri)' END AS day_type,
    COUNT(*) AS active_days,
    ROUND(AVG(daily_orders), 1) AS avg_orders_per_day,
    ROUND(AVG(daily_revenue_gbp), 2) AS avg_revenue_per_day_gbp
FROM daily_sales
GROUP BY is_weekend;

-- Q8: UK Indian Takeaway POS — Monthly Revenue & MoM Growth % using LAG() (Last 13 complete months: Jul 2018 – Jul 2019, GBP £)
WITH monthly_rev AS (
    SELECT
        order_year_month,
        COUNT(DISTINCT order_number) AS orders,
        SUM(quantity) AS units_sold,
        ROUND(SUM(line_revenue_gbp), 2) AS revenue_gbp
    FROM uk_indian_takeaway_orders
    WHERE order_year_month BETWEEN '2018-07' AND '2019-07'
    GROUP BY order_year_month
)
SELECT
    order_year_month,
    orders,
    units_sold,
    revenue_gbp,
    ROUND(
        100.0 * (revenue_gbp - LAG(revenue_gbp) OVER (ORDER BY order_year_month))
        / NULLIF(LAG(revenue_gbp) OVER (ORDER BY order_year_month), 0),
        1
    ) AS mom_growth_pct
FROM monthly_rev
ORDER BY order_year_month;

-- Q9: UK Indian Takeaway POS — Peak Ordering Hours (Top 8 hours by order count)
SELECT
    order_hour,
    COUNT(DISTINCT order_number) AS total_orders,
    ROUND(SUM(line_revenue_gbp), 2) AS total_revenue_gbp
FROM uk_indian_takeaway_orders
GROUP BY order_hour
ORDER BY total_orders DESC
LIMIT 8;
