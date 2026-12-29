"""
inspect_real_structures.py
--------------------------
Deep inspection of the real downloaded files to verify:
1. Exact JSON nesting inside ashishjangra_swiggy_india/rest.json.zip
2. Whether Swiggy numeric restaurant IDs exist in both rest.json and Swiggy.csv (reliable join test!)
3. Exact contents of `zomato_bangalore.csv` and `Swiggy.csv` quirks (e.g., prices, rating strings)
4. Exact contents of `restaurant-1-orders.csv` duplicates & anomalies
"""

from __future__ import annotations

import json
import pathlib
import re
import zipfile

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "raw_sources"


def extract_swiggy_id(url: object) -> str | None:
    if not isinstance(url, str):
        return None
    m = re.search(r"-(\d+)\s*$", url.strip().rstrip("/"))
    return m.group(1) if m else None


def main() -> None:
    # 1. Inspect rest.json structure & sample nested vs flat cities
    zpath = SRC / "ashishjangra_swiggy_india" / "rest.json.zip"
    with zipfile.ZipFile(zpath, "r") as zf:
        data = json.loads(zf.read("rest.json").decode("utf-8"))

    nested_cities = []
    flat_cities = []
    swiggy_ids_json = set()
    sample_nested = None
    sample_flat = None

    for city, val in data.items():
        if not isinstance(val, dict):
            continue
        if "restaurants" in val and isinstance(val["restaurants"], dict):
            flat_cities.append(city)
            if sample_flat is None and len(val["restaurants"]) > 0:
                rk = next(iter(val["restaurants"]))
                sample_flat = (city, rk, val["restaurants"][rk])
            for rk in val["restaurants"].keys():
                swiggy_ids_json.add(str(rk))
        else:
            nested_cities.append(city)
            if sample_nested is None:
                sub = next(iter(val.keys()))
                rk = next(iter(val[sub].get("restaurants", {})))
                sample_nested = (city, sub, rk, val[sub]["restaurants"][rk])
            for sub, sval in val.items():
                if isinstance(sval, dict) and isinstance(sval.get("restaurants"), dict):
                    for rk in sval["restaurants"].keys():
                        swiggy_ids_json.add(str(rk))

    print(f"rest.json flat cities: {len(flat_cities)} | nested cities (with sub-areas): {len(nested_cities)}")
    print("Nested city names (first 15):", nested_cities[:15])
    print("Sample flat:", sample_flat)
    print("Sample nested:", sample_nested)
    print("Unique Swiggy numeric IDs in rest.json:", f"{len(swiggy_ids_json):,}")

    # 2. Check Swiggy.csv IDs & overlap with rest.json!
    sw = pd.read_csv(SRC / "selvajenner_swiggy_menus" / "Swiggy.csv")
    sw["swiggy_id"] = sw["restaurant_link"].apply(extract_swiggy_id)
    sw_ids = set(sw["swiggy_id"].dropna())
    overlap = sw_ids & swiggy_ids_json
    print(f"\nSwiggy.csv unique restaurant_link: {sw['restaurant_link'].nunique()} | extracted swiggy_ids: {len(sw_ids)}")
    print(f"EXACT Swiggy numeric ID overlap (Swiggy.csv ∩ rest.json): {len(overlap)} / {len(sw_ids)}")
    # Check price values in Swiggy.csv
    num_price = pd.to_numeric(sw["price"], errors="coerce")
    print(f"Swiggy.csv non-numeric prices: {int(num_price.isna().sum())}")
    if num_price.isna().sum() > 0:
        print("  Sample non-numeric prices:", sw.loc[num_price.isna(), "price"].value_counts().head(10).to_dict())
    print(f"Swiggy.csv rating min/max: {sw['rating'].min()} / {sw['rating'].max()}")
    print("Swiggy.csv rows with rating <= 0:", int((sw["rating"] <= 0).sum()))
    print("Swiggy.csv rows with cost_per_person <= 0:", int((sw["cost_per_person"] <= 0).sum()))
    print("Swiggy.csv null-heavy sample:")
    print(sw[sw["item"].isna()].head(3).to_string(index=False))

    # 3. Check overlap between Swiggy.csv and rest.json on sample matched IDs (are names consistent?)
    if overlap:
        sample_match = list(overlap)[:5]
        print("\nSample matched IDs check (Swiggy.csv vs rest.json name check):")
        lookup_json = {}
        for city, val in data.items():
            if isinstance(val, dict) and "restaurants" in val and isinstance(val["restaurants"], dict):
                for rk, rv in val["restaurants"].items():
                    if str(rk) in sample_match:
                        lookup_json[str(rk)] = (city, None, rv.get("name"))
            elif isinstance(val, dict):
                for sub, sval in val.items():
                    if isinstance(sval, dict) and isinstance(sval.get("restaurants"), dict):
                        for rk, rv in sval["restaurants"].items():
                            if str(rk) in sample_match:
                                lookup_json[str(rk)] = (city, sub, rv.get("name"))
        for sid in sample_match:
            sw_name = sw.loc[sw["swiggy_id"] == sid, "restaurant_name"].iloc[0]
            sw_city = sw.loc[sw["swiggy_id"] == sid, "city"].iloc[0]
            print(f"  ID {sid}: Swiggy.csv=({sw_city}, '{sw_name}') | rest.json={lookup_json.get(sid)}")

    # 4. Check restaurant-1-orders.csv anomalies
    uk = pd.read_csv(SRC / "kaggle_indian_takeaway_uk" / "restaurant-1-orders.csv")
    print(f"\nrestaurant-1-orders.csv shape: {uk.shape}")
    print("Duplicate full rows:", int(uk.duplicated().sum()))
    print("Sample duplicate pairs:")
    dup_df = uk[uk.duplicated(keep=False)].sort_values(["Order Number", "Item Name"])
    print(dup_df.head(6).to_string(index=False))
    print("Quantity <= 0:", int((uk["Quantity"] <= 0).sum()), "| Max Qty:", int(uk["Quantity"].max()))
    print("Price <= 0:", int((uk["Product Price"] <= 0).sum()), "| Min/Max Price (GBP):", uk["Product Price"].min(), uk["Product Price"].max())


if __name__ == "__main__":
    main()
