# LinkedIn Launch Post — Biryani Intelligence Studio

> Copy & paste this post alongside **`Biryani_Intelligence_Studio_LinkedIn_Carousel.pdf`** (8-slide document carousel). Every metric below is 100% verified from real public datasets — zero fabricated results.

---

## Post Caption

Most restaurant analytics portfolio projects start with a synthetic CSV.  
I wanted mine to mirror **real-world analyst messiness** — so I rebuilt **Biryani Intelligence Studio** using **291,492 verified public records** and zero fake data.

Swipe through the carousel to explore 6 live Power BI dashboards built on **Python, MySQL 8.0, SQLite, and Power BI (PBIP / TMDL / DAX)** 👇

### What made this project genuinely challenging:
- **Prevented a silent false join:** Two Swiggy files both had URLs ending in numbers — forensic checking proved `Swiggy.csv`'s suffix collided with true Swiggy IDs (`#258` was *Pizza Hut, Ahmedabad* vs *Chinita Real Mexican Food, Bangalore*). I refused to join them.
- **Preserved valid POS duplicates:** Of 97 identical rows in the UK takeaway POS dataset, checking `Total products` proved **73 of 78 affected orders** matched the reported line count — genuine separate entries, not junk duplicates.
- **Kept currencies & scopes strictly honest:**  
  - **India (INR ₹):** Public restaurant *listings & menu prices* (NOT sales) — Swiggy nationwide (`160,621`), Swiggy menus (`48,948`), Zomato Bengaluru (`7,105`).  
  - **London, UK (GBP £):** Real takeaway POS *transactions* (`74,818` lines, `13,397` orders, Sep 2015 – Aug 2019).  
  - No COGS, profit, inventory, food wastage, or customer retention numbers were fabricated.

### Standout findings verified across Python → SQLite → MySQL 8.0 → Live Power BI DAX:
1. **City saturation gaps (India, INR):** Hyderabad (`22.3%`), Bangalore (`21.9%`), and Chennai (`20.1%`) lead Biryani density vs Ahmedabad (`6.9%`), Jaipur (`7.2%`), and Delhi (`10.6%`).
2. **Quality & rating gap (India, INR):** Biryani-tagged listings score lower (`3.77★` vs `3.93★`, Welch *p* < 0.0001) despite higher cost for two (`₹309` vs `₹281`), and `52.0%` are unrated.
3. **Price skew (India, INR):** Family packs push mean Biryani menu prices (`₹476.48`) **42% above** the median (`₹335.00`).
4. **Peak demand (London, UK POS, GBP):** `£446,517.45` total revenue with a **+68.5% weekend lift** (`£521.25` vs `£309.38`/day, Welch *p* < 0.0001), peaking at **18:00** (`3,800` orders).

🔗 **Full code, SQL, architecture diagram, interview notes & Power BI project on GitHub:**  
https://github.com/12205120/biryani-business-analytics

I’d genuinely appreciate feedback from hiring managers, BI developers, and fellow data analysts on the modeling choices, SQL design, and dashboard UX!

#DataAnalytics #PowerBI #SQL #MySQL #Python #Pandas #DAX #BusinessIntelligence #DataVisualization #PortfolioProject #DataAnalyst
