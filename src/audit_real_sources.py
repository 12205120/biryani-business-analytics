"""
audit_real_sources.py
---------------------
Inspects every downloaded original source file in `data/raw_sources/`
WITHOUT modifying any source file. Prints shapes, columns, nulls,
duplicates, date ranges, Biryani counts, and sample records.
"""

from __future__ import annotations

import json
import pathlib
import zipfile

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "raw_sources"


def show_df(label: str, df: pd.DataFrame, name_cols: list[str] | None = None) -> None:
    print("\n" + "=" * 72)
    print(f"SOURCE: {label}")
    print("=" * 72)
    print(f"Shape: {len(df):,} rows x {df.shape[1]} cols | Exact duplicates: {int(df.duplicated().sum()):,}")
    print("Columns & dtypes:")
    for col in df.columns:
        na = int(df[col].isna().sum())
        na_pct = na / len(df) * 100 if len(df) else 0.0
        print(f"  - {col:25s} | {str(df[col].dtype):10s} | nulls={na:>6,} ({na_pct:5.2f}%) | nunique={df[col].nunique():>7,}")
    if name_cols:
        for c in name_cols:
            if c in df.columns:
                mask = df[c].astype(str).str.contains("biryani|biriyani|briyani", case=False, na=False)
                print(f"Rows matching 'biryani' in `{c}`: {int(mask.sum()):,}")
    print("Sample (first 3 rows):")
    print(df.head(3).to_string(index=False))


def main() -> None:
    # 1. Inspect AshishJangra27 CC0-1.0 rest.json.zip
    zpath = SRC / "ashishjangra_swiggy_india" / "rest.json.zip"
    print("\n" + "=" * 72)
    print("SOURCE: ashishjangra_swiggy_india/rest.json.zip (CC0-1.0)")
    print("=" * 72)
    with zipfile.ZipFile(zpath, "r") as zf:
        print("Zip contents:", [(i.filename, f"{i.file_size:,} bytes") for i in zf.infolist()])
        json_name = [n for n in zf.namelist() if n.endswith(".json")][0]
        raw_bytes = zf.read(json_name)
        data = json.loads(raw_bytes.decode("utf-8"))
        print(f"Top-level JSON type: {type(data).__name__} | keys/len: {len(data):,}")
        if isinstance(data, dict):
            sample_keys = list(data.keys())[:3]
            print("Sample top-level keys:", sample_keys)
            first_val = data[sample_keys[0]]
            print("Type of first value:", type(first_val).__name__)
            if isinstance(first_val, dict):
                print("Keys of first city:", list(first_val.keys())[:5])
                if "restaurants" in first_val and isinstance(first_val["restaurants"], dict):
                    rk = list(first_val["restaurants"].keys())[0]
                    print("Sample restaurant keys:", list(first_val["restaurants"][rk].keys()))
                    # Count total restaurants & check sub-cities
                    city_count = 0
                    rest_count = 0
                    biryani_rests = 0
                    has_menu = 0
                    for ck, cv in data.items():
                        if isinstance(cv, dict):
                            if "restaurants" in cv and isinstance(cv["restaurants"], dict):
                                city_count += 1
                                for r_obj in cv["restaurants"].values():
                                    if isinstance(r_obj, dict):
                                        rest_count += 1
                                        if "biryani" in str(r_obj.get("cuisine", "")).lower() or "biryani" in str(r_obj.get("name", "")).lower():
                                            biryani_rests += 1
                                        if r_obj.get("menu"):
                                            has_menu += 1
                            else:
                                # Nested state/area -> city -> restaurants
                                for sk, sv in cv.items():
                                    if isinstance(sv, dict) and "restaurants" in sv and isinstance(sv["restaurants"], dict):
                                        city_count += 1
                                        for r_obj in sv["restaurants"].values():
                                            if isinstance(r_obj, dict):
                                                rest_count += 1
                                                if "biryani" in str(r_obj.get("cuisine", "")).lower() or "biryani" in str(r_obj.get("name", "")).lower():
                                                    biryani_rests += 1
                                                if r_obj.get("menu"):
                                                    has_menu += 1
                    print(f"Parsed cities/sub-regions: {city_count:,} | restaurants: {rest_count:,} | biryani-tagged: {biryani_rests:,} | with menu field: {has_menu:,}")
                else:
                    print("First value preview:", str(first_val)[:500])

    # 2. SelvaJenner Swiggy.csv
    sw_menu = pd.read_csv(SRC / "selvajenner_swiggy_menus" / "Swiggy.csv")
    show_df("selvajenner_swiggy_menus/Swiggy.csv", sw_menu, ["cuisine", "item", "restaurant_name"])
    print("Unique cities:", sw_menu["city"].nunique(), "| Top 10:", sw_menu["city"].value_counts().head(10).to_dict())
    print("Unique restaurants:", sw_menu["restaurant_no"].nunique())

    # 3. pranavmunusamy Swiggy & Zomato Bengaluru
    sw_blr = pd.read_csv(SRC / "pranavmunusamy_swiggy_zomato_blr" / "swiggy_bangalore.csv")
    show_df("pranavmunusamy_swiggy_zomato_blr/swiggy_bangalore.csv", sw_blr, ["cuisines", "name", "restaurant_name", "cuisine"])

    zo_blr = pd.read_csv(SRC / "pranavmunusamy_swiggy_zomato_blr" / "zomato_bangalore.csv")
    show_df("pranavmunusamy_swiggy_zomato_blr/zomato_bangalore.csv", zo_blr, ["cuisines", "name", "restaurant_name", "cuisine"])

    # 4. indian_food.csv
    ind_food = pd.read_csv(SRC / "lovnishverma_indian_food" / "indian_food.csv")
    show_df("lovnishverma_indian_food/indian_food.csv", ind_food, ["name"])

    # 5. Real Indian Takeaway POS orders (London, UK — separate source!)
    uk_orders = pd.read_csv(SRC / "kaggle_indian_takeaway_uk" / "restaurant-1-orders.csv")
    show_df("kaggle_indian_takeaway_uk/restaurant-1-orders.csv (UK, GBP)", uk_orders, ["Item Name"])
    dt_parsed = pd.to_datetime(uk_orders["Order Date"], dayfirst=True, errors="coerce")
    print(f"Order Date range: {dt_parsed.min()} to {dt_parsed.max()} | unparseable: {int(dt_parsed.isna().sum())}")
    print(f"Unique Orders: {uk_orders['Order Number'].nunique():,} | Unique Items: {uk_orders['Item Name'].nunique():,}")
    biryani_items = uk_orders.loc[
        uk_orders["Item Name"].astype(str).str.contains("biryani|biriyani|briyani", case=False, na=False),
        "Item Name",
    ].unique()
    print(f"Distinct Biryani items sold ({len(biryani_items)}):", sorted(biryani_items.tolist())[:15])


if __name__ == "__main__":
    main()
