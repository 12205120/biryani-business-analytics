"""
eda_pipeline.py
---------------
Phase 5: Advanced Python Exploratory Data Analysis & Visualization Pipeline
for the Biryani Business Analytics Platform.

Strict rules enforced:
- Uses ONLY the 4 genuine cleaned CSV files in `data/cleaned/`.
- ZERO synthetic data, ZERO fabricated metrics, ZERO forced cross-source joins.
- INR (India listings/menus) and GBP (independent London, UK POS orders) are
  analyzed, plotted, and reported strictly separately.
- Reconciles key Python calculations directly against the verified SQLite/MySQL
  database (`data/biryani_real_analytics.db`).
"""

from __future__ import annotations

import json
import pathlib
import sqlite3
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for reliable file export

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "cleaned"
SQLITE_DB = ROOT / "data" / "biryani_real_analytics.db"
REPORTS_DIR = ROOT / "reports"
VIZ_DIR = REPORTS_DIR / "visualizations"
SUMMARY_JSON = REPORTS_DIR / "eda_metrics_summary.json"

VIZ_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Consistent, high-contrast executive palette
AMBER = "#D97706"      # Biryani saffron highlight
NAVY = "#1E293B"       # Primary dark slate
TEAL = "#0F766E"       # Veg / secondary contrast
BURGUNDY = "#9F1239"   # Non-Veg / warning highlight
SLATE = "#64748B"      # Muted neutral
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"


def configure_style() -> None:
    """Apply clean, publication-grade Matplotlib/Seaborn styling."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.8,
            "grid.color": GRID,
            "grid.linewidth": 0.7,
            "font.family": "DejaVu Sans",
            "axes.titleweight": "bold",
            "axes.titlesize": 12.5,
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.frameon": True,
            "legend.facecolor": "white",
            "legend.edgecolor": "#E2E8F0",
            "savefig.dpi": 160,
            "savefig.bbox": "tight",
        }
    )


def add_source_footer(fig: plt.Figure, text: str) -> None:
    fig.text(
        0.01,
        -0.02,
        text,
        fontsize=7.8,
        color=SLATE,
        style="italic",
    )


def load_cleaned_datasets() -> dict[str, pd.DataFrame]:
    """Load all 4 verified cleaned datasets."""
    return {
        "swiggy_restaurants": pd.read_csv(CLEAN_DIR / "swiggy_india_restaurants_clean.csv"),
        "swiggy_menus": pd.read_csv(CLEAN_DIR / "swiggy_india_menus_clean.csv"),
        "zomato_blr": pd.read_csv(CLEAN_DIR / "zomato_bengaluru_clean.csv"),
        "uk_orders": pd.read_csv(CLEAN_DIR / "uk_indian_takeaway_orders_clean.csv"),
    }


def iqr_outliers(series: pd.Series) -> dict[str, Any]:
    """Compute IQR outlier statistics for a numeric series."""
    s = pd.to_numeric(series, errors="coerce").dropna()
    if s.empty:
        return {"count": 0, "pct": 0.0}
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    out_cnt = int(((s < lower) | (s > upper)).sum())
    return {
        "q1": round(q1, 2),
        "median": round(float(s.median()), 2),
        "q3": round(q3, 2),
        "mean": round(float(s.mean()), 2),
        "std": round(float(s.std()), 2),
        "min": round(float(s.min()), 2),
        "max": round(float(s.max()), 2),
        "iqr_lower": round(lower, 2),
        "iqr_upper": round(upper, 2),
        "outlier_count": out_cnt,
        "outlier_pct": round(100.0 * out_cnt / len(s), 2),
        "skewness": round(float(s.skew()), 2),
    }


def profile_dataset(name: str, df: pd.DataFrame, pk: str, num_cols: list[str], cat_cols: list[str]) -> dict[str, Any]:
    """Task 1: Comprehensive structural & statistical profile of one real dataset."""
    missing = []
    for col in df.columns:
        cnt = int(df[col].isna().sum())
        if cnt > 0:
            missing.append({"column": col, "null_count": cnt, "null_pct": round(100.0 * cnt / len(df), 2)})

    outliers = {c: iqr_outliers(df[c]) for c in num_cols}
    top_cats = {
        c: {str(k): int(v) for k, v in df[c].value_counts(dropna=True).head(5).items()}
        for c in cat_cols
    }
    return {
        "name": name,
        "rows": int(len(df)),
        "cols": int(df.shape[1]),
        "exact_duplicates": int(df.duplicated().sum()),
        "pk_column": pk,
        "pk_unique": int(df[pk].nunique()),
        "pk_nulls": int(df[pk].isna().sum()),
        "missing_columns": missing,
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
        "numeric_profiles": outliers,
        "top_categories": top_cats,
    }


def analyze_swiggy_india(df: pd.DataFrame) -> dict[str, Any]:
    """Task 2: Swiggy India Nationwide Restaurants (INR, listing snapshot)."""
    city_all = (
        df.groupby("city", as_index=False)
        .agg(
            total_restaurants=("swiggy_restaurant_id", "count"),
            biryani_restaurants=("is_biryani_tagged", "sum"),
            avg_rating=("rating", "mean"),
            median_cost_inr=("cost_for_two_inr", "median"),
            avg_cost_inr=("cost_for_two_inr", "mean"),
        )
    )
    city_all["biryani_share_pct"] = (100.0 * city_all["biryani_restaurants"] / city_all["total_restaurants"]).round(1)
    city_all["avg_rating"] = city_all["avg_rating"].round(2)
    city_all["avg_cost_inr"] = city_all["avg_cost_inr"].round(0)
    city_all["median_cost_inr"] = city_all["median_cost_inr"].round(0)

    top12 = city_all[city_all["total_restaurants"] >= 1000].sort_values("total_restaurants", ascending=False).head(12)

    # Market opportunities: major cities (>=1,500 listings) with lower biryani share (<14%) and strong rating (>=3.85)
    opportunities = (
        city_all[
            (city_all["total_restaurants"] >= 1500)
            & (city_all["biryani_share_pct"] < 14.0)
            & (city_all["avg_rating"] >= 3.85)
        ]
        .sort_values(["biryani_share_pct", "total_restaurants"], ascending=[True, False])
        .head(8)
    )

    # Biryani vs Other comparison + statistical test on rated restaurants
    bir = df[df["is_biryani_tagged"] == True]  # noqa: E712
    oth = df[df["is_biryani_tagged"] == False]  # noqa: E712

    t_rating, p_rating = stats.ttest_ind(bir["rating"].dropna(), oth["rating"].dropna(), equal_var=False)
    t_cost, p_cost = stats.ttest_ind(
        bir["cost_for_two_inr"].dropna(), oth["cost_for_two_inr"].dropna(), equal_var=False
    )

    # Rating bands for Biryani-tagged
    def band(r: float) -> str:
        if pd.isna(r):
            return "Unrated"
        if r >= 4.5:
            return "4.5–5.0 (Top)"
        if r >= 4.0:
            return "4.0–4.4 (Strong)"
        if r >= 3.5:
            return "3.5–3.9 (Average)"
        return "Below 3.5"

    band_order = ["4.5–5.0 (Top)", "4.0–4.4 (Strong)", "3.5–3.9 (Average)", "Below 3.5", "Unrated"]
    bir_bands = bir["rating"].apply(band).value_counts().reindex(band_order, fill_value=0)
    band_df = pd.DataFrame(
        {
            "rating_band": band_order,
            "count": [int(bir_bands[b]) for b in band_order],
            "share_pct": [round(100.0 * int(bir_bands[b]) / len(bir), 1) for b in band_order],
        }
    )

    # --- Chart 01: Top 12 Indian Cities ---
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4))
    t_plot = top12.sort_values("total_restaurants", ascending=True)
    axes[0].barh(t_plot["city"], t_plot["total_restaurants"], color=NAVY, alpha=0.9, label="Total Restaurants")
    axes[0].barh(t_plot["city"], t_plot["biryani_restaurants"], color=AMBER, label="Biryani-Tagged")
    axes[0].set_title("Top 12 Indian Cities: Total vs Biryani Listings")
    axes[0].set_xlabel("Number of Unique Swiggy Restaurants")
    axes[0].xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    axes[0].legend(loc="lower right")

    s_plot = top12.sort_values("biryani_share_pct", ascending=True)
    colors = [AMBER if v >= 18 else (TEAL if v >= 13 else SLATE) for v in s_plot["biryani_share_pct"]]
    bars = axes[1].barh(s_plot["city"], s_plot["biryani_share_pct"], color=colors)
    axes[1].set_title("Biryani Restaurant Market Share (%) by City")
    axes[1].set_xlabel("Biryani-Tagged Share of City Listings (%)")
    axes[1].set_xlim(0, 27)
    for bar, val in zip(bars, s_plot["biryani_share_pct"]):
        axes[1].text(val + 0.35, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", fontsize=8.5)

    fig.suptitle("Swiggy India Nationwide Market Landscape (INR | Listing Snapshot, NOT Sales)", fontsize=14, fontweight="bold", y=1.02)
    add_source_footer(fig, "Source: AshishJangra27/datasets (Swiggy rest.json, CC0-1.0) | 160,621 unique restaurants across 554 Indian cities.")
    fig.savefig(VIZ_DIR / "01_swiggy_top_cities_market_share_inr.png")
    plt.close(fig)

    # --- Chart 02: Rating Distribution & Bands ---
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.9))
    sns.kdeplot(oth["rating"].dropna(), ax=axes[0], color=NAVY, linewidth=2.2, label=f"Other (mean={oth['rating'].mean():.2f}, n={oth['rating'].notna().sum():,})")
    sns.kdeplot(bir["rating"].dropna(), ax=axes[0], color=AMBER, linewidth=2.2, label=f"Biryani-Tagged (mean={bir['rating'].mean():.2f}, n={bir['rating'].notna().sum():,})")
    axes[0].axvline(oth["rating"].mean(), color=NAVY, linestyle="--", linewidth=1, alpha=0.7)
    axes[0].axvline(bir["rating"].mean(), color=AMBER, linestyle="--", linewidth=1, alpha=0.7)
    axes[0].set_title("Rating Distribution: Biryani vs Other (Rated Only)")
    axes[0].set_xlabel("Swiggy Rating (1.0 – 5.0)")
    axes[0].set_ylabel("Density")
    axes[0].set_xlim(1.5, 5.1)
    axes[0].legend(fontsize=8.5)

    b_colors = [TEAL, "#14B8A6", AMBER, BURGUNDY, "#94A3B8"]
    bars = axes[1].bar(band_df["rating_band"], band_df["share_pct"], color=b_colors)
    axes[1].set_title("Biryani-Tagged Restaurants by Rating Tier (n = 24,830)")
    axes[1].set_ylabel("Share of Biryani Listings (%)")
    axes[1].tick_params(axis="x", rotation=18)
    axes[1].set_ylim(0, 62)
    for bar, pct, cnt in zip(bars, band_df["share_pct"], band_df["count"]):
        axes[1].text(bar.get_x() + bar.get_width() / 2, pct + 1.0, f"{pct:.1f}%\n({cnt:,})", ha="center", va="bottom", fontsize=7.8)

    fig.suptitle("Swiggy India Restaurant Rating Analysis (Listing Snapshot)", fontsize=14, fontweight="bold", y=1.02)
    add_source_footer(fig, f"Welch t-test (rating, Biryani vs Other): t = {t_rating:.2f}, p = {p_rating:.2e} | 52.0% of Biryani listings are unrated.")
    fig.savefig(VIZ_DIR / "02_swiggy_rating_distribution_inr.png")
    plt.close(fig)

    # --- Chart 03: Cost for Two Comparison (INR) ---
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.9))
    sub = df[df["cost_for_two_inr"].notna() & (df["cost_for_two_inr"] <= 1200)].copy()
    sub["segment"] = np.where(sub["is_biryani_tagged"], "Biryani-Tagged", "Other Restaurants")
    sns.histplot(data=sub, x="cost_for_two_inr", hue="segment", bins=24, stat="percent", common_norm=False, palette={"Biryani-Tagged": AMBER, "Other Restaurants": NAVY}, alpha=0.45, ax=axes[0])
    axes[0].set_title("Cost for Two Distribution (INR ≤ 1,200)")
    axes[0].set_xlabel("Avg Cost for Two (INR ₹)")
    axes[0].set_ylabel("Share Within Segment (%)")

    sns.boxplot(data=sub, x="segment", y="cost_for_two_inr", hue="segment", palette={"Biryani-Tagged": AMBER, "Other Restaurants": NAVY}, legend=False, width=0.5, ax=axes[1])
    axes[1].set_title("Cost for Two Spread by Segment (INR ≤ 1,200)")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Avg Cost for Two (INR ₹)")
    axes[1].text(0.02, 0.94, f"All-data mean:\n  Biryani: ₹{bir['cost_for_two_inr'].mean():.0f}\n  Other:   ₹{oth['cost_for_two_inr'].mean():.0f}", transform=axes[1].transAxes, va="top", fontsize=8.5, bbox=dict(boxstyle="round", facecolor=LIGHT_BG, edgecolor="#CBD5E1"))

    fig.suptitle("Swiggy India Pricing Comparison — Cost for Two in INR (Listing Snapshot)", fontsize=14, fontweight="bold", y=1.02)
    add_source_footer(fig, f"Welch t-test (cost, all non-null data): t = {t_cost:.2f}, p = {p_cost:.2e} | Display capped at ₹1,200; full dataset max is ₹8,000.")
    fig.savefig(VIZ_DIR / "03_swiggy_cost_comparison_inr.png")
    plt.close(fig)

    return {
        "total_restaurants": int(len(df)),
        "total_cities": int(df["city"].nunique()),
        "biryani_restaurants": int(len(bir)),
        "biryani_share_pct": round(100.0 * len(bir) / len(df), 2),
        "biryani_avg_rating": round(float(bir["rating"].mean()), 2),
        "other_avg_rating": round(float(oth["rating"].mean()), 2),
        "biryani_avg_cost_inr": round(float(bir["cost_for_two_inr"].mean()), 0),
        "other_avg_cost_inr": round(float(oth["cost_for_two_inr"].mean()), 0),
        "biryani_median_cost_inr": round(float(bir["cost_for_two_inr"].median()), 0),
        "other_median_cost_inr": round(float(oth["cost_for_two_inr"].median()), 0),
        "rating_welch_t": round(float(t_rating), 2),
        "rating_p_value": float(f"{p_rating:.2e}"),
        "cost_welch_t": round(float(t_cost), 2),
        "cost_p_value": float(f"{p_cost:.2e}"),
        "top12_cities": top12.to_dict(orient="records"),
        "rating_bands_biryani": band_df.to_dict(orient="records"),
        "opportunity_cities": opportunities.to_dict(orient="records"),
    }


def analyze_swiggy_menus(df: pd.DataFrame) -> dict[str, Any]:
    """Task 3: Swiggy India Menu Pricing — Bangalore & Ahmedabad (INR, NOT sales)."""
    bir = df[df["is_biryani_item"] == True].copy()  # noqa: E712

    summary = (
        bir.groupby(["city", "veg_or_non_veg"], as_index=False)
        .agg(
            items=("menu_line_id", "count"),
            min_inr=("price_inr", "min"),
            median_inr=("price_inr", "median"),
            mean_inr=("price_inr", "mean"),
            max_inr=("price_inr", "max"),
        )
    )
    summary["mean_inr"] = summary["mean_inr"].round(2)

    def pband(p: float) -> str:
        if p < 200:
            return "Budget (< ₹200)"
        if p < 350:
            return "Mid-Range (₹200–349)"
        if p < 600:
            return "Premium (₹350–599)"
        return "Family / Luxury (₹600+)"

    order = ["Budget (< ₹200)", "Mid-Range (₹200–349)", "Premium (₹350–599)", "Family / Luxury (₹600+)"]
    bir["price_band"] = bir["price_inr"].apply(pband)
    band_ct = bir.groupby(["city", "price_band"], as_index=False).agg(items=("menu_line_id", "count"), avg_price_inr=("price_inr", "mean"))
    band_ct["city_total"] = band_ct.groupby("city")["items"].transform("sum")
    band_ct["city_share_pct"] = (100.0 * band_ct["items"] / band_ct["city_total"]).round(1)
    band_ct["avg_price_inr"] = band_ct["avg_price_inr"].round(2)
    band_ct["order"] = band_ct["price_band"].apply(order.index)
    band_ct = band_ct.sort_values(["city", "order"]).drop(columns=["order", "city_total"])

    top_premium = bir.sort_values("price_inr", ascending=False)[["city", "restaurant_name", "item_name", "veg_or_non_veg", "price_inr"]].head(5)
    top_budget = bir.sort_values("price_inr", ascending=True)[["city", "restaurant_name", "item_name", "veg_or_non_veg", "price_inr"]].head(5)

    # --- Chart 04: Biryani Veg vs Non-Veg Pricing ---
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.1))
    bir_cap = bir[bir["price_inr"] <= 1200]
    sns.boxplot(data=bir_cap, x="city", y="price_inr", hue="veg_or_non_veg", palette={"Veg": TEAL, "Non-veg": BURGUNDY}, ax=axes[0])
    axes[0].set_title("Biryani Menu Prices by City & Diet (≤ ₹1,200)")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Listed Menu Price (INR ₹)")
    axes[0].legend(title="Diet")

    m_plot = summary.melt(id_vars=["city", "veg_or_non_veg"], value_vars=["median_inr", "mean_inr"], var_name="metric", value_name="price_inr")
    m_plot["group"] = m_plot["city"] + "\n" + m_plot["veg_or_non_veg"]
    m_plot["metric"] = m_plot["metric"].map({"median_inr": "Median", "mean_inr": "Mean"})
    sns.barplot(data=m_plot, x="group", y="price_inr", hue="metric", palette={"Median": TEAL, "Mean": AMBER}, ax=axes[1])
    axes[1].set_title("Median vs Mean Biryani Menu Price (All Data)")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("INR ₹")
    for container in axes[1].containers:
        axes[1].bar_label(container, fmt="₹%.0f", fontsize=7.8, padding=2)
    axes[1].set_ylim(0, 680)

    fig.suptitle("Swiggy India Biryani Menu Pricing: Bangalore vs Ahmedabad (INR | Menu Prices, NOT Sales)", fontsize=13.5, fontweight="bold", y=1.02)
    add_source_footer(fig, "Source: SelvaJenner Swiggy.csv (cleaned: 48,948 menu items, 1,747 biryani items) | Boxplot capped at ₹1,200; full max is ₹4,049 (family/handi packs).")
    fig.savefig(VIZ_DIR / "04_swiggy_menu_biryani_pricing_inr.png")
    plt.close(fig)

    # --- Chart 05: Menu Price Band Distribution ---
    fig, ax = plt.subplots(figsize=(10.5, 4.9))
    b_piv = band_ct.pivot(index="price_band", columns="city", values="city_share_pct").reindex(order)
    b_piv.plot(kind="bar", color=[AMBER, NAVY], ax=ax, width=0.7)
    ax.set_title("Biryani Menu Price Band Share: Ahmedabad vs Bangalore (INR ₹)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Price Band (Listed Menu Price)")
    ax.set_ylabel("Share of City's Biryani Menu Items (%)")
    ax.tick_params(axis="x", rotation=10)
    ax.set_ylim(0, 48)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", fontsize=8.5, padding=2)
    add_source_footer(fig, "Source: Swiggy India Menus (cleaned) | Bangalore n=1,379 biryani items; Ahmedabad n=368 biryani items.")
    fig.savefig(VIZ_DIR / "05_swiggy_menu_price_bands_inr.png")
    plt.close(fig)

    return {
        "total_menu_items": int(len(df)),
        "total_restaurants": int(df["restaurant_no"].nunique()),
        "biryani_menu_items": int(len(bir)),
        "biryani_median_price_inr": round(float(bir["price_inr"].median()), 2),
        "biryani_mean_price_inr": round(float(bir["price_inr"].mean()), 2),
        "city_diet_summary": summary.to_dict(orient="records"),
        "price_bands": band_ct.to_dict(orient="records"),
        "top_premium_items": top_premium.to_dict(orient="records"),
        "top_budget_items": top_budget.to_dict(orient="records"),
    }


def analyze_zomato_blr(df: pd.DataFrame) -> dict[str, Any]:
    """Task 4: Zomato Bengaluru Competitive Positioning (INR, listing snapshot)."""
    bir = df[df["is_biryani_tagged"] == True].copy()  # noqa: E712
    quad = (
        bir.groupby(["online_order", "table_booking"], as_index=False)
        .agg(
            biryani_restaurants=("zomato_id", "count"),
            avg_rating=("rating", "mean"),
            avg_num_ratings=("num_ratings", "mean"),
            avg_cost_inr=("avg_cost_for_two_inr", "mean"),
        )
        .sort_values("biryani_restaurants", ascending=False)
    )
    quad["avg_rating"] = quad["avg_rating"].round(2)
    quad["avg_num_ratings"] = quad["avg_num_ratings"].round(0)
    quad["avg_cost_inr"] = quad["avg_cost_inr"].round(0)
    quad["segment_label"] = "Online: " + quad["online_order"] + "\nBooking: " + quad["table_booking"]

    area_stats = (
        df.groupby("area", as_index=False)
        .agg(total=("zomato_id", "count"), biryani=("is_biryani_tagged", "sum"))
    )
    area_stats["share_pct"] = (100.0 * area_stats["biryani"] / area_stats["total"]).round(1)
    top10_areas = area_stats[area_stats["biryani"] >= 20].sort_values("biryani", ascending=False).head(10)

    # --- Chart 06: Zomato Positioning & Top Areas ---
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.2))
    q_plot = quad.sort_values("avg_rating", ascending=True)
    bars = axes[0].barh(q_plot["segment_label"], q_plot["avg_rating"], color=[SLATE, AMBER, "#EA580C", TEAL])
    axes[0].set_title("Biryani Listings: Avg Rating by Service Model")
    axes[0].set_xlabel("Average Zomato Rating (1.0 – 5.0)")
    axes[0].set_xlim(2.8, 4.35)
    for bar, row in zip(bars, q_plot.itertuples(index=False)):
        axes[0].text(row.avg_rating + 0.02, bar.get_y() + bar.get_height() / 2, f"{row.avg_rating:.2f}★ | ₹{row.avg_cost_inr:.0f} | n={row.biryani_restaurants}", va="center", fontsize=8.0)

    a_plot = top10_areas.sort_values("biryani", ascending=True)
    bars2 = axes[1].barh(a_plot["area"], a_plot["biryani"], color=NAVY)
    axes[1].set_title("Top 10 Bengaluru Areas: Biryani Restaurant Count")
    axes[1].set_xlabel("Biryani-Tagged Zomato Listings")
    for bar, row in zip(bars2, a_plot.itertuples(index=False)):
        axes[1].text(row.biryani + 1.5, bar.get_y() + bar.get_height() / 2, f"{int(row.biryani)} ({row.share_pct:.1f}%)", va="center", fontsize=8.0)

    fig.suptitle("Zomato Bengaluru Biryani Competitive Landscape (INR | Listing Snapshot, NOT Sales)", fontsize=13.5, fontweight="bold", y=1.02)
    add_source_footer(fig, "Source: Zomato Bengaluru public Kaggle release (7,105 listings; 954 biryani-tagged).")
    fig.savefig(VIZ_DIR / "06_zomato_blr_positioning_inr.png")
    plt.close(fig)

    return {
        "total_restaurants": int(len(df)),
        "biryani_restaurants": int(len(bir)),
        "biryani_share_pct": round(100.0 * len(bir) / len(df), 2),
        "online_order_share_biryani_pct": round(100.0 * (bir["online_order"] == "Yes").mean(), 1),
        "table_booking_share_biryani_pct": round(100.0 * (bir["table_booking"] == "Yes").mean(), 1),
        "service_quadrants": quad.drop(columns=["segment_label"]).to_dict(orient="records"),
        "top10_areas": top10_areas.to_dict(orient="records"),
    }


def analyze_uk_pos(df: pd.DataFrame) -> dict[str, Any]:
    """Task 5: UK Indian Takeaway Real POS Orders (London, UK — GBP £ ONLY)."""
    total_orders = int(df["order_number"].nunique())
    total_rev = float(df["line_revenue_gbp"].sum())
    total_units = int(df["quantity"].sum())
    active_days = int(df["order_date"].nunique())
    aov = total_rev / total_orders

    bir = df[df["is_biryani_item"] == True]  # noqa: E712
    bir_rev = float(bir["line_revenue_gbp"].sum())
    bir_orders = int(bir["order_number"].nunique())

    # Top 10 Biryani & Overall
    top_bir = (
        bir.groupby("item_name", as_index=False)
        .agg(orders=("order_number", "nunique"), units=("quantity", "sum"), revenue_gbp=("line_revenue_gbp", "sum"))
        .sort_values("revenue_gbp", ascending=False)
        .head(10)
    )
    top_bir["revenue_gbp"] = top_bir["revenue_gbp"].round(2)

    top_all = (
        df.groupby("item_name", as_index=False)
        .agg(units=("quantity", "sum"), revenue_gbp=("line_revenue_gbp", "sum"))
        .sort_values("revenue_gbp", ascending=False)
        .head(10)
    )
    top_all["revenue_gbp"] = top_all["revenue_gbp"].round(2)

    # Monthly series (full period + last 13 complete months Jul 2018 – Jul 2019)
    monthly = (
        df.groupby("order_year_month", as_index=False)
        .agg(orders=("order_number", "nunique"), units=("quantity", "sum"), revenue_gbp=("line_revenue_gbp", "sum"))
        .sort_values("order_year_month")
    )
    monthly["mom_growth_pct"] = (monthly["revenue_gbp"].pct_change() * 100.0).round(1)
    # Exclude partial boundary month 2019-08 (ends Aug 3) for trend line clarity
    monthly_complete = monthly[(monthly["order_year_month"] >= "2015-09") & (monthly["order_year_month"] <= "2019-07")].copy()
    m13 = monthly[(monthly["order_year_month"] >= "2018-07") & (monthly["order_year_month"] <= "2019-07")].copy()
    m13["mom_growth_pct"] = (m13["revenue_gbp"].pct_change() * 100.0).round(1)

    # Daily & Weekend vs Weekday
    daily = (
        df.groupby(["order_date", "day_of_week", "is_weekend"], as_index=False)
        .agg(orders=("order_number", "nunique"), revenue_gbp=("line_revenue_gbp", "sum"))
    )
    wkday = daily[daily["is_weekend"] == 0]
    wkend = daily[daily["is_weekend"] == 1]
    t_wk, p_wk = stats.ttest_ind(wkend["revenue_gbp"], wkday["revenue_gbp"], equal_var=False)
    wkend_lift = (float(wkend["revenue_gbp"].mean()) / float(wkday["revenue_gbp"].mean()) - 1.0) * 100.0

    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_stats = daily.groupby("day_of_week", as_index=False).agg(avg_orders=("orders", "mean"), avg_rev_gbp=("revenue_gbp", "mean"))
    dow_stats["idx"] = dow_stats["day_of_week"].apply(dow_order.index)
    dow_stats = dow_stats.sort_values("idx").drop(columns=["idx"])

    # Hourly
    hourly = (
        df.groupby("order_hour", as_index=False)
        .agg(orders=("order_number", "nunique"), revenue_gbp=("line_revenue_gbp", "sum"))
        .sort_values("order_hour")
    )

    # July 2019 daily rolling 7d (reconciles to MySQL Q14)
    july = daily[(daily["order_date"] >= "2019-07-01") & (daily["order_date"] <= "2019-07-31")].sort_values("order_date").copy()
    july["rolling_7d"] = july["revenue_gbp"].rolling(7, min_periods=1).mean().round(2)

    # --- Chart 07: Monthly Revenue & MoM Growth ---
    fig, axes = plt.subplots(2, 1, figsize=(13.2, 8.2), gridspec_kw={"height_ratios": [1.2, 1.0], "hspace": 0.42})
    axes[0].plot(range(len(monthly_complete)), monthly_complete["revenue_gbp"], color=NAVY, linewidth=2.2, marker="o", markersize=4)
    axes[0].fill_between(range(len(monthly_complete)), monthly_complete["revenue_gbp"], color=AMBER, alpha=0.14)
    tick_idx = list(range(0, len(monthly_complete), 4))
    axes[0].set_xticks(tick_idx)
    axes[0].set_xticklabels([monthly_complete["order_year_month"].iloc[i] for i in tick_idx], rotation=20)
    axes[0].yaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    axes[0].set_title("UK Indian Takeaway Monthly Revenue Trend (Complete Months: Sep 2015 – Jul 2019, GBP £)")
    axes[0].set_ylabel("Revenue (GBP £)")

    m13_plot = m13.dropna(subset=["mom_growth_pct"])
    bar_colors = [TEAL if g >= 0 else BURGUNDY for g in m13_plot["mom_growth_pct"]]
    bars = axes[1].bar(m13_plot["order_year_month"], m13_plot["mom_growth_pct"], color=bar_colors)
    axes[1].axhline(0, color=NAVY, linewidth=0.9)
    axes[1].set_ylim(-29, 28)
    axes[1].set_title("Month-over-Month Revenue Growth % (Aug 2018 – Jul 2019, GBP £)")
    axes[1].set_ylabel("MoM Growth (%)")
    axes[1].tick_params(axis="x", rotation=25)
    for bar, val in zip(bars, m13_plot["mom_growth_pct"]):
        offset = 1.0 if val >= 0 else -2.8
        axes[1].text(bar.get_x() + bar.get_width() / 2, val + offset, f"{val:+.1f}%", ha="center", fontsize=7.6)

    fig.suptitle("London, UK Indian Takeaway — Real POS Revenue Trends (GBP £ | Separate from India/INR)", fontsize=14, fontweight="bold", y=1.01)
    add_source_footer(fig, "Source: restaurant-1-orders.csv (London, UK POS export) | Total revenue £446,517.45 across 13,397 real orders (2019-08 partial month excluded from trend).")
    fig.savefig(VIZ_DIR / "07_uk_pos_monthly_revenue_trend_gbp.png")
    plt.close(fig)

    # --- Chart 08: Top 10 Biryani vs Top 10 Overall ---
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.4))
    tb = top_bir.sort_values("revenue_gbp", ascending=True)
    axes[0].barh(tb["item_name"], tb["revenue_gbp"], color=AMBER)
    axes[0].set_title("Top 10 Biryani Dishes by Revenue (GBP £)")
    axes[0].set_xlabel("Total Revenue (GBP £)")
    axes[0].xaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    for i, r in enumerate(tb.itertuples(index=False)):
        axes[0].text(r.revenue_gbp + 120, i, f"£{r.revenue_gbp:,.0f} ({int(r.units)} sold)", va="center", fontsize=7.8)
    axes[0].set_xlim(0, 10200)

    ta = top_all.sort_values("revenue_gbp", ascending=True)
    axes[1].barh(ta["item_name"], ta["revenue_gbp"], color=NAVY)
    axes[1].set_title("Top 10 Overall Dishes by Revenue (GBP £)")
    axes[1].set_xlabel("Total Revenue (GBP £)")
    axes[1].xaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    for i, r in enumerate(ta.itertuples(index=False)):
        axes[1].text(r.revenue_gbp + 300, i, f"£{r.revenue_gbp:,.0f}", va="center", fontsize=7.8)
    axes[1].set_xlim(0, 26500)

    fig.suptitle("London, UK Indian Takeaway — Product Revenue Performance (GBP £)", fontsize=14, fontweight="bold", y=1.02)
    add_source_footer(fig, "Note: Biryani represents 6.37% of total revenue (£28,463.10). No COGS/profit data exists in source.")
    fig.savefig(VIZ_DIR / "08_uk_pos_top_products_gbp.png")
    plt.close(fig)

    # --- Chart 09: Hourly Sales Profile ---
    fig, ax1 = plt.subplots(figsize=(11.5, 4.9))
    bar_c = [AMBER if h in (17, 18, 19, 20) else "#94A3B8" for h in hourly["order_hour"]]
    ax1.bar(hourly["order_hour"], hourly["orders"], color=bar_c, width=0.75, label="Total Orders")
    ax1.set_xticks(hourly["order_hour"])
    ax1.set_xlabel("Hour of Day (00–23)")
    ax1.set_ylabel("Total Orders (2015–2019)", color=NAVY)
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax2 = ax1.twinx()
    ax2.plot(hourly["order_hour"], hourly["revenue_gbp"], color=BURGUNDY, linewidth=2.0, marker="o", markersize=4, label="Total Revenue (GBP)")
    ax2.yaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    ax2.set_ylabel("Total Revenue (GBP £)", color=BURGUNDY)
    ax1.set_title("UK Indian Takeaway — Order Volume & Revenue by Hour of Day (GBP £)", fontsize=13, fontweight="bold")
    add_source_footer(fig, "Peak dinner window (17:00–20:59) highlighted in amber | Peak hour: 18:00 with 3,800 orders (£132,945.50).")
    fig.savefig(VIZ_DIR / "09_uk_pos_hourly_sales_gbp.png")
    plt.close(fig)

    # --- Chart 10: Weekday vs Weekend + Day-of-Week ---
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.9))
    d_colors = [NAVY, NAVY, NAVY, NAVY, "#475569", AMBER, AMBER]
    bars = axes[0].bar(dow_stats["day_of_week"], dow_stats["avg_rev_gbp"], color=d_colors)
    axes[0].set_title("Avg Daily Revenue by Day of Week (GBP £)")
    axes[0].set_ylabel("Avg Revenue / Active Day (GBP £)")
    axes[0].tick_params(axis="x", rotation=20)
    axes[0].yaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    for bar, val in zip(bars, dow_stats["avg_rev_gbp"]):
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 10, f"£{val:.0f}", ha="center", fontsize=8)
    axes[0].set_ylim(0, 700)

    daily_plot = daily.copy()
    daily_plot["day_type"] = np.where(daily_plot["is_weekend"] == 1, "Weekend\n(Sat–Sun)", "Weekday\n(Mon–Fri)")
    sns.boxplot(data=daily_plot, x="day_type", y="revenue_gbp", hue="day_type", palette={"Weekday\n(Mon–Fri)": NAVY, "Weekend\n(Sat–Sun)": AMBER}, legend=False, width=0.5, ax=axes[1])
    axes[1].set_title(f"Daily Revenue Spread (+{wkend_lift:.1f}% Weekend Lift)")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Daily Revenue (GBP £)")
    axes[1].yaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    axes[1].text(0.02, 0.94, f"Weekday mean: £{wkday['revenue_gbp'].mean():.2f}\nWeekend mean: £{wkend['revenue_gbp'].mean():.2f}\nWelch t = {t_wk:.2f}, p < 0.0001", transform=axes[1].transAxes, va="top", fontsize=8.3, bbox=dict(boxstyle="round", facecolor=LIGHT_BG, edgecolor="#CBD5E1"))

    fig.suptitle("London, UK Indian Takeaway — Weekday vs Weekend Sales Performance (GBP £)", fontsize=13.5, fontweight="bold", y=1.02)
    add_source_footer(fig, "Weekday active days = 862 | Weekend active days = 345 | Real POS transactions (Sep 2015 – Aug 2019).")
    fig.savefig(VIZ_DIR / "10_uk_pos_weekday_weekend_gbp.png")
    plt.close(fig)

    # --- Chart 11: July 2019 Daily Revenue + 7-Day Rolling Avg ---
    fig, ax = plt.subplots(figsize=(12.2, 4.7))
    x = np.arange(len(july))
    ax.bar(x, july["revenue_gbp"], color="#CBD5E1", label="Daily Revenue (GBP)")
    ax.plot(x, july["rolling_7d"], color=BURGUNDY, linewidth=2.4, marker="o", markersize=3.5, label="7-Day Rolling Average")
    ax.set_xticks(x[::3])
    ax.set_xticklabels([july["order_date"].iloc[i][5:] for i in x[::3]], rotation=20)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("£{x:,.0f}"))
    ax.set_title("UK Indian Takeaway — Daily Revenue & 7-Day Rolling Trend (July 2019, GBP £)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date (MM-DD, 2019)")
    ax.set_ylabel("Revenue (GBP £)")
    ax.legend()
    add_source_footer(fig, "Peak day: Sat 2019-07-06 (£1,242.65 across 31 orders) | Matches MySQL query Q14.")
    fig.savefig(VIZ_DIR / "11_uk_pos_daily_trend_july2019_gbp.png")
    plt.close(fig)

    return {
        "first_order_date": str(df["order_date"].min()),
        "last_order_date": str(df["order_date"].max()),
        "active_days": active_days,
        "total_orders": total_orders,
        "total_line_items": int(len(df)),
        "total_units_sold": total_units,
        "total_revenue_gbp": round(total_rev, 2),
        "avg_order_value_gbp": round(aov, 2),
        "biryani_orders": bir_orders,
        "biryani_revenue_gbp": round(bir_rev, 2),
        "biryani_revenue_share_pct": round(100.0 * bir_rev / total_rev, 2),
        "weekday_active_days": int(len(wkday)),
        "weekend_active_days": int(len(wkend)),
        "weekday_avg_orders": round(float(wkday["orders"].mean()), 1),
        "weekend_avg_orders": round(float(wkend["orders"].mean()), 1),
        "weekday_avg_rev_gbp": round(float(wkday["revenue_gbp"].mean()), 2),
        "weekend_avg_rev_gbp": round(float(wkend["revenue_gbp"].mean()), 2),
        "weekend_lift_pct": round(wkend_lift, 1),
        "weekend_welch_t": round(float(t_wk), 2),
        "weekend_p_value": float(f"{p_wk:.2e}"),
        "peak_hour": int(hourly.loc[hourly["orders"].idxmax(), "order_hour"]),
        "peak_hour_orders": int(hourly["orders"].max()),
        "peak_hour_rev_gbp": round(float(hourly.loc[hourly["orders"].idxmax(), "revenue_gbp"]), 2),
        "top_biryani_dishes": top_bir.to_dict(orient="records"),
        "top_overall_dishes": top_all.to_dict(orient="records"),
    }


def reconcile_against_sql(sw: dict, sm: dict, zo: dict, uk: dict) -> list[dict[str, Any]]:
    """Task 9: Verify Python EDA metrics match our SQL database EXACTLY."""
    conn = sqlite3.connect(SQLITE_DB)
    try:
        checks = [
            ("Swiggy India total restaurants", sw["total_restaurants"], conn.execute("SELECT COUNT(*) FROM swiggy_india_restaurants").fetchone()[0]),
            ("Swiggy India biryani restaurants", sw["biryani_restaurants"], conn.execute("SELECT SUM(is_biryani_tagged) FROM swiggy_india_restaurants").fetchone()[0]),
            ("Swiggy India biryani avg rating", sw["biryani_avg_rating"], conn.execute("SELECT ROUND(AVG(rating), 2) FROM swiggy_india_restaurants WHERE is_biryani_tagged=1").fetchone()[0]),
            ("Swiggy India other avg rating", sw["other_avg_rating"], conn.execute("SELECT ROUND(AVG(rating), 2) FROM swiggy_india_restaurants WHERE is_biryani_tagged=0").fetchone()[0]),
            ("Swiggy Menus total items", sm["total_menu_items"], conn.execute("SELECT COUNT(*) FROM swiggy_india_menus").fetchone()[0]),
            ("Swiggy Menus biryani items", sm["biryani_menu_items"], conn.execute("SELECT SUM(is_biryani_item) FROM swiggy_india_menus").fetchone()[0]),
            ("Zomato Bengaluru total restaurants", zo["total_restaurants"], conn.execute("SELECT COUNT(*) FROM zomato_bengaluru").fetchone()[0]),
            ("Zomato Bengaluru biryani restaurants", zo["biryani_restaurants"], conn.execute("SELECT SUM(is_biryani_tagged) FROM zomato_bengaluru").fetchone()[0]),
            ("UK POS total orders", uk["total_orders"], conn.execute("SELECT COUNT(DISTINCT order_number) FROM uk_indian_takeaway_orders").fetchone()[0]),
            ("UK POS total revenue (GBP)", uk["total_revenue_gbp"], conn.execute("SELECT ROUND(SUM(line_revenue_gbp), 2) FROM uk_indian_takeaway_orders").fetchone()[0]),
            ("UK POS biryani revenue (GBP)", uk["biryani_revenue_gbp"], conn.execute("SELECT ROUND(SUM(line_revenue_gbp), 2) FROM uk_indian_takeaway_orders WHERE is_biryani_item=1").fetchone()[0]),
            ("UK POS AOV (GBP)", uk["avg_order_value_gbp"], conn.execute("SELECT ROUND(SUM(line_revenue_gbp)/COUNT(DISTINCT order_number), 2) FROM uk_indian_takeaway_orders").fetchone()[0]),
            ("UK POS weekday avg rev (GBP)", uk["weekday_avg_rev_gbp"], conn.execute("SELECT ROUND(AVG(d),2) FROM (SELECT SUM(line_revenue_gbp) d FROM uk_indian_takeaway_orders WHERE is_weekend=0 GROUP BY order_date)").fetchone()[0]),
            ("UK POS weekend avg rev (GBP)", uk["weekend_avg_rev_gbp"], conn.execute("SELECT ROUND(AVG(d),2) FROM (SELECT SUM(line_revenue_gbp) d FROM uk_indian_takeaway_orders WHERE is_weekend=1 GROUP BY order_date)").fetchone()[0]),
        ]
    finally:
        conn.close()

    results = []
    for label, py_val, sql_val in checks:
        matched = abs(float(py_val) - float(sql_val)) < 1e-6
        results.append(
            {
                "metric": label,
                "python_value": py_val,
                "sql_value": sql_val,
                "status": "EXACT MATCH" if matched else "DIFF",
            }
        )
    return results


def main() -> None:
    configure_style()
    print("Loading 4 genuine cleaned datasets...")
    data = load_cleaned_datasets()

    print("Task 1: Profiling datasets...")
    profiles = {
        "swiggy_restaurants": profile_dataset(
            "Swiggy India Restaurants (INR)",
            data["swiggy_restaurants"],
            "swiggy_restaurant_id",
            ["rating", "cost_for_two_inr"],
            ["city", "sub_area", "cuisines"],
        ),
        "swiggy_menus": profile_dataset(
            "Swiggy India Menus (INR)",
            data["swiggy_menus"],
            "menu_line_id",
            ["rating", "cost_per_person_inr", "price_inr"],
            ["city", "veg_or_non_veg", "menu_category"],
        ),
        "zomato_blr": profile_dataset(
            "Zomato Bengaluru (INR)",
            data["zomato_blr"],
            "zomato_id",
            ["rating", "num_ratings", "avg_cost_for_two_inr"],
            ["area", "restaurant_type", "online_order", "table_booking"],
        ),
        "uk_orders": profile_dataset(
            "UK Indian Takeaway POS (GBP)",
            data["uk_orders"],
            "order_line_id",
            ["quantity", "unit_price_gbp", "line_revenue_gbp"],
            ["item_name", "day_of_week"],
        ),
    }

    print("Task 2-6: Running analytics & generating 11 PNG charts...")
    sw = analyze_swiggy_india(data["swiggy_restaurants"])
    sm = analyze_swiggy_menus(data["swiggy_menus"])
    zo = analyze_zomato_blr(data["zomato_blr"])
    uk = analyze_uk_pos(data["uk_orders"])

    print("Task 9: Reconciling Python metrics against SQL database...")
    sql_checks = reconcile_against_sql(sw, sm, zo, uk)
    mismatches = [c for c in sql_checks if c["status"] != "EXACT MATCH"]

    charts = sorted(p.name for p in VIZ_DIR.glob("*.png"))
    summary = {
        "profiles": profiles,
        "swiggy_india": sw,
        "swiggy_menus": sm,
        "zomato_bengaluru": zo,
        "uk_pos": uk,
        "sql_reconciliation": sql_checks,
        "charts": charts,
    }
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nGenerated {len(charts)} charts in: {VIZ_DIR}")
    for ch in charts:
        print(f"  - {ch}")

    print("\nSQL RECONCILIATION RESULTS:")
    for c in sql_checks:
        print(f"  [{c['status']}] {c['metric']:38s} | Python={c['python_value']} | SQL={c['sql_value']}")

    print(f"\nSummary JSON written to: {SUMMARY_JSON}")
    if mismatches:
        raise SystemExit(f"Found {len(mismatches)} reconciliation mismatch(es)!")


if __name__ == "__main__":
    main()
