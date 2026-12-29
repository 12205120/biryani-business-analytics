"""
build_notebook.py
-----------------
Generates a clean, validated Jupyter Notebook (`notebooks/biryani_business_eda.ipynb`)
for Phase 5 that imports and reuses `src/eda_pipeline.py` functions — keeping code
DRY, reproducible, and ready for any recruiter or learner to open in Jupyter/VS Code.
"""

from __future__ import annotations

import pathlib

import nbformat as nbf

ROOT = pathlib.Path(__file__).resolve().parent.parent
NB_DIR = ROOT / "notebooks"
NB_DIR.mkdir(parents=True, exist_ok=True)
NB_PATH = NB_DIR / "biryani_business_eda.ipynb"


def main() -> None:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# Biryani Business Analytics Platform — Phase 5: Exploratory Data Analysis\n\n"
            "This notebook analyzes **4 genuine, independent public datasets** (291,492 total cleaned rows). "
            "**Zero synthetic data** is used.\n\n"
            "- **India (INR ₹ — Listing & Menu Snapshots, NOT sales):** Swiggy India Restaurants (`160,621`), "
            "Swiggy India Menus (`48,948`), Zomato Bengaluru (`7,105`).\n"
            "- **London, UK (GBP £ — Real POS Transactions):** `uk_indian_takeaway_orders_clean.csv` (`74,818` rows, Sep 2015 – Aug 2019).\n"
            "- Currency, geography, and source boundaries are preserved strictly throughout."
        ),
        nbf.v4.new_code_cell(
            "import sys\n"
            "from pathlib import Path\n"
            "import pandas as pd\n"
            "from IPython.display import display, Image\n\n"
            "PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
            "sys.path.insert(0, str(PROJECT_ROOT / 'src'))\n\n"
            "import eda_pipeline as eda\n"
            "eda.configure_style()\n"
            "data = eda.load_cleaned_datasets()\n"
            "for name, df in data.items():\n"
            "    print(f'{name:22s}: {len(df):>7,} rows x {df.shape[1]:>2} cols')"
        ),
        nbf.v4.new_markdown_cell("## 1. Data Profiling & Missing Value Audit"),
        nbf.v4.new_code_cell(
            "profiles = {\n"
            "    'swiggy_restaurants': eda.profile_dataset('Swiggy India Restaurants (INR)', data['swiggy_restaurants'], 'swiggy_restaurant_id', ['rating', 'cost_for_two_inr'], ['city', 'cuisines']),\n"
            "    'swiggy_menus': eda.profile_dataset('Swiggy India Menus (INR)', data['swiggy_menus'], 'menu_line_id', ['rating', 'cost_per_person_inr', 'price_inr'], ['city', 'veg_or_non_veg']),\n"
            "    'zomato_blr': eda.profile_dataset('Zomato Bengaluru (INR)', data['zomato_blr'], 'zomato_id', ['rating', 'num_ratings', 'avg_cost_for_two_inr'], ['area', 'online_order', 'table_booking']),\n"
            "    'uk_orders': eda.profile_dataset('UK POS Orders (GBP)', data['uk_orders'], 'order_line_id', ['quantity', 'unit_price_gbp', 'line_revenue_gbp'], ['item_name', 'day_of_week']),\n"
            "}\n"
            "pd.DataFrame([\n"
            "    {'dataset': p['name'], 'rows': p['rows'], 'cols': p['cols'], 'exact_dups': p['exact_duplicates'], 'unique_pk': p['pk_unique'], 'missing_cols': len(p['missing_columns'])}\n"
            "    for p in profiles.values()\n"
            "])"
        ),
        nbf.v4.new_markdown_cell("## 2. Swiggy India Nationwide Market (INR ₹)"),
        nbf.v4.new_code_cell(
            "sw = eda.analyze_swiggy_india(data['swiggy_restaurants'])\n"
            "print(f\"Biryani share: {sw['biryani_share_pct']}% | Rating (Biryani vs Other): {sw['biryani_avg_rating']} vs {sw['other_avg_rating']} (p={sw['rating_p_value']})\")\n"
            "display(pd.DataFrame(sw['top12_cities']))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '01_swiggy_top_cities_market_share_inr.png')))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '02_swiggy_rating_distribution_inr.png')))"
        ),
        nbf.v4.new_markdown_cell("## 3. Swiggy India Menu Pricing — Bangalore & Ahmedabad (INR ₹)"),
        nbf.v4.new_code_cell(
            "sm = eda.analyze_swiggy_menus(data['swiggy_menus'])\n"
            "display(pd.DataFrame(sm['city_diet_summary']))\n"
            "display(pd.DataFrame(sm['price_bands']))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '04_swiggy_menu_biryani_pricing_inr.png')))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '05_swiggy_menu_price_bands_inr.png')))"
        ),
        nbf.v4.new_markdown_cell("## 4. Zomato Bengaluru Positioning (INR ₹)"),
        nbf.v4.new_code_cell(
            "zo = eda.analyze_zomato_blr(data['zomato_blr'])\n"
            "display(pd.DataFrame(zo['service_quadrants']))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '06_zomato_blr_positioning_inr.png')))"
        ),
        nbf.v4.new_markdown_cell("## 5. Independent UK Indian Takeaway POS Analysis (London, UK — GBP £)"),
        nbf.v4.new_code_cell(
            "uk = eda.analyze_uk_pos(data['uk_orders'])\n"
            "print(f\"Orders: {uk['total_orders']:,} | Revenue: £{uk['total_revenue_gbp']:,.2f} | AOV: £{uk['avg_order_value_gbp']:.2f} | Weekend lift: +{uk['weekend_lift_pct']}%\")\n"
            "display(pd.DataFrame(uk['top_biryani_dishes']))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '07_uk_pos_monthly_revenue_trend_gbp.png')))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '08_uk_pos_top_products_gbp.png')))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '09_uk_pos_hourly_sales_gbp.png')))\n"
            "display(Image(filename=str(eda.VIZ_DIR / '10_uk_pos_weekday_weekend_gbp.png')))"
        ),
        nbf.v4.new_markdown_cell("## 6. Reconciliation Against SQL Database"),
        nbf.v4.new_code_cell(
            "recon = eda.reconcile_against_sql(sw, sm, zo, uk)\n"
            "pd.DataFrame(recon)"
        ),
    ]
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.14"},
    }
    nbf.validate(nb)
    nbf.write(nb, str(NB_PATH))
    print(f"Validated Jupyter notebook saved to: {NB_PATH} ({NB_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
