# Key Business Insights — Verified Evidence Only

Every figure below is reconciled verbatim across **Python Pandas**, **SQLite**, **MySQL 8.0**, and **live Power BI DAX**. Each insight separates **Measured Fact**, **Interpretation / Hypothesis**, and **Recommended Next Step**.

---

## Insight 1 — Large Indian Metros Show Stark Biryani Saturation Gaps *(Swiggy India, INR ₹ · Listings)*
- **Measured Fact:** Across `554` Indian cities (`160,621` unique listings), Biryani-tagged restaurants represent **15.46%** (`24,830`). Among top-12 metros, **Hyderabad (22.3%)**, **Bangalore (21.9%)**, and **Chennai (20.1%)** lead concentration, while **Ahmedabad (6.9%)**, **Jaipur (7.2%)**, and **Delhi (10.6%)** sit well below the national share.
- **Interpretation:** Low listing density in major metros could reflect either untapped consumer demand *or* regional preference for other cuisines (e.g., vegetarian/North Indian formats). Listings measure *supply*, not unmet *demand*.
- **Recommended Next Step:** Prioritize primary demand surveys, competitor order-review velocity, and local food-delivery search trends in **Ahmedabad, Jaipur, Delhi, and Mumbai (12.9%)** before committing expansion capital.

---

## Insight 2 — Biryani Listings Charge More Yet Score Lower & Lack Ratings *(Swiggy India, INR ₹ · Listings)*
- **Measured Fact:** Among rated listings, Biryani-tagged restaurants average **3.77★** vs **3.93★** for non-Biryani restaurants (Welch `t = -33.39`, `p = 3.47e-237`), while listing a higher mean cost for two (**₹309** vs **₹281**, Welch `t = 26.25`, `p = 1.81e-150`; median **₹300** vs **₹250**). Furthermore, **52.0%** (`12,913` of `24,830`) of Biryani listings are **unrated**, and only **1.2%** (`297`) reach **4.5–5.0★**.
- **Interpretation:** Plausible drivers include delivery heat loss, rice-texture inconsistency, unmet portion-to-price expectations, or a large tail of small unestablished cloud kitchens. *Cannot be confirmed without item-level review text and delivery-time logs.*
- **Recommended Next Step:** Differentiate on **packaging heat retention, consistent portioning, and proactive review prompts** — tracking rating lift directly after rollout.

---

## Insight 3 — Family Packs Heavily Skew Average Biryani Menu Prices *(Swiggy Menus, INR ₹ · Listed Prices)*
- **Measured Fact:** Across `1,747` Biryani menu items (`350` restaurants in Bangalore & Ahmedabad), the **mean price (`₹476.48`)** is **42% higher** than the **median (`₹335.00`)**, driven by large family/handi packs up to `₹4,049`. Veg Biryani averages **₹380.36** vs Non-Veg **₹516.66**. Ahmedabad clusters in *Premium ₹350–599* (**39.4%**), while Bangalore clusters in *Mid-Range ₹200–349* (**34.1%**).
- **Interpretation:** Using the *mean* to benchmark a single-serve dish risks overpricing against typical competitors. City differences may reflect sample composition (more family/handi SKUs in the Ahmedabad sample).
- **Recommended Next Step:** Always anchor single-serve pricing to the **city median** and present clearly tiered **single / duo / family** pack sizes across both Veg and Non-Veg lines.

---

## Insight 4 — Online Ordering & Table Booking Strongly Track Higher Zomato Ratings *(Zomato Bengaluru, INR ₹ · Listings)*
- **Measured Fact:** Among `954` Biryani-tagged Bengaluru listings (`13.43%` of `7,105`), venues offering **both** online ordering and table booking average **3.91★** across **545** ratings (`₹828` for two), vs **3.29★** across **65** ratings (`₹396`) offering neither. Across all `7,105` listings, **52.46%** offer online ordering and **10.47%** offer table booking.
- **Interpretation:** **Correlation ≠ causation.** Enabling table booking does not *cause* higher ratings; rather, mature full-service dine-in brands invest in both service capabilities and guest quality.
- **Recommended Next Step:** Benchmark competitor strategies by **venue tier** (delivery-only cloud kitchens vs dine-in brands) instead of comparing them in one undifferentiated bucket.

---

## Insight 5 — UK Takeaway Demand Surges on Weekends & Dinner Hours *(London, UK POS, GBP £ · Real Sales)*
- **Measured Fact:** Across `1,207` active trading days (`2015-09-01` – `2019-08-03`), the independent UK Indian takeaway generated **£446,517.45** over **13,397** orders (`£33.33` AOV). Biryani accounted for **£28,463.10 (6.37%, `2,146` orders, `2,738` units, `£10.42` avg unit price)** — led by **Chicken (`£7,671.45`)**, **Lamb (`£5,989.90`)**, and **Chicken Tikka (`£5,475.00`)**. Weekends average **£521.25/day** vs weekdays **£309.38/day** (**+68.5%**, Welch `t = 12.90`, `p = 2.3e-33`). Peak hour is **18:00** (**3,800** orders, **£132,945.50**).
- **Interpretation:** In this UK takeaway, classic curries (`Chicken Tikka Masala`: `£22,133.35`) and sides (`Pilau Rice`: `£18,782.65`) anchor volume, while Biryani serves as a premium main dish (`£9.95–£12.95`). Demand is heavily compressed into **17:00–20:59** and weekends.
- **Recommended Next Step:** Concentrate kitchen prep, batch cooking, and delivery staffing across **Friday–Sunday** and the **17:00–20:59** dinner window — and collect **unit-cost/COGS** data before making margin claims.

---

## Explicitly Out-of-Scope Questions (Not Claimed)
- Gross profit, food cost %, or margin optimization *(no COGS data)*
- Kitchen stockouts, reorder points, or food wastage reduction *(no inventory/wastage ledger)*
- Customer churn, repeat rate, or LTV *(no customer IDs)*
- Indian restaurant revenue or sales volume *(Swiggy/Zomato datasets are public listings only)*
