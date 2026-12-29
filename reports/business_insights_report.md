# Business Insights & Evidence-Based Recommendations Report

> **Data Integrity Statement:** Built strictly from the 4 genuine cleaned public datasets (291,492 total rows). All **14/14** headline metrics match our SQL database verbatim (14/14 `EXACT MATCH`). India listings/menus (**INR ₹**) and London, UK POS transactions (**GBP £**) are strictly separated.

---

## 1. Key Measured Observations (Verified Facts Only)

### A. Swiggy India Nationwide Market (INR ₹ | Listing Snapshot, NOT Sales)
- Across **554 Indian cities**, there are **160,621** unique Swiggy listings, of which **24,830 (15.46%)** are Biryani-tagged.
- Among rated listings, Biryani-tagged restaurants average **3.77** vs **3.93** for other restaurants (Welch `t = -33.39`, `p = 3.47e-237`), while charging a higher mean cost for two (**₹309** vs **₹281**, median **₹300** vs **₹250**).
- **52.0%** (12,913) of Biryani-tagged listings are **Unrated**; only **1.2%** score **4.5–5.0**.

| City | Total Listings | Biryani Listings | Biryani Share | Avg Rating | Avg Cost for Two (INR) |
|---|---:|---:|---:|---:|---:|
| Bangalore | 15,358 | 3,371 | 21.9% | 4.01 | ₹303 |
| Delhi | 14,150 | 1,498 | 10.6% | 3.95 | ₹317 |
| Pune | 12,475 | 2,008 | 16.1% | 3.98 | ₹301 |
| Hyderabad | 11,912 | 2,659 | 22.3% | 3.82 | ₹297 |
| Chennai | 10,089 | 2,030 | 20.1% | 4.03 | ₹292 |
| Kolkata | 8,419 | 1,356 | 16.1% | 4.07 | ₹311 |

Lower-saturation major cities (≥1,500 listings, <14% Biryani share, avg rating ≥3.85):
- **Surat**: 1,500 total listings, **6.7%** Biryani share (101 restaurants), avg rating **4.01**, avg cost for two **₹254**.
- **Ahmedabad**: 3,809 total listings, **6.9%** Biryani share (261 restaurants), avg rating **3.99**, avg cost for two **₹293**.
- **Jaipur**: 5,567 total listings, **7.2%** Biryani share (401 restaurants), avg rating **3.86**, avg cost for two **₹270**.
- **Delhi**: 14,150 total listings, **10.6%** Biryani share (1,498 restaurants), avg rating **3.95**, avg cost for two **₹317**.
- **Gurgaon**: 3,629 total listings, **11.0%** Biryani share (401 restaurants), avg rating **3.89**, avg cost for two **₹298**.
- **Mumbai**: 6,762 total listings, **12.9%** Biryani share (870 restaurants), avg rating **4.07**, avg cost for two **₹370**.

### B. Swiggy India Menu Pricing — Bangalore & Ahmedabad (INR ₹ | Listed Prices, NOT Sales)
- **1,747** Biryani menu items across **350** restaurants (overall median **₹335.00**, mean **₹476.48** — right-skewed by large family/handi packs).

| City | Diet | Items | Min | Median | Mean | Max |
|---|---|---:|---:|---:|---:|---:|
| Ahmedabad | Non-veg | 211 | ₹24 | ₹499 | ₹573.39 | ₹1999 |
| Ahmedabad | Veg | 157 | ₹21 | ₹285 | ₹375.64 | ₹1829 |
| Bangalore | Non-veg | 1,021 | ₹21 | ₹339 | ₹504.94 | ₹4049 |
| Bangalore | Veg | 358 | ₹21 | ₹249 | ₹382.42 | ₹1899 |

### C. Zomato Bengaluru Positioning (INR ₹ | Listing Snapshot, NOT Sales)
- **954** of **7,105** Bengaluru Zomato listings (**13.43%**) are Biryani-tagged.
- **63.0%** enable online ordering; **6.4%** enable table booking.
- Biryani listings offering **both** online ordering and table booking average **3.91★** across **545** ratings (avg ₹828 for two), vs **3.29★** across **65** ratings (avg ₹396 for two) offering neither.

### D. Independent UK Indian Takeaway POS (London, UK — GBP £ | REAL Sales)
- **2015-09-01 to 2019-08-03** (1,207 active days): **13,397 orders**, **93,041 units**, **£446,517.45 revenue**, **£33.33 AOV**.
- **Biryani revenue:** **£28,463.10** (**6.37%** of total revenue across **2,146** orders).
- **Weekend lift:** Weekends average **£521.25/day** (15.4 orders) vs Weekdays **£309.38/day** (9.4 orders) — a **+68.5%** lift (Welch `t = 12.9`, `p = 2.3e-33`).
- **Peak hour:** **18:00** (3,800 orders, **£132,945.50**).

| Top 5 Biryani Dishes (UK POS, GBP) | Orders | Units Sold | Revenue (GBP) |
|---|---:|---:|---:|
| Chicken Biryani | 651 | 771 | £7,671.45 |
| Lamb Biryani | 515 | 602 | £5,989.90 |
| Chicken Tikka Biryani | 464 | 500 | £5,475.00 |
| Vegetable Biryani | 320 | 365 | £3,631.75 |
| Lamb Tikka Biryani | 147 | 161 | £1,762.95 |

---

## 2. Interpretations & Working Hypotheses (Clearly Separated from Facts)
- **Rating gap on Swiggy Biryani listings (3.77 vs 3.93):** Plausible drivers include delivery-time heat loss, portion-vs-price expectations (given higher average cost for two), or higher volume of small cloud kitchens. *Cannot be confirmed without order-level reviews and delivery-time logs.*
- **Ahmedabad vs Bangalore menu mix:** Ahmedabad shows a higher share in the *Premium (₹350–599)* band (39.4%) and higher Non-Veg mean price (₹573.39 vs ₹504.94), which could reflect fewer low-priced single-serve Non-Veg options or a greater share of family packs in this 350-restaurant sample. *Verify with a larger multi-city sample before generalizing.*
- **Zomato service-model correlation:** Higher ratings among restaurants with both online ordering and table booking likely reflect **brand maturity and dine-in investment** rather than table booking alone *causing* higher ratings (correlation ≠ causation).
- **UK takeaway Biryani share (6.37%):** In this London takeaway menu, curries (e.g., Chicken Tikka Masala) and sides (Pilau Rice, Naan) dominate revenue, while Biryani acts as a strong premium-priced main option (£9.95–£12.95).

---

## 3. Evidence-Based Recommendations
1. **Focus new Biryani market-entry research on lower-saturation metros (India, INR):** Prioritize field validation in large cities showing lower Biryani listing density (<14%) and strong city ratings — such as **Delhi (10.6%)**, **Mumbai (12.9%)**, **Ahmedabad (6.9%)**, and **Jaipur (7.2%)** — to check whether low supply reflects untapped demand or lower local preference.
2. **Benchmark pricing against city-specific medians, not means (India, INR):** Because family/handi packs skew average Biryani prices sharply upward, use the **median** (`₹335` overall in Swiggy Menus) when positioning single-serve dishes.
3. **Invest in rating-trust & review generation (India, INR):** With **52.0%** of Swiggy Biryani listings unrated and rated Biryani restaurants averaging **3.77★** vs **3.93★**, quality consistency (packaging, temperature, portion accuracy) and active rating collection are high-leverage differentiators. *(Monitor via real review data before measuring impact.)*
4. **Offer both Veg & Non-Veg tiered packs:** The wide price spread across both diets (Budget <₹200 to Family ₹600+) supports offering clearly separated single-serve and group-pack SKUs.
5. **Align staffing & kitchen prep to dinner peak and weekend surges (UK POS takeaway pattern, GBP):** At the analyzed UK takeaway, evening hours (**17:00–20:59**) and weekends (**+68.5%** higher daily revenue) concentrate demand — schedule prep and delivery capacity accordingly.

---

## 4. Claims Explicitly NOT Supported by Available Data
Do **not** claim or infer any of the following from these public datasets:
- **Profitability, COGS, food cost %, or gross margin** (no ingredient or supplier cost data exists).
- **Kitchen inventory turnover, stockouts, or food wastage rates** (no inventory/wastage ledger exists).
- **Customer retention, churn, repeat-purchase rate, or Lifetime Value (LTV)** (no customer IDs exist).
- **Actual sales volume or revenue for Indian Swiggy/Zomato restaurants** (listings & menu prices are NOT sales).
- **Cross-market comparisons combining INR and GBP** (completely separate countries, currencies, and businesses).
