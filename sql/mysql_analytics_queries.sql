-- ============================================================================
-- mysql_analytics_queries.sql
-- Biryani Business Analytics Platform — Phase 4 (MySQL 8.0+)
--
-- Professional analytical SQL suite using CTEs, Window Functions, and
-- readable aliases. Every query operates strictly on ONE verified source table
-- with its native country & currency preserved (INR vs GBP).
-- ============================================================================

USE biryani_business_analytics;

-- ============================================================================
-- PART A: SWIGGY INDIA NATIONWIDE RESTAURANTS (India — INR | Listings Snapshot)
-- ============================================================================

-- Q1: Top 12 Indian cities by Swiggy restaurant count & Biryani market share
WITH city_stats AS (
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
)
SELECT
    city,
    total_restaurants,
    biryani_restaurants,
    biryani_share_pct,
    avg_rating_rated_only,
    avg_cost_for_two_inr
FROM city_stats
ORDER BY total_restaurants DESC
LIMIT 12;

-- Q2: Swiggy India — Biryani-tagged vs Other restaurants benchmark
SELECT
    CASE
        WHEN is_biryani_tagged = 1 THEN 'Biryani-Tagged'
        ELSE 'Other Restaurants'
    END AS segment,
    COUNT(*) AS restaurants,
    COUNT(rating) AS rated_count,
    ROUND(100.0 * COUNT(rating) / COUNT(*), 1) AS rated_coverage_pct,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(cost_for_two_inr), 0) AS avg_cost_for_two_inr
FROM swiggy_india_restaurants
GROUP BY is_biryani_tagged
ORDER BY is_biryani_tagged ASC;

-- Q3: Swiggy India — Rating tier distribution for Biryani-tagged restaurants
WITH rating_bands AS (
    SELECT
        CASE
            WHEN rating IS NULL THEN 'Unrated'
            WHEN rating >= 4.5 THEN '4.5 - 5.0 (Top)'
            WHEN rating >= 4.0 THEN '4.0 - 4.4 (Strong)'
            WHEN rating >= 3.5 THEN '3.5 - 3.9 (Average)'
            ELSE 'Below 3.5 (Needs Work)'
        END AS rating_band,
        CASE
            WHEN rating IS NULL THEN 5
            WHEN rating >= 4.5 THEN 1
            WHEN rating >= 4.0 THEN 2
            WHEN rating >= 3.5 THEN 3
            ELSE 4
        END AS sort_order,
        cost_for_two_inr
    FROM swiggy_india_restaurants
    WHERE is_biryani_tagged = 1
)
SELECT
    rating_band,
    COUNT(*) AS biryani_restaurants,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
    ROUND(AVG(cost_for_two_inr), 0) AS avg_cost_for_two_inr
FROM rating_bands
GROUP BY rating_band, sort_order
ORDER BY sort_order;

-- ============================================================================
-- PART B: SWIGGY INDIA MENUS (Bangalore & Ahmedabad — INR | Menu Snapshot)
-- ============================================================================

-- Q4: Biryani menu pricing & Veg vs Non-Veg comparison by city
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

-- Q5: Biryani menu price band distribution across Bangalore & Ahmedabad (INR)
WITH price_bands AS (
    SELECT
        city,
        CASE
            WHEN price_inr < 200 THEN 'Budget (< INR 200)'
            WHEN price_inr < 350 THEN 'Mid-Range (INR 200-349)'
            WHEN price_inr < 600 THEN 'Premium (INR 350-599)'
            ELSE 'Family / Luxury (INR 600+)'
        END AS price_band,
        CASE
            WHEN price_inr < 200 THEN 1
            WHEN price_inr < 350 THEN 2
            WHEN price_inr < 600 THEN 3
            ELSE 4
        END AS sort_order,
        price_inr
    FROM swiggy_india_menus
    WHERE is_biryani_item = 1
)
SELECT
    city,
    price_band,
    COUNT(*) AS item_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY city), 1) AS city_share_pct,
    ROUND(AVG(price_inr), 2) AS avg_price_inr
FROM price_bands
GROUP BY city, price_band, sort_order
ORDER BY city, sort_order;

-- ============================================================================
-- PART C: ZOMATO BENGALURU (India — INR | Listings Snapshot)
-- ============================================================================

-- Q6: Zomato Bengaluru — Biryani restaurants: Online Ordering vs Table Booking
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

-- Q7: Zomato Bengaluru — Top 10 Areas by Biryani Restaurant Concentration
SELECT
    area,
    COUNT(*) AS total_restaurants,
    SUM(is_biryani_tagged) AS biryani_restaurants,
    ROUND(100.0 * SUM(is_biryani_tagged) / COUNT(*), 1) AS biryani_share_pct,
    ROUND(AVG(CASE WHEN is_biryani_tagged = 1 THEN rating END), 2) AS avg_biryani_rating,
    ROUND(AVG(CASE WHEN is_biryani_tagged = 1 THEN avg_cost_for_two_inr END), 0) AS avg_biryani_cost_for_two_inr
FROM zomato_bengaluru
GROUP BY area
HAVING SUM(is_biryani_tagged) >= 20
ORDER BY biryani_restaurants DESC
LIMIT 10;

-- ============================================================================
-- PART D: UK INDIAN TAKEAWAY POS ORDERS (London, UK — GBP | REAL SALES)
-- SEPARATE SOURCE: NEVER MIX GBP WITH INR!
-- ============================================================================

-- Q8: UK POS — Overall Headline KPIs (GBP)
SELECT
    MIN(order_date) AS first_order_date,
    MAX(order_date) AS last_order_date,
    COUNT(DISTINCT order_date) AS active_days,
    COUNT(DISTINCT order_number) AS total_orders,
    COUNT(*) AS total_line_items,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(line_revenue_gbp), 2) AS total_revenue_gbp,
    ROUND(SUM(line_revenue_gbp) / COUNT(DISTINCT order_number), 2) AS avg_order_value_gbp,
    ROUND(SUM(CASE WHEN is_biryani_item = 1 THEN line_revenue_gbp ELSE 0 END), 2) AS biryani_revenue_gbp,
    ROUND(
        100.0 * SUM(CASE WHEN is_biryani_item = 1 THEN line_revenue_gbp ELSE 0 END)
        / SUM(line_revenue_gbp),
        2
    ) AS biryani_revenue_share_pct
FROM uk_indian_takeaway_orders;

-- Q9: UK POS — Top 10 Biryani Dishes by Real Revenue (GBP)
SELECT
    item_name,
    COUNT(DISTINCT order_number) AS orders_with_dish,
    SUM(quantity) AS total_units_sold,
    ROUND(AVG(unit_price_gbp), 2) AS avg_unit_price_gbp,
    ROUND(SUM(line_revenue_gbp), 2) AS total_revenue_gbp,
    ROUND(
        100.0 * SUM(line_revenue_gbp) / SUM(SUM(line_revenue_gbp)) OVER (),
        1
    ) AS share_of_biryani_rev_pct
FROM uk_indian_takeaway_orders
WHERE is_biryani_item = 1
GROUP BY item_name
ORDER BY total_revenue_gbp DESC
LIMIT 10;

-- Q10: UK POS — Top 10 Overall Dishes by Real Revenue (GBP)
SELECT
    item_name,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(line_revenue_gbp), 2) AS total_revenue_gbp,
    DENSE_RANK() OVER (ORDER BY SUM(line_revenue_gbp) DESC) AS revenue_rank
FROM uk_indian_takeaway_orders
GROUP BY item_name
ORDER BY total_revenue_gbp DESC
LIMIT 10;

-- Q11: UK POS — Weekend vs Weekday Average Daily Revenue (GBP)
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
    CASE
        WHEN is_weekend = 1 THEN 'Weekend (Sat-Sun)'
        ELSE 'Weekday (Mon-Fri)'
    END AS day_type,
    COUNT(*) AS active_days,
    ROUND(AVG(daily_orders), 1) AS avg_orders_per_day,
    ROUND(AVG(daily_revenue_gbp), 2) AS avg_revenue_per_day_gbp
FROM daily_sales
GROUP BY is_weekend
ORDER BY is_weekend ASC;

-- Q12: UK POS — Monthly Revenue & MoM Growth % using LAG() (Jul 2018 – Jul 2019, GBP)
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

-- Q13: UK POS — Peak Ordering Hours (Top 8 hours by order count, GBP)
SELECT
    order_hour,
    COUNT(DISTINCT order_number) AS total_orders,
    ROUND(SUM(line_revenue_gbp), 2) AS total_revenue_gbp
FROM uk_indian_takeaway_orders
GROUP BY order_hour
ORDER BY total_orders DESC
LIMIT 8;

-- Q14: UK POS — Day-of-Week Sales Pattern & 7-Day Rolling Trend Sample (GBP)
WITH daily_series AS (
    SELECT
        order_date,
        day_of_week,
        COUNT(DISTINCT order_number) AS orders,
        ROUND(SUM(line_revenue_gbp), 2) AS revenue_gbp
    FROM uk_indian_takeaway_orders
    WHERE order_date BETWEEN '2019-07-01' AND '2019-07-31'
    GROUP BY order_date, day_of_week
)
SELECT
    order_date,
    day_of_week,
    orders,
    revenue_gbp,
    ROUND(
        AVG(revenue_gbp) OVER (
            ORDER BY order_date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS rolling_7d_avg_revenue_gbp
FROM daily_series
ORDER BY order_date;
