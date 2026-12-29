"""
clean_real_data.py
------------------
Phase 2: Python/Pandas Data Cleaning & Quality Audit on GENUINE public datasets.

Rules enforced:
- NEVER modifies files inside `data/raw_sources/` (original source files preserved intact).
- NEVER invents missing rows, prices, costs, customers, branches, or inventory.
- NEVER forces fake joins across unrelated sources.
- Documents EVERY missing value, duplicate, invalid row, and transformation honestly.
"""

from __future__ import annotations

import json
import pathlib
import re
import zipfile

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "data" / "raw_sources"
CLEAN_DIR = ROOT / "data" / "cleaned"
REPORTS_DIR = ROOT / "reports"

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def parse_inr_price(val: object) -> float:
    """Extract numeric INR value from strings like '₹200 FOR TWO' or '199'."""
    if pd.isna(val):
        return np.nan
    s = str(val).replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    return float(m.group(1)) if m else np.nan


def parse_rating(val: object) -> float:
    """Parse numeric Swiggy rating; map '--', 'NEW', or non-numeric to NaN."""
    if pd.isna(val):
        return np.nan
    s = str(val).strip()
    if s in ("", "--", "NEW", "Too Few Ratings"):
        return np.nan
    try:
        r = float(s)
        return r if 0.0 < r <= 5.0 else np.nan
    except ValueError:
        return np.nan


def clean_swiggy_india_restaurants(audit: list[str]) -> pd.DataFrame:
    """
    Source 1: AshishJangra27/datasets (Swiggy Restaurants/rest.json.zip, CC0-1.0)
    Public listing snapshot across India (INR) — NOT sales transactions.
    """
    audit.append("\n" + "=" * 76)
    audit.append("1. SWIGGY INDIA NATIONWIDE RESTAURANTS (rest.json.zip | CC0-1.0)")
    audit.append("=" * 76)

    zpath = SRC_DIR / "ashishjangra_swiggy_india" / "rest.json.zip"
    with zipfile.ZipFile(zpath, "r") as zf:
        raw_data = json.loads(zf.read("rest.json").decode("utf-8"))

    rows = []
    skipped_meta_keys = 0
    for city, val in raw_data.items():
        if not isinstance(val, dict):
            skipped_meta_keys += 1
            continue
        if "restaurants" in val and isinstance(val["restaurants"], dict):
            for rid, rinfo in val["restaurants"].items():
                if not isinstance(rinfo, dict):
                    continue
                rows.append(
                    {
                        "swiggy_restaurant_id": str(rid).strip(),
                        "restaurant_name": str(rinfo.get("name", "")).strip() or np.nan,
                        "city": str(city).strip(),
                        "sub_area": "City-Wide",
                        "cuisines": str(rinfo.get("type", "")).strip() or np.nan,
                        "rating_raw": rinfo.get("rating"),
                        "price_raw": rinfo.get("price"),
                        "swiggy_slug": str(rinfo.get("link", "")).strip() or np.nan,
                    }
                )
        else:
            for sub_area, sval in val.items():
                # Skip non-neighborhood metadata keys like 'link'
                if not isinstance(sval, dict) or not isinstance(sval.get("restaurants"), dict):
                    skipped_meta_keys += 1
                    continue
                clean_sub = str(sub_area).strip()
                if clean_sub.lower() == "link":
                    # Notice earlier forensic audit found literal 'link' sub-key with restaurants!
                    clean_sub = "Unspecified Sub-Area"
                for rid, rinfo in sval["restaurants"].items():
                    if not isinstance(rinfo, dict):
                        continue
                    rows.append(
                        {
                            "swiggy_restaurant_id": str(rid).strip(),
                            "restaurant_name": str(rinfo.get("name", "")).strip() or np.nan,
                            "city": str(city).strip(),
                            "sub_area": clean_sub,
                            "cuisines": str(rinfo.get("type", "")).strip() or np.nan,
                            "rating_raw": rinfo.get("rating"),
                            "price_raw": rinfo.get("price"),
                            "swiggy_slug": str(rinfo.get("link", "")).strip() or np.nan,
                        }
                    )

    df = pd.DataFrame(rows)
    raw_count = len(df)
    audit.append(f"  Raw extracted listing rows: {raw_count:,} | Metadata keys skipped: {skipped_meta_keys:,}")

    # Parse numeric fields
    df["rating"] = df["rating_raw"].apply(parse_rating)
    df["cost_for_two_inr"] = df["price_raw"].apply(parse_inr_price)

    # Flag invalid/missing BEFORE dropping duplicates
    na_names = int(df["restaurant_name"].isna().sum())
    na_rating = int(df["rating"].isna().sum())
    na_cost = int(df["cost_for_two_inr"].isna().sum())
    invalid_cost = int(((df["cost_for_two_inr"].notna()) & ((df["cost_for_two_inr"] <= 0) | (df["cost_for_two_inr"] > 20000))).sum())
    audit.append(f"  Missing/unrated -> name: {na_names:,}, rating ('--'/blank): {na_rating:,} ({na_rating/raw_count*100:.1f}%), cost_for_two: {na_cost:,}")
    audit.append(f"  Extreme/invalid cost_for_two (<=0 or >20,000 INR): {invalid_cost:,} (set to NaN)")
    df.loc[(df["cost_for_two_inr"] <= 0) | (df["cost_for_two_inr"] > 20000), "cost_for_two_inr"] = np.nan

    # Remove records missing restaurant_name (cannot identify listing)
    df = df.dropna(subset=["restaurant_name"]).copy()

    # Check & remove duplicate Swiggy restaurant IDs (a restaurant listed under multiple sub-areas)
    dup_id_count = int(df.duplicated(subset=["swiggy_restaurant_id"]).sum())
    # Sort so rated rows and specific sub-areas are kept first
    df["_has_rating"] = df["rating"].notna().astype(int)
    df["_has_sub"] = (~df["sub_area"].isin(["City-Wide", "Unspecified Sub-Area"])).astype(int)
    df = (
        df.sort_values(["_has_rating", "_has_sub"], ascending=[False, False])
        .drop_duplicates(subset=["swiggy_restaurant_id"], keep="first")
        .drop(columns=["_has_rating", "_has_sub", "rating_raw", "price_raw"])
        .reset_index(drop=True)
    )
    audit.append(f"  Duplicate swiggy_restaurant_id rows removed (multi-zone listings): {dup_id_count:,}")

    # Normalize Biryani flag (do NOT fabricate missing cuisines)
    df["is_biryani_tagged"] = (
        df["cuisines"].fillna("").str.contains("biryani|biriyani|briyani", case=False)
        | df["restaurant_name"].fillna("").str.contains("biryani|biriyani|briyani", case=False)
    )

    # Reorder columns cleanly
    df = df[
        [
            "swiggy_restaurant_id",
            "restaurant_name",
            "city",
            "sub_area",
            "cuisines",
            "is_biryani_tagged",
            "rating",
            "cost_for_two_inr",
            "swiggy_slug",
        ]
    ]

    out_path = CLEAN_DIR / "swiggy_india_restaurants_clean.csv"
    df.to_csv(out_path, index=False)
    audit.append(f"  Cleaned rows saved: {len(df):,} unique restaurants across {df['city'].nunique():,} cities")
    audit.append(f"  Biryani-tagged restaurants: {int(df['is_biryani_tagged'].sum()):,} ({df['is_biryani_tagged'].mean()*100:.1f}%)")
    audit.append(f"  Saved to: {out_path.name}")
    return df


def clean_swiggy_india_menus(audit: list[str]) -> pd.DataFrame:
    """
    Source 2: SelvaJenner/SQL_Swiggy-Restaurant-Analysis-and-Insights (Swiggy.csv)
    Scraped Swiggy menu items for Bangalore & Ahmedabad (INR) — NOT sales transactions.
    """
    audit.append("\n" + "=" * 76)
    audit.append("2. SWIGGY INDIA MENUS — BANGALORE & AHMEDABAD (Swiggy.csv)")
    audit.append("=" * 76)

    raw_path = SRC_DIR / "selvajenner_swiggy_menus" / "Swiggy.csv"
    df = pd.read_csv(raw_path)
    raw_count = len(df)
    audit.append(f"  Raw rows loaded: {raw_count:,} x {df.shape[1]} cols")
    audit.append(f"  Exact duplicate rows: {int(df.duplicated().sum()):,}")

    # Isolate malformed restaurant-summary rows where `item` is missing and `price` says '₹600 FOR TWO'
    bad_rows = df[df["item"].isna() | df["price"].astype(str).str.contains("FOR TWO", case=False, na=False)]
    audit.append(f"  Malformed summary rows (missing item / 'FOR TWO' in item price): {len(bad_rows):,} (excluded & logged)")
    df = df.drop(index=bad_rows.index).copy()

    # Clean text whitespace
    for col in ["restaurant_name", "city", "address", "cuisine", "menu_category", "item", "veg_or_non-veg"]:
        df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan})

    # Rename columns to clean snake_case
    df = df.rename(
        columns={
            "cost_per_person": "cost_per_person_inr",
            "item": "item_name",
            "veg_or_non-veg": "veg_or_non_veg",
        }
    )

    # Parse numeric item price
    df["price_inr"] = df["price"].apply(parse_inr_price)
    invalid_price = int((df["price_inr"].isna() | (df["price_inr"] <= 0)).sum())
    audit.append(f"  Rows with null or <=0 item price_inr: {invalid_price:,}")
    df = df[df["price_inr"].notna() & (df["price_inr"] > 0)].copy()

    # Drop exact duplicate menu item lines within same restaurant
    dup_menu = int(df.duplicated(subset=["restaurant_no", "menu_category", "item_name", "price_inr"]).sum())
    df = df.drop_duplicates(subset=["restaurant_no", "menu_category", "item_name", "price_inr"], keep="first").copy()
    audit.append(f"  Duplicate menu lines removed (same restaurant, category, item, price): {dup_menu:,}")

    # Note: Do NOT trust URL suffix as global Swiggy ID (forensic audit proved it collides with rest.json!)
    df["is_biryani_item"] = df["item_name"].fillna("").str.contains("biryani|biriyani|briyani", case=False)
    df["is_biryani_restaurant"] = df["cuisine"].fillna("").str.contains("biryani|biriyani|briyani", case=False) | df["restaurant_name"].fillna("").str.contains("biryani|biriyani|briyani", case=False)

    # Add clean surrogate PK strictly for this table
    df = df.reset_index(drop=True)
    df.insert(0, "menu_line_id", np.arange(1, len(df) + 1))

    df = df[
        [
            "menu_line_id",
            "restaurant_no",
            "restaurant_name",
            "city",
            "address",
            "rating",
            "cost_per_person_inr",
            "cuisine",
            "is_biryani_restaurant",
            "menu_category",
            "item_name",
            "is_biryani_item",
            "price_inr",
            "veg_or_non_veg",
            "restaurant_link",
        ]
    ]

    # Report remaining nulls
    rem_na = df.isna().sum()
    rem_na = rem_na[rem_na > 0]
    audit.append(f"  Remaining nulls: {rem_na.to_dict() if len(rem_na) else 'None'}")

    out_path = CLEAN_DIR / "swiggy_india_menus_clean.csv"
    df.to_csv(out_path, index=False)
    audit.append(f"  Cleaned rows saved: {len(df):,} menu items | {df['restaurant_no'].nunique():,} restaurants | cities: {df['city'].value_counts().to_dict()}")
    audit.append(f"  Biryani menu items: {int(df['is_biryani_item'].sum()):,} (median price INR {df.loc[df['is_biryani_item'], 'price_inr'].median():.2f})")
    audit.append(f"  NOTE: `restaurant_no` is local to this CSV; NOT joined to rest.json due to verified ID collision.")
    audit.append(f"  Saved to: {out_path.name}")
    return df


def clean_zomato_bengaluru(audit: list[str]) -> pd.DataFrame:
    """
    Source 3: pranavmunusamy/swiggy-vs-zomato-intelligence (zomato_bangalore.csv)
    Public Kaggle Zomato Bengaluru listings snapshot (INR) — NOT sales transactions.
    """
    audit.append("\n" + "=" * 76)
    audit.append("3. ZOMATO BENGALURU LISTINGS (zomato_bangalore.csv)")
    audit.append("=" * 76)

    raw_path = SRC_DIR / "pranavmunusamy_swiggy_zomato_blr" / "zomato_bangalore.csv"
    df = pd.read_csv(raw_path)
    raw_count = len(df)
    audit.append(f"  Raw rows loaded: {raw_count:,} x {df.shape[1]} cols | Exact duplicates: {int(df.duplicated().sum()):,}")

    # Drop redundant index columns `Unnamed: 0` and `Unnamed: 9` after checking
    drop_cols = [c for c in ["Unnamed: 0", "Unnamed: 9"] if c in df.columns]
    df = df.drop(columns=drop_cols)

    df = df.rename(
        columns={
            "restaurant name": "restaurant_name",
            "restaurant type": "restaurant_type",
            "rate (out of 5)": "rating",
            "num of ratings": "num_ratings",
            "avg cost (two people)": "avg_cost_for_two_inr",
            "online_order": "online_order",
            "table booking": "table_booking",
            "cuisines type": "cuisines",
            "area": "area",
            "local address": "local_address",
        }
    )

    for col in ["restaurant_name", "restaurant_type", "online_order", "table_booking", "cuisines", "area", "local_address"]:
        df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan})

    # Check rating/cost ranges and convert invalid zeros/negatives to NaN
    bad_rating = int(((df["rating"] <= 0) | (df["rating"] > 5)).sum())
    bad_cost = int((df["avg_cost_for_two_inr"] <= 0).sum())
    audit.append(f"  Rows with rating outside (0,5]: {bad_rating:,} (set to NaN) | cost <= 0: {bad_cost:,} (set to NaN)")
    df.loc[(df["rating"] <= 0) | (df["rating"] > 5), "rating"] = np.nan
    df.loc[df["avg_cost_for_two_inr"] <= 0, "avg_cost_for_two_inr"] = np.nan

    # Remove exact business duplicates (same name + area + local_address + cuisines)
    dup_biz = int(df.duplicated(subset=["restaurant_name", "area", "local_address", "cuisines"]).sum())
    df = df.drop_duplicates(subset=["restaurant_name", "area", "local_address", "cuisines"], keep="first").copy()
    audit.append(f"  Duplicate restaurant listings removed (name + area + local_address + cuisines): {dup_biz:,}")

    df["is_biryani_tagged"] = (
        df["cuisines"].fillna("").str.contains("biryani|biriyani|briyani", case=False)
        | df["restaurant_name"].fillna("").str.contains("biryani|biriyani|briyani", case=False)
    )

    df = df.reset_index(drop=True)
    df.insert(0, "zomato_id", np.arange(1, len(df) + 1))

    out_path = CLEAN_DIR / "zomato_bengaluru_clean.csv"
    df.to_csv(out_path, index=False)
    audit.append(f"  Cleaned rows saved: {len(df):,} | Biryani-tagged: {int(df['is_biryani_tagged'].sum()):,} ({df['is_biryani_tagged'].mean()*100:.1f}%)")
    audit.append(f"  Saved to: {out_path.name}")
    return df


def clean_uk_takeaway_orders(audit: list[str]) -> pd.DataFrame:
    """
    Source 4: CQ-AI/Financial_datasets (mirror of Kaggle Takeaway Food Orders)
    File: restaurant-1-orders.csv
    REAL POS order transactions from an independent Indian takeaway in LONDON, UK (GBP £).
    SEPARATE from Swiggy/Zomato India — NEVER join to Indian datasets!
    """
    audit.append("\n" + "=" * 76)
    audit.append("4. UK INDIAN TAKEAWAY REAL POS ORDERS (restaurant-1-orders.csv | GBP £)")
    audit.append("=" * 76)

    raw_path = SRC_DIR / "kaggle_indian_takeaway_uk" / "restaurant-1-orders.csv"
    df = pd.read_csv(raw_path)
    raw_count = len(df)
    audit.append(f"  Raw rows loaded: {raw_count:,} x {df.shape[1]} cols")
    audit.append(f"  Unique Order Numbers: {df['Order Number'].nunique():,}")

    # Forensic check: compare `Total products` column vs actual row count per Order Number!
    row_counts = df.groupby("Order Number")["Item Name"].transform("count")
    exact_match_orders = int((df["Total products"] == row_counts).sum())
    exact_dups = int(df.duplicated().sum())
    audit.append(f"  Exact duplicate rows: {exact_dups:,}")
    audit.append(f"  Rows where `Total products` == row count in order: {exact_match_orders:,} / {raw_count:,}")
    # Check duplicate orders specifically: if dropping exact dups makes row count < Total products,
    # those duplicates are REAL separate POS entries (e.g., two customizations of the same dish)!
    dup_order_ids = df.loc[df.duplicated(keep=False), "Order Number"].unique()
    dup_check = df[df["Order Number"].isin(dup_order_ids)].groupby("Order Number").agg(
        actual_rows=("Item Name", "count"),
        unique_rows=("Item Name", lambda s: len(set(s))),
        reported_total_products=("Total products", "first"),
    )
    matches_reported = int((dup_check["actual_rows"] == dup_check["reported_total_products"]).sum())
    audit.append(
        f"  Forensic duplicate check: of {len(dup_check):,} orders containing identical rows, "
        f"{matches_reported:,} have actual_rows == reported Total products -> REAL separate POS line items (KEPT, NOT dropped!)"
    )

    # Standardize columns
    df = df.rename(
        columns={
            "Order Number": "order_number",
            "Order Date": "order_datetime_raw",
            "Item Name": "item_name",
            "Quantity": "quantity",
            "Product Price": "unit_price_gbp",
            "Total products": "reported_order_line_count",
        }
    )

    df["item_name"] = df["item_name"].astype(str).str.strip()
    dt = pd.to_datetime(df["order_datetime_raw"], dayfirst=True, errors="coerce")
    bad_dates = int(dt.isna().sum())
    audit.append(f"  Unparseable timestamps: {bad_dates:,}")

    df["order_datetime"] = dt.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["order_date"] = dt.dt.strftime("%Y-%m-%d")
    df["order_year_month"] = dt.dt.strftime("%Y-%m")
    df["day_of_week"] = dt.dt.day_name()
    df["is_weekend"] = (dt.dt.dayofweek >= 5).astype(int)
    df["order_hour"] = dt.dt.hour

    # Validate quantities & prices
    bad_qty = int((df["quantity"] <= 0).sum())
    bad_price = int((df["unit_price_gbp"] <= 0).sum())
    audit.append(f"  Rows with quantity <= 0: {bad_qty:,} | unit_price_gbp <= 0: {bad_price:,}")

    # Derived real revenue (NO fabricated cost/COGS/profit!)
    df["line_revenue_gbp"] = (df["quantity"] * df["unit_price_gbp"]).round(2)
    df["is_biryani_item"] = df["item_name"].str.contains("biryani|biriyani|briyani", case=False)

    df = df.reset_index(drop=True)
    df.insert(0, "order_line_id", np.arange(1, len(df) + 1))

    df = df[
        [
            "order_line_id",
            "order_number",
            "order_datetime",
            "order_date",
            "order_year_month",
            "day_of_week",
            "is_weekend",
            "order_hour",
            "item_name",
            "is_biryani_item",
            "quantity",
            "unit_price_gbp",
            "line_revenue_gbp",
            "reported_order_line_count",
        ]
    ]

    out_path = CLEAN_DIR / "uk_indian_takeaway_orders_clean.csv"
    df.to_csv(out_path, index=False)
    total_rev = float(df["line_revenue_gbp"].sum())
    biryani_rev = float(df.loc[df["is_biryani_item"], "line_revenue_gbp"].sum())
    audit.append(f"  Date range: {df['order_date'].min()} to {df['order_date'].max()}")
    audit.append(f"  Cleaned rows saved: {len(df):,} | Orders: {df['order_number'].nunique():,} | Total Revenue: GBP {total_rev:,.2f}")
    audit.append(f"  Biryani orders: {df.loc[df['is_biryani_item'], 'order_number'].nunique():,} | Biryani Revenue: GBP {biryani_rev:,.2f} ({biryani_rev/total_rev*100:.1f}% of revenue)")
    audit.append(f"  LIMITATIONS: UK London restaurant (GBP), NOT India (INR). No COGS, no gross profit, no discounts, no customer_id, no inventory.")
    audit.append(f"  Saved to: {out_path.name}")
    return df


def main() -> None:
    audit: list[str] = [
        "=" * 76,
        "BIRYANI BUSINESS ANALYTICS PLATFORM — REAL DATA QUALITY & CLEANING AUDIT",
        "=" * 76,
        "ZERO synthetic rows, ZERO Faker, ZERO fabricated joins or metrics.",
        "Original source files remain preserved unchanged in data/raw_sources/.",
        "",
        "EXCLUDED DOWNLOADED SOURCE:",
        "  - swiggy_bangalore.csv (pranavmunusamy repo): 650 rows, 596 exact duplicates,",
        "    only 31 unique restaurants. Excluded from cleaned tables for poor coverage.",
        "  - indian_food.csv (lovnishverma repo, BSD-2-Clause): Reference catalog only",
        "    (255 Indian dishes, 1 biryani row). Preserved in raw_sources/ as reference.",
    ]

    clean_swiggy_india_restaurants(audit)
    clean_swiggy_india_menus(audit)
    clean_zomato_bengaluru(audit)
    clean_uk_takeaway_orders(audit)

    audit.append("\n" + "=" * 76)
    audit.append("END OF DATA QUALITY & CLEANING AUDIT")
    audit.append("=" * 76)

    report = "\n".join(audit)
    report_path = REPORTS_DIR / "data_quality_audit.txt"
    report_path.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nAudit report saved to: {report_path}")


if __name__ == "__main__":
    main()
