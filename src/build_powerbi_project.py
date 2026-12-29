"""
build_powerbi_project.py
------------------------
BIRYANI INTELLIGENCE STUDIO — Premium Power BI Project Builder (.pbip)

Generates a sleek, dark-executive SaaS Power BI Desktop project using:
  - Custom Power BI Theme JSON (`BiryaniIntelligenceStudio.json`)
  - TMDL Semantic Model (Compatibility 1600) connected live to MySQL 8.0
    `biryani_business_analytics` (4 genuine datasets + DimDate_UK, 48 DAX measures)
  - PBIR Enhanced Report (6 pages, persistent 192px left sidebar with live
    `PageNavigation` action buttons, editorial Georgia headers, rounded #242A35
    containers, terracotta/gold/green/red palette, hourly heatmap matrix, and
    evidence-based annotation callouts).

Data integrity rules:
  - Zero synthetic data, zero fabricated KPIs, zero forced cross-source joins.
  - India INR snapshots (Pages 1-4) and London UK GBP POS orders (Pages 5-6)
    are strictly separated and clearly labeled.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import uuid
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
PBI_DIR = ROOT / "powerbi"
PROJ_NAME = "BiryaniBusinessAnalytics"
SM_DIR = PBI_DIR / f"{PROJ_NAME}.SemanticModel"
RP_DIR = PBI_DIR / f"{PROJ_NAME}.Report"
THEME_SRC = PBI_DIR / "BiryaniIntelligenceStudio.json"
LOGO_SRC = PBI_DIR / "bis_logo.svg"

# Design System Tokens
BG_CANVAS = "#151820"
BG_SIDEBAR = "#1B1F29"
BG_CARD = "#242A35"
BORDER_SUBTLE = "#323A49"
TEXT_PRIMARY = "#F4EFE6"
TEXT_MUTED = "#A6ABB5"
ACCENT_TERRA = "#D97745"
ACCENT_GOLD = "#D6AE69"
ACCENT_GREEN = "#729B82"
ACCENT_RED = "#C66E68"

VIS_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.5.0/schema.json"
PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json"


def det_guid(key: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"biryani-studio/{key}"))


def write_json(path: pathlib.Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2), encoding="utf-8")


def write_text(path: pathlib.Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def lit_str(val: str) -> dict[str, Any]:
    escaped = val.replace("'", "''")
    return {"expr": {"Literal": {"Value": f"'{escaped}'"}}}


def lit_bool(val: bool) -> dict[str, Any]:
    return {"expr": {"Literal": {"Value": "true" if val else "false"}}}


def lit_num(val: float) -> dict[str, Any]:
    return {"expr": {"Literal": {"Value": f"{val}D"}}}


def solid_color(hex_color: str) -> dict[str, Any]:
    return {"solid": {"color": lit_str(hex_color)}}


# ---------------------------------------------------------------------------
# 1. PBIP Root & Static Resources
# ---------------------------------------------------------------------------
def build_pbip_root() -> None:
    # Clean previous Report definition so stale pages/visuals never linger
    rp_def = RP_DIR / "definition"
    if rp_def.exists():
        shutil.rmtree(rp_def)

    write_json(
        PBI_DIR / f"{PROJ_NAME}.pbip",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": f"{PROJ_NAME}.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )
    write_json(
        SM_DIR / "definition.pbism",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.2",
            "settings": {},
        },
    )
    write_json(
        RP_DIR / "definition.pbir",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": f"../{PROJ_NAME}.SemanticModel"}},
        },
    )

    # Copy custom theme JSON & SVG logo into PBIR RegisteredResources
    res_dir = RP_DIR / "StaticResources" / "RegisteredResources"
    res_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(THEME_SRC, res_dir / "BiryaniIntelligenceStudio.json")
    shutil.copy2(LOGO_SRC, res_dir / "bis_logo.svg")


# ---------------------------------------------------------------------------
# 2. TMDL Semantic Model (48 Real-Data DAX Measures, 1 Genuine Relationship)
# ---------------------------------------------------------------------------
def build_tmdl_model() -> None:
    def_dir = SM_DIR / "definition"
    tbl_dir = def_dir / "tables"

    write_text(def_dir / "database.tmdl", "database\n\tcompatibilityLevel: 1600")
    write_text(
        def_dir / "model.tmdl",
        """
model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tsourceQueryCulture: en-US
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

annotation __PBI_TimeIntelligenceEnabled = 0
annotation PBI_QueryOrder = ["SwiggyIndiaRestaurants","SwiggyIndiaMenus","ZomatoBengaluru","UKTakeawayOrders"]

ref table SwiggyIndiaRestaurants
ref table SwiggyIndiaMenus
ref table ZomatoBengaluru
ref table UKTakeawayOrders
ref table DimDate_UK

ref cultureInfo en-US
""",
    )
    write_text(def_dir / "cultures" / "en-US.tmdl", "cultureInfo en-US")
    write_text(
        def_dir / "relationships.tmdl",
        f"""
relationship {det_guid('rel_dimdate_uk_orders')}
\tfromColumn: UKTakeawayOrders.order_date
\ttoColumn: DimDate_UK.Date
""",
    )

    # Table 1: SwiggyIndiaRestaurants
    write_text(
        tbl_dir / "SwiggyIndiaRestaurants.tmdl",
        f"""
/// Swiggy India nationwide restaurant listings (INR). Snapshot, NOT sales transactions.
table SwiggyIndiaRestaurants
\tlineageTag: {det_guid('tbl_sw_rest')}

\tmeasure 'Total Restaurant Listings' = COUNTROWS(SwiggyIndiaRestaurants)
\t\tformatString: #,0
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_total')}

\tmeasure 'Biryani Restaurant Listings' = CALCULATE(COUNTROWS(SwiggyIndiaRestaurants), SwiggyIndiaRestaurants[is_biryani_tagged] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_bir')}

\tmeasure 'Biryani Listing %' = DIVIDE([Biryani Restaurant Listings], [Total Restaurant Listings], 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_pct')}

\tmeasure 'Avg Rating' = AVERAGE(SwiggyIndiaRestaurants[rating])
\t\tformatString: 0.00
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_avg_rat')}

\tmeasure 'Median Rating' = MEDIAN(SwiggyIndiaRestaurants[rating])
\t\tformatString: 0.0
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_med_rat')}

\tmeasure 'Biryani Avg Rating' = CALCULATE([Avg Rating], SwiggyIndiaRestaurants[is_biryani_tagged] = TRUE())
\t\tformatString: 0.00
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_b_rat')}

\tmeasure 'Non-Biryani Avg Rating' = CALCULATE([Avg Rating], SwiggyIndiaRestaurants[is_biryani_tagged] = FALSE())
\t\tformatString: 0.00
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_nb_rat')}

\tmeasure 'Avg Cost for Two (INR)' = AVERAGE(SwiggyIndiaRestaurants[cost_for_two_inr])
\t\tformatString: ₹#,0
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_avg_cost')}

\tmeasure 'Median Cost for Two (INR)' = MEDIAN(SwiggyIndiaRestaurants[cost_for_two_inr])
\t\tformatString: ₹#,0
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_med_cost')}

\tmeasure 'Rated Listings Count' = COUNT(SwiggyIndiaRestaurants[rating])
\t\tformatString: #,0
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_rated')}

\tmeasure 'Total Cities Covered' = DISTINCTCOUNT(SwiggyIndiaRestaurants[city])
\t\tformatString: #,0
\t\tdisplayFolder: Swiggy Market KPIs
\t\tlineageTag: {det_guid('m_sw_cities')}

\tcolumn swiggy_restaurant_id
\t\tdataType: int64
\t\tisKey
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: swiggy_restaurant_id
\t\tlineageTag: {det_guid('c_sw_id')}

\tcolumn restaurant_name
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: restaurant_name
\t\tlineageTag: {det_guid('c_sw_name')}

\tcolumn city
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: city
\t\tlineageTag: {det_guid('c_sw_city')}

\tcolumn sub_area
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: sub_area
\t\tlineageTag: {det_guid('c_sw_sub')}

\tcolumn cuisines
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: cuisines
\t\tlineageTag: {det_guid('c_sw_cuis')}

\tcolumn is_biryani_tagged
\t\tdataType: boolean
\t\tsummarizeBy: none
\t\tsourceColumn: is_biryani_tagged
\t\tlineageTag: {det_guid('c_sw_bir')}

\tcolumn rating
\t\tdataType: double
\t\tformatString: 0.0
\t\tsummarizeBy: average
\t\tsourceColumn: rating
\t\tlineageTag: {det_guid('c_sw_rat')}

\tcolumn cost_for_two_inr
\t\tdataType: double
\t\tformatString: ₹#,0.00
\t\tsummarizeBy: average
\t\tsourceColumn: cost_for_two_inr
\t\tlineageTag: {det_guid('c_sw_cost')}

\tcolumn swiggy_slug
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: swiggy_slug
\t\tlineageTag: {det_guid('c_sw_slug')}

\tcolumn 'Biryani Segment' = IF(SwiggyIndiaRestaurants[is_biryani_tagged], "Biryani-Tagged", "Other Restaurants")
\t\tdataType: string
\t\tsummarizeBy: none
\t\tlineageTag: {det_guid('cc_sw_seg')}

\tcolumn 'Rating Band' =
\t\t\tSWITCH(
\t\t\t    TRUE(),
\t\t\t    ISBLANK(SwiggyIndiaRestaurants[rating]), "Unrated",
\t\t\t    SwiggyIndiaRestaurants[rating] >= 4.5, "4.5 - 5.0 (Top)",
\t\t\t    SwiggyIndiaRestaurants[rating] >= 4.0, "4.0 - 4.4 (Strong)",
\t\t\t    SwiggyIndiaRestaurants[rating] >= 3.5, "3.5 - 3.9 (Average)",
\t\t\t    "Below 3.5"
\t\t\t)
\t\tdataType: string
\t\tsummarizeBy: none
\t\tlineageTag: {det_guid('cc_sw_band')}

\tpartition SwiggyIndiaRestaurants = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = MySQL.Database("localhost:3306", "biryani_business_analytics", [ReturnSingleDatabase=true]),
\t\t\t\t    RawTable = Source{{[Schema="biryani_business_analytics", Item="swiggy_india_restaurants"]}}[Data],
\t\t\t\t    Typed = Table.TransformColumnTypes(RawTable, {{
\t\t\t\t        {{"swiggy_restaurant_id", Int64.Type}},
\t\t\t\t        {{"restaurant_name", type text}},
\t\t\t\t        {{"city", type text}},
\t\t\t\t        {{"sub_area", type text}},
\t\t\t\t        {{"cuisines", type text}},
\t\t\t\t        {{"is_biryani_tagged", type logical}},
\t\t\t\t        {{"rating", type number}},
\t\t\t\t        {{"cost_for_two_inr", type number}},
\t\t\t\t        {{"swiggy_slug", type text}}
\t\t\t\t    }})
\t\t\t\tin
\t\t\t\t    Typed
""",
    )

    # Table 2: SwiggyIndiaMenus
    write_text(
        tbl_dir / "SwiggyIndiaMenus.tmdl",
        f"""
/// Swiggy India menu items & listed prices in Bangalore & Ahmedabad (INR). NOT sales.
table SwiggyIndiaMenus
\tlineageTag: {det_guid('tbl_sw_menu')}

\tmeasure 'Total Menu Items' = COUNTROWS(SwiggyIndiaMenus)
\t\tformatString: #,0
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_total')}

\tmeasure 'Biryani Menu Items' = CALCULATE(COUNTROWS(SwiggyIndiaMenus), SwiggyIndiaMenus[is_biryani_item] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_bir')}

\tmeasure 'Avg Menu Price (INR)' = AVERAGE(SwiggyIndiaMenus[price_inr])
\t\tformatString: ₹#,0.00
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_avg')}

\tmeasure 'Median Menu Price (INR)' = MEDIAN(SwiggyIndiaMenus[price_inr])
\t\tformatString: ₹#,0.00
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_med')}

\tmeasure 'Avg Biryani Price (INR)' = CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[is_biryani_item] = TRUE())
\t\tformatString: ₹#,0.00
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_bir_avg')}

\tmeasure 'Median Biryani Price (INR)' = CALCULATE(MEDIAN(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[is_biryani_item] = TRUE())
\t\tformatString: ₹#,0.00
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_bir_med')}

\tmeasure 'Veg Menu Avg Price (INR)' = CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[veg_or_non_veg] = "Veg")
\t\tformatString: ₹#,0.00
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_veg_avg')}

\tmeasure 'Non-Veg Menu Avg Price (INR)' = CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[veg_or_non_veg] = "Non-veg")
\t\tformatString: ₹#,0.00
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_nv_avg')}

\tmeasure 'Veg Biryani Avg Price (INR)' = CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[is_biryani_item] = TRUE(), SwiggyIndiaMenus[veg_or_non_veg] = "Veg")
\t\tformatString: ₹#,0.00
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_vb_avg')}

\tmeasure 'Non-Veg Biryani Avg Price (INR)' = CALCULATE(AVERAGE(SwiggyIndiaMenus[price_inr]), SwiggyIndiaMenus[is_biryani_item] = TRUE(), SwiggyIndiaMenus[veg_or_non_veg] = "Non-veg")
\t\tformatString: ₹#,0.00
\t\tdisplayFolder: Menu Pricing KPIs
\t\tlineageTag: {det_guid('m_sm_nvb_avg')}

\tcolumn menu_line_id
\t\tdataType: int64
\t\tisKey
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: menu_line_id
\t\tlineageTag: {det_guid('c_sm_id')}

\tcolumn restaurant_no
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: restaurant_no
\t\tlineageTag: {det_guid('c_sm_rno')}

\tcolumn restaurant_name
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: restaurant_name
\t\tlineageTag: {det_guid('c_sm_rname')}

\tcolumn city
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: city
\t\tlineageTag: {det_guid('c_sm_city')}

\tcolumn address
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: address
\t\tlineageTag: {det_guid('c_sm_addr')}

\tcolumn rating
\t\tdataType: double
\t\tformatString: 0.0
\t\tsummarizeBy: average
\t\tsourceColumn: rating
\t\tlineageTag: {det_guid('c_sm_rat')}

\tcolumn cost_per_person_inr
\t\tdataType: double
\t\tformatString: ₹#,0.00
\t\tsummarizeBy: average
\t\tsourceColumn: cost_per_person_inr
\t\tlineageTag: {det_guid('c_sm_cpp')}

\tcolumn cuisine
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: cuisine
\t\tlineageTag: {det_guid('c_sm_cuis')}

\tcolumn is_biryani_restaurant
\t\tdataType: boolean
\t\tsummarizeBy: none
\t\tsourceColumn: is_biryani_restaurant
\t\tlineageTag: {det_guid('c_sm_br')}

\tcolumn menu_category
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: menu_category
\t\tlineageTag: {det_guid('c_sm_mcat')}

\tcolumn item_name
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: item_name
\t\tlineageTag: {det_guid('c_sm_item')}

\tcolumn is_biryani_item
\t\tdataType: boolean
\t\tsummarizeBy: none
\t\tsourceColumn: is_biryani_item
\t\tlineageTag: {det_guid('c_sm_bi')}

\tcolumn price_inr
\t\tdataType: double
\t\tformatString: ₹#,0.00
\t\tsummarizeBy: average
\t\tsourceColumn: price_inr
\t\tlineageTag: {det_guid('c_sm_price')}

\tcolumn veg_or_non_veg
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: veg_or_non_veg
\t\tlineageTag: {det_guid('c_sm_vnv')}

\tcolumn restaurant_link
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: restaurant_link
\t\tlineageTag: {det_guid('c_sm_link')}

\tcolumn 'Price Band' =
\t\t\tSWITCH(
\t\t\t    TRUE(),
\t\t\t    SwiggyIndiaMenus[price_inr] < 200, "Budget (< INR 200)",
\t\t\t    SwiggyIndiaMenus[price_inr] < 350, "Mid-Range (INR 200-349)",
\t\t\t    SwiggyIndiaMenus[price_inr] < 600, "Premium (INR 350-599)",
\t\t\t    "Family / Luxury (INR 600+)"
\t\t\t)
\t\tdataType: string
\t\tsummarizeBy: none
\t\tlineageTag: {det_guid('cc_sm_pb')}

\tpartition SwiggyIndiaMenus = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = MySQL.Database("localhost:3306", "biryani_business_analytics", [ReturnSingleDatabase=true]),
\t\t\t\t    RawTable = Source{{[Schema="biryani_business_analytics", Item="swiggy_india_menus"]}}[Data],
\t\t\t\t    Typed = Table.TransformColumnTypes(RawTable, {{
\t\t\t\t        {{"menu_line_id", Int64.Type}},
\t\t\t\t        {{"restaurant_no", Int64.Type}},
\t\t\t\t        {{"restaurant_name", type text}},
\t\t\t\t        {{"city", type text}},
\t\t\t\t        {{"address", type text}},
\t\t\t\t        {{"rating", type number}},
\t\t\t\t        {{"cost_per_person_inr", type number}},
\t\t\t\t        {{"cuisine", type text}},
\t\t\t\t        {{"is_biryani_restaurant", type logical}},
\t\t\t\t        {{"menu_category", type text}},
\t\t\t\t        {{"item_name", type text}},
\t\t\t\t        {{"is_biryani_item", type logical}},
\t\t\t\t        {{"price_inr", type number}},
\t\t\t\t        {{"veg_or_non_veg", type text}},
\t\t\t\t        {{"restaurant_link", type text}}
\t\t\t\t    }})
\t\t\t\tin
\t\t\t\t    Typed
""",
    )

    # Table 3: ZomatoBengaluru
    write_text(
        tbl_dir / "ZomatoBengaluru.tmdl",
        f"""
/// Zomato Bengaluru restaurant listings (INR). Snapshot, NOT sales transactions.
table ZomatoBengaluru
\tlineageTag: {det_guid('tbl_zo')}

\tmeasure 'Zomato Restaurant Listings' = COUNTROWS(ZomatoBengaluru)
\t\tformatString: #,0
\t\tdisplayFolder: Zomato BLR KPIs
\t\tlineageTag: {det_guid('m_zo_total')}

\tmeasure 'Zomato Biryani Listings' = CALCULATE(COUNTROWS(ZomatoBengaluru), ZomatoBengaluru[is_biryani_tagged] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: Zomato BLR KPIs
\t\tlineageTag: {det_guid('m_zo_bir')}

\tmeasure 'Zomato Biryani %' = DIVIDE([Zomato Biryani Listings], [Zomato Restaurant Listings], 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: Zomato BLR KPIs
\t\tlineageTag: {det_guid('m_zo_pct')}

\tmeasure 'Zomato Avg Rating' = AVERAGE(ZomatoBengaluru[rating])
\t\tformatString: 0.00
\t\tdisplayFolder: Zomato BLR KPIs
\t\tlineageTag: {det_guid('m_zo_rat')}

\tmeasure 'Zomato Avg Cost for Two (INR)' = AVERAGE(ZomatoBengaluru[avg_cost_for_two_inr])
\t\tformatString: ₹#,0
\t\tdisplayFolder: Zomato BLR KPIs
\t\tlineageTag: {det_guid('m_zo_cost')}

\tmeasure 'Online Ordering Availability %' = DIVIDE(CALCULATE(COUNTROWS(ZomatoBengaluru), ZomatoBengaluru[online_order] = "Yes"), [Zomato Restaurant Listings], 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: Zomato BLR KPIs
\t\tlineageTag: {det_guid('m_zo_online')}

\tmeasure 'Table Booking Availability %' = DIVIDE(CALCULATE(COUNTROWS(ZomatoBengaluru), ZomatoBengaluru[table_booking] = "Yes"), [Zomato Restaurant Listings], 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: Zomato BLR KPIs
\t\tlineageTag: {det_guid('m_zo_table')}

\tcolumn zomato_id
\t\tdataType: int64
\t\tisKey
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: zomato_id
\t\tlineageTag: {det_guid('c_zo_id')}

\tcolumn restaurant_name
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: restaurant_name
\t\tlineageTag: {det_guid('c_zo_name')}

\tcolumn restaurant_type
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: restaurant_type
\t\tlineageTag: {det_guid('c_zo_type')}

\tcolumn rating
\t\tdataType: double
\t\tformatString: 0.0
\t\tsummarizeBy: average
\t\tsourceColumn: rating
\t\tlineageTag: {det_guid('c_zo_rat')}

\tcolumn num_ratings
\t\tdataType: int64
\t\tformatString: #,0
\t\tsummarizeBy: sum
\t\tsourceColumn: num_ratings
\t\tlineageTag: {det_guid('c_zo_nrat')}

\tcolumn avg_cost_for_two_inr
\t\tdataType: double
\t\tformatString: ₹#,0.00
\t\tsummarizeBy: average
\t\tsourceColumn: avg_cost_for_two_inr
\t\tlineageTag: {det_guid('c_zo_cost')}

\tcolumn online_order
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: online_order
\t\tlineageTag: {det_guid('c_zo_on')}

\tcolumn table_booking
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: table_booking
\t\tlineageTag: {det_guid('c_zo_tb')}

\tcolumn cuisines
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: cuisines
\t\tlineageTag: {det_guid('c_zo_cuis')}

\tcolumn area
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: area
\t\tlineageTag: {det_guid('c_zo_area')}

\tcolumn local_address
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: local_address
\t\tlineageTag: {det_guid('c_zo_addr')}

\tcolumn is_biryani_tagged
\t\tdataType: boolean
\t\tsummarizeBy: none
\t\tsourceColumn: is_biryani_tagged
\t\tlineageTag: {det_guid('c_zo_bir')}

\tcolumn 'Service Model' = "Online: " & ZomatoBengaluru[online_order] & " | Booking: " & ZomatoBengaluru[table_booking]
\t\tdataType: string
\t\tsummarizeBy: none
\t\tlineageTag: {det_guid('cc_zo_sm')}

\tpartition ZomatoBengaluru = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = MySQL.Database("localhost:3306", "biryani_business_analytics", [ReturnSingleDatabase=true]),
\t\t\t\t    RawTable = Source{{[Schema="biryani_business_analytics", Item="zomato_bengaluru"]}}[Data],
\t\t\t\t    Typed = Table.TransformColumnTypes(RawTable, {{
\t\t\t\t        {{"zomato_id", Int64.Type}},
\t\t\t\t        {{"restaurant_name", type text}},
\t\t\t\t        {{"restaurant_type", type text}},
\t\t\t\t        {{"rating", type number}},
\t\t\t\t        {{"num_ratings", Int64.Type}},
\t\t\t\t        {{"avg_cost_for_two_inr", type number}},
\t\t\t\t        {{"online_order", type text}},
\t\t\t\t        {{"table_booking", type text}},
\t\t\t\t        {{"cuisines", type text}},
\t\t\t\t        {{"area", type text}},
\t\t\t\t        {{"local_address", type text}},
\t\t\t\t        {{"is_biryani_tagged", type logical}}
\t\t\t\t    }})
\t\t\t\tin
\t\t\t\t    Typed
""",
    )

    # Table 4: UKTakeawayOrders (adds Biryani Protein category & extra real KPIs)
    write_text(
        tbl_dir / "UKTakeawayOrders.tmdl",
        f"""
/// Independent London, UK Indian takeaway POS orders (GBP). Do NOT mix with India/INR datasets.
table UKTakeawayOrders
\tlineageTag: {det_guid('tbl_uk')}

\tmeasure 'UK Total Revenue (GBP)' = SUM(UKTakeawayOrders[line_revenue_gbp])
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK POS KPIs
\t\tlineageTag: {det_guid('m_uk_rev')}

\tmeasure 'UK Total Orders' = DISTINCTCOUNT(UKTakeawayOrders[order_number])
\t\tformatString: #,0
\t\tdisplayFolder: UK POS KPIs
\t\tlineageTag: {det_guid('m_uk_ord')}

\tmeasure 'UK Total Line Items' = COUNTROWS(UKTakeawayOrders)
\t\tformatString: #,0
\t\tdisplayFolder: UK POS KPIs
\t\tlineageTag: {det_guid('m_uk_lines')}

\tmeasure 'UK Units Sold' = SUM(UKTakeawayOrders[quantity])
\t\tformatString: #,0
\t\tdisplayFolder: UK POS KPIs
\t\tlineageTag: {det_guid('m_uk_units')}

\tmeasure 'UK Average Order Value (GBP)' = DIVIDE([UK Total Revenue (GBP)], [UK Total Orders], 0)
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK POS KPIs
\t\tlineageTag: {det_guid('m_uk_aov')}

\tmeasure 'UK Biryani Revenue (GBP)' = CALCULATE([UK Total Revenue (GBP)], UKTakeawayOrders[is_biryani_item] = TRUE())
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK Biryani KPIs
\t\tlineageTag: {det_guid('m_uk_brev')}

\tmeasure 'UK Biryani Revenue Share %' = DIVIDE([UK Biryani Revenue (GBP)], [UK Total Revenue (GBP)], 0)
\t\tformatString: 0.00%
\t\tdisplayFolder: UK Biryani KPIs
\t\tlineageTag: {det_guid('m_uk_bshare')}

\tmeasure 'UK Biryani Orders' = CALCULATE(DISTINCTCOUNT(UKTakeawayOrders[order_number]), UKTakeawayOrders[is_biryani_item] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: UK Biryani KPIs
\t\tlineageTag: {det_guid('m_uk_bord')}

\tmeasure 'UK Biryani Units Sold' = CALCULATE([UK Units Sold], UKTakeawayOrders[is_biryani_item] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: UK Biryani KPIs
\t\tlineageTag: {det_guid('m_uk_bunits')}

\tmeasure 'UK Biryani Avg Unit Price (GBP)' = CALCULATE(AVERAGE(UKTakeawayOrders[unit_price_gbp]), UKTakeawayOrders[is_biryani_item] = TRUE())
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK Biryani KPIs
\t\tlineageTag: {det_guid('m_uk_bprice')}

\tmeasure 'UK Active Days' = DISTINCTCOUNT(UKTakeawayOrders[order_date])
\t\tformatString: #,0
\t\tdisplayFolder: UK POS KPIs
\t\tlineageTag: {det_guid('m_uk_days')}

\tmeasure 'UK Daily Revenue (GBP)' = DIVIDE([UK Total Revenue (GBP)], [UK Active Days], 0)
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK POS KPIs
\t\tlineageTag: {det_guid('m_uk_drev')}

\tmeasure 'UK Weekend Revenue (GBP)' = CALCULATE([UK Total Revenue (GBP)], UKTakeawayOrders[is_weekend] = TRUE())
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK Time KPIs
\t\tlineageTag: {det_guid('m_uk_wkend')}

\tmeasure 'UK Weekday Revenue (GBP)' = CALCULATE([UK Total Revenue (GBP)], UKTakeawayOrders[is_weekend] = FALSE())
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK Time KPIs
\t\tlineageTag: {det_guid('m_uk_wkday')}

\tmeasure 'UK Weekend Avg Daily Revenue (GBP)' = CALCULATE([UK Daily Revenue (GBP)], UKTakeawayOrders[is_weekend] = TRUE())
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK Time KPIs
\t\tlineageTag: {det_guid('m_uk_wkend_avg')}

\tmeasure 'UK Weekday Avg Daily Revenue (GBP)' = CALCULATE([UK Daily Revenue (GBP)], UKTakeawayOrders[is_weekend] = FALSE())
\t\tformatString: £#,0.00
\t\tdisplayFolder: UK Time KPIs
\t\tlineageTag: {det_guid('m_uk_wkday_avg')}

\tmeasure 'UK Weekend Lift %' = DIVIDE([UK Weekend Avg Daily Revenue (GBP)] - [UK Weekday Avg Daily Revenue (GBP)], [UK Weekday Avg Daily Revenue (GBP)], 0)
\t\tformatString: +0.0%;-0.0%;0.0%
\t\tdisplayFolder: UK Time KPIs
\t\tlineageTag: {det_guid('m_uk_lift')}

\tmeasure 'UK Peak Ordering Hour' =
\t\t\tVAR HourTbl = SUMMARIZE(UKTakeawayOrders, UKTakeawayOrders[order_hour], "@Orders", [UK Total Orders])
\t\t\tVAR TopHour = TOPN(1, HourTbl, [@Orders], DESC)
\t\t\tRETURN MAXX(TopHour, UKTakeawayOrders[order_hour])
\t\tformatString: 00\\:00
\t\tdisplayFolder: UK Time KPIs
\t\tlineageTag: {det_guid('m_uk_peak_hr')}

\tmeasure 'UK Revenue MoM Growth %' =
\t\t\tVAR PrevRev = CALCULATE([UK Total Revenue (GBP)], DATEADD(DimDate_UK[Date], -1, MONTH))
\t\t\tRETURN DIVIDE([UK Total Revenue (GBP)] - PrevRev, PrevRev, BLANK())
\t\tformatString: +0.0%;-0.0%;0.0%
\t\tdisplayFolder: UK Time KPIs
\t\tlineageTag: {det_guid('m_uk_mom')}

\tcolumn order_line_id
\t\tdataType: int64
\t\tisKey
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: order_line_id
\t\tlineageTag: {det_guid('c_uk_id')}

\tcolumn order_number
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: order_number
\t\tlineageTag: {det_guid('c_uk_ord')}

\tcolumn order_datetime
\t\tdataType: dateTime
\t\tformatString: yyyy-mm-dd hh:mm
\t\tsummarizeBy: none
\t\tsourceColumn: order_datetime
\t\tlineageTag: {det_guid('c_uk_dt')}

\tcolumn order_date
\t\tdataType: dateTime
\t\tformatString: yyyy-mm-dd
\t\tsummarizeBy: none
\t\tsourceColumn: order_date
\t\tlineageTag: {det_guid('c_uk_d')}

\tcolumn order_year_month
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: order_year_month
\t\tlineageTag: {det_guid('c_uk_ym')}

\tcolumn day_of_week
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: day_of_week
\t\tlineageTag: {det_guid('c_uk_dow')}

\tcolumn is_weekend
\t\tdataType: boolean
\t\tsummarizeBy: none
\t\tsourceColumn: is_weekend
\t\tlineageTag: {det_guid('c_uk_wk')}

\tcolumn order_hour
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: order_hour
\t\tlineageTag: {det_guid('c_uk_hr')}

\tcolumn item_name
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: item_name
\t\tlineageTag: {det_guid('c_uk_item')}

\tcolumn is_biryani_item
\t\tdataType: boolean
\t\tsummarizeBy: none
\t\tsourceColumn: is_biryani_item
\t\tlineageTag: {det_guid('c_uk_bir')}

\tcolumn 'Biryani Protein' =
\t\t\tSWITCH(
\t\t\t    TRUE(),
\t\t\t    NOT(UKTakeawayOrders[is_biryani_item]), "Non-Biryani Dish",
\t\t\t    CONTAINSSTRING(UKTakeawayOrders[item_name], "Chicken"), "Chicken",
\t\t\t    CONTAINSSTRING(UKTakeawayOrders[item_name], "Lamb"), "Lamb",
\t\t\t    CONTAINSSTRING(UKTakeawayOrders[item_name], "Prawn") || CONTAINSSTRING(UKTakeawayOrders[item_name], "Fish"), "Seafood",
\t\t\t    CONTAINSSTRING(UKTakeawayOrders[item_name], "Vegetable"), "Vegetable",
\t\t\t    "Other Biryani"
\t\t\t)
\t\tdataType: string
\t\tsummarizeBy: none
\t\tlineageTag: {det_guid('cc_uk_prot')}

\tcolumn quantity
\t\tdataType: int64
\t\tformatString: #,0
\t\tsummarizeBy: sum
\t\tsourceColumn: quantity
\t\tlineageTag: {det_guid('c_uk_qty')}

\tcolumn unit_price_gbp
\t\tdataType: double
\t\tformatString: £#,0.00
\t\tsummarizeBy: average
\t\tsourceColumn: unit_price_gbp
\t\tlineageTag: {det_guid('c_uk_up')}

\tcolumn line_revenue_gbp
\t\tdataType: double
\t\tformatString: £#,0.00
\t\tsummarizeBy: sum
\t\tsourceColumn: line_revenue_gbp
\t\tlineageTag: {det_guid('c_uk_rev')}

\tcolumn reported_order_line_count
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: reported_order_line_count
\t\tlineageTag: {det_guid('c_uk_rc')}

\tpartition UKTakeawayOrders = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = MySQL.Database("localhost:3306", "biryani_business_analytics", [ReturnSingleDatabase=true]),
\t\t\t\t    RawTable = Source{{[Schema="biryani_business_analytics", Item="uk_indian_takeaway_orders"]}}[Data],
\t\t\t\t    Typed = Table.TransformColumnTypes(RawTable, {{
\t\t\t\t        {{"order_line_id", Int64.Type}},
\t\t\t\t        {{"order_number", Int64.Type}},
\t\t\t\t        {{"order_datetime", type datetime}},
\t\t\t\t        {{"order_date", type date}},
\t\t\t\t        {{"order_year_month", type text}},
\t\t\t\t        {{"day_of_week", type text}},
\t\t\t\t        {{"is_weekend", type logical}},
\t\t\t\t        {{"order_hour", Int64.Type}},
\t\t\t\t        {{"item_name", type text}},
\t\t\t\t        {{"is_biryani_item", type logical}},
\t\t\t\t        {{"quantity", Int64.Type}},
\t\t\t\t        {{"unit_price_gbp", type number}},
\t\t\t\t        {{"line_revenue_gbp", type number}},
\t\t\t\t        {{"reported_order_line_count", Int64.Type}}
\t\t\t\t    }})
\t\t\t\tin
\t\t\t\t    Typed
""",
    )

    # Table 5: DimDate_UK
    write_text(
        tbl_dir / "DimDate_UK.tmdl",
        f"""
/// Dedicated Date dimension strictly for UKTakeawayOrders (2015-09-01 to 2019-08-03).
table DimDate_UK
\tlineageTag: {det_guid('tbl_dimdate_uk')}
\tdataCategory: Time

\tcolumn Date
\t\tdataType: dateTime
\t\tisKey
\t\tformatString: yyyy-mm-dd
\t\tsummarizeBy: none
\t\tsourceColumn: [Date]
\t\tlineageTag: {det_guid('c_dd_date')}

\tcolumn Year
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: [Year]
\t\tlineageTag: {det_guid('c_dd_year')}

\tcolumn Quarter
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: [Quarter]
\t\tlineageTag: {det_guid('c_dd_q')}

\tcolumn MonthNumber
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: [MonthNumber]
\t\tlineageTag: {det_guid('c_dd_mn')}

\tcolumn MonthName
\t\tdataType: string
\t\tsortByColumn: MonthNumber
\t\tsummarizeBy: none
\t\tsourceColumn: [MonthName]
\t\tlineageTag: {det_guid('c_dd_mname')}

\tcolumn YearMonth
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: [YearMonth]
\t\tlineageTag: {det_guid('c_dd_ym')}

\tcolumn DayOfWeek
\t\tdataType: string
\t\tsortByColumn: DayOfWeekNumber
\t\tsummarizeBy: none
\t\tsourceColumn: [DayOfWeek]
\t\tlineageTag: {det_guid('c_dd_dow')}

\tcolumn DayOfWeekNumber
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: [DayOfWeekNumber]
\t\tlineageTag: {det_guid('c_dd_down')}

\tcolumn DayType
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: [DayType]
\t\tlineageTag: {det_guid('c_dd_dt')}

\thierarchy 'UK Date Hierarchy'
\t\tlineageTag: {det_guid('h_dd_uk')}

\t\tlevel Year
\t\t\tlineageTag: {det_guid('hl_dd_y')}
\t\t\tcolumn: Year

\t\tlevel Quarter
\t\t\tlineageTag: {det_guid('hl_dd_q')}
\t\t\tcolumn: Quarter

\t\tlevel Month
\t\t\tlineageTag: {det_guid('hl_dd_m')}
\t\t\tcolumn: MonthName

\t\tlevel Date
\t\t\tlineageTag: {det_guid('hl_dd_d')}
\t\t\tcolumn: Date

\tpartition DimDate_UK = calculated
\t\tmode: import
\t\tsource =
\t\t\t\tADDCOLUMNS(
\t\t\t\t    CALENDAR(DATE(2015, 9, 1), DATE(2019, 8, 3)),
\t\t\t\t    "Year", YEAR([Date]),
\t\t\t\t    "Quarter", "Q" & QUARTER([Date]),
\t\t\t\t    "MonthNumber", MONTH([Date]),
\t\t\t\t    "MonthName", FORMAT([Date], "MMM"),
\t\t\t\t    "YearMonth", FORMAT([Date], "yyyy-mm"),
\t\t\t\t    "DayOfWeek", FORMAT([Date], "dddd"),
\t\t\t\t    "DayOfWeekNumber", WEEKDAY([Date], 2),
\t\t\t\t    "DayType", IF(WEEKDAY([Date], 2) >= 6, "Weekend", "Weekday")
\t\t\t\t)
""",
    )


# ---------------------------------------------------------------------------
# 3. Luxury Dark SaaS PBIR Visual Builders
# ---------------------------------------------------------------------------
def col_expr(entity: str, prop: str) -> dict[str, Any]:
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def meas_expr(entity: str, prop: str) -> dict[str, Any]:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def pos(x: float, y: float, w: float, h: float, z: int = 100) -> dict[str, Any]:
    return {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z}


def card_container(title: str, subtitle: str | None = None, bg: str = BG_CARD, border: str = BORDER_SUBTLE, radius: float = 10) -> dict[str, Any]:
    objs: dict[str, Any] = {
        "background": [{"properties": {"show": lit_bool(True), "color": solid_color(bg), "transparency": lit_num(0)}}],
        "border": [{"properties": {"show": lit_bool(True), "color": solid_color(border), "radius": lit_num(radius)}}],
        "title": [
            {
                "properties": {
                    "show": lit_bool(True),
                    "text": lit_str(title),
                    "fontSize": lit_num(10.5),
                    "fontFamily": lit_str("Segoe UI Semibold"),
                    "fontColor": solid_color(TEXT_PRIMARY),
                }
            }
        ],
    }
    if subtitle:
        objs["subTitle"] = [
            {
                "properties": {
                    "show": lit_bool(True),
                    "text": lit_str(subtitle),
                    "fontSize": lit_num(8.0),
                    "fontFamily": lit_str("Segoe UI"),
                    "fontColor": solid_color(TEXT_MUTED),
                }
            }
        ]
    return objs


def rect_panel(name: str, x: float, y: float, w: float, h: float, bg: str, border: str | None = None, radius: float = 0, z: int = 10) -> dict[str, Any]:
    return {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(x, y, w, h, z),
        "visual": {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": "", "textStyle": {"fontSize": "1px"}}]}]}}]},
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit_bool(True), "color": solid_color(bg), "transparency": lit_num(0)}}],
                "border": [{"properties": {"show": lit_bool(border is not None), **({"color": solid_color(border), "radius": lit_num(radius)} if border else {})}}],
            },
        },
    }


def rich_text(name: str, x: float, y: float, w: float, h: float, text: str, font_size: int = 12, color: str = TEXT_PRIMARY, bg: str = BG_CANVAS, font_family: str = "Segoe UI", bold: bool = False, border: str | None = None, radius: float = 0, z: int = 50) -> dict[str, Any]:
    return {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(x, y, w, h, z),
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": text,
                                            "textStyle": {
                                                "fontFamily": font_family,
                                                "fontWeight": "bold" if bold else "normal",
                                                "fontSize": f"{font_size}px",
                                                "color": color,
                                            },
                                        }
                                    ]
                                }
                            ]
                        }
                    }
                ]
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit_bool(bg != "transparent"), **({"color": solid_color(bg)} if bg != "transparent" else {})}}],
                "border": [{"properties": {"show": lit_bool(border is not None), **({"color": solid_color(border), "radius": lit_num(radius)} if border else {})}}],
            },
        },
    }


def nav_button(name: str, target_page: str, label: str, y: float, active: bool, z: int = 80) -> dict[str, Any]:
    fill = BG_CARD if active else BG_SIDEBAR
    txt_col = TEXT_PRIMARY if active else TEXT_MUTED
    border_col = ACCENT_TERRA if active else BG_SIDEBAR
    return {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(12, y, 168, 36, z),
        "visual": {
            "visualType": "actionButton",
            "objects": {
                "icon": [{"properties": {"shapeType": lit_str("blank")}}],
                "text": [
                    {
                        "properties": {
                            "show": lit_bool(True),
                            "text": lit_str(label),
                            "fontColor": solid_color(txt_col),
                            "fontFamily": lit_str("Segoe UI Semibold" if active else "Segoe UI"),
                            "fontSize": lit_num(9.2),
                            "horizontalAlignment": lit_str("left"),
                            "leftMargin": lit_num(10),
                        }
                    }
                ],
                "fill": [{"properties": {"show": lit_bool(True), "fillColor": solid_color(fill), "transparency": lit_num(0)}}],
                "outline": [{"properties": {"show": lit_bool(active), "lineColor": solid_color(border_col), "weight": lit_num(1)}}],
            },
            "visualContainerObjects": {
                "visualLink": [
                    {
                        "properties": {
                            "show": lit_bool(True),
                            "type": lit_str("PageNavigation"),
                            "navigationSection": lit_str(target_page),
                        }
                    }
                ],
                "background": [{"properties": {"show": lit_bool(False)}}],
                "border": [{"properties": {"show": lit_bool(False)}}],
            },
        },
    }


def kpi_card(name: str, x: float, y: float, w: float, h: float, entity: str, measure: str, label: str, sub: str, accent: str = ACCENT_TERRA, z: int = 200) -> list[dict[str, Any]]:
    """Returns a sleek card visual + crisp top accent bar."""
    card = {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(x, y, w, h, z),
        "visual": {
            "visualType": "card",
            "query": {
                "queryState": {
                    "Values": {
                        "projections": [{"field": meas_expr(entity, measure), "queryRef": f"{entity}.{measure}", "active": True}]
                    }
                }
            },
            "objects": {
                "labels": [{"properties": {"color": solid_color(TEXT_PRIMARY), "fontSize": lit_num(20), "fontFamily": lit_str("Segoe UI Semibold")}}],
                "categoryLabels": [{"properties": {"show": lit_bool(False)}}],
            },
            "visualContainerObjects": card_container(label, sub, BG_CARD, BORDER_SUBTLE, 10),
        },
    }
    stripe = rect_panel(f"{name}_ac", x + 12, y, w - 24, 3, accent, None, 0, z + 5)
    return [card, stripe]


def chart_visual(name: str, vtype: str, x: float, y: float, w: float, h: float, title: str, subtitle: str, cat_e: str, cat_c: str, vals: list[tuple[str, str]], sort_desc: bool = True, z: int = 200) -> dict[str, Any]:
    sort_def = {}
    if sort_desc and vals:
        sort_def = {"sortDefinition": {"sort": [{"field": meas_expr(vals[0][0], vals[0][1]), "direction": "Descending"}], "isDefaultSort": True}}
    return {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(x, y, w, h, z),
        "visual": {
            "visualType": vtype,
            "query": {
                "queryState": {
                    "Category": {"projections": [{"field": col_expr(cat_e, cat_c), "queryRef": f"{cat_e}.{cat_c}", "active": True}]},
                    "Y": {"projections": [{"field": meas_expr(e, m), "queryRef": f"{e}.{m}"} for e, m in vals]},
                },
                **sort_def,
            },
            "visualContainerObjects": card_container(title, subtitle),
        },
    }


def donut_visual(name: str, x: float, y: float, w: float, h: float, title: str, subtitle: str, cat_e: str, cat_c: str, val_e: str, val_m: str, z: int = 200) -> dict[str, Any]:
    return {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(x, y, w, h, z),
        "visual": {
            "visualType": "donutChart",
            "query": {
                "queryState": {
                    "Category": {"projections": [{"field": col_expr(cat_e, cat_c), "queryRef": f"{cat_e}.{cat_c}", "active": True}]},
                    "Y": {"projections": [{"field": meas_expr(val_e, val_m), "queryRef": f"{val_e}.{val_m}"}]},
                }
            },
            "visualContainerObjects": card_container(title, subtitle),
        },
    }


def table_visual(name: str, x: float, y: float, w: float, h: float, title: str, subtitle: str, cols: list[tuple[str, str, str]], z: int = 200) -> dict[str, Any]:
    return {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(x, y, w, h, z),
        "visual": {
            "visualType": "tableEx",
            "query": {
                "queryState": {
                    "Values": {
                        "projections": [
                            {"field": (col_expr(e, p) if k == "col" else meas_expr(e, p)), "queryRef": f"{e}.{p}"}
                            for k, e, p in cols
                        ]
                    }
                }
            },
            "visualContainerObjects": card_container(title, subtitle),
        },
    }


def matrix_heatmap(name: str, x: float, y: float, w: float, h: float, title: str, subtitle: str, row_e: str, row_c: str, col_e: str, col_c: str, val_e: str, val_m: str, z: int = 200) -> dict[str, Any]:
    """Native Power BI Matrix visual structured as an Hourly x Day-of-Week Revenue Heatmap."""
    return {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(x, y, w, h, z),
        "visual": {
            "visualType": "pivotTable",
            "query": {
                "queryState": {
                    "Rows": {"projections": [{"field": col_expr(row_e, row_c), "queryRef": f"{row_e}.{row_c}", "active": True}]},
                    "Columns": {"projections": [{"field": col_expr(col_e, col_c), "queryRef": f"{col_e}.{col_c}", "active": True}]},
                    "Values": {"projections": [{"field": meas_expr(val_e, val_m), "queryRef": f"{val_e}.{val_m}"}]},
                }
            },
            "visualContainerObjects": card_container(title, subtitle),
        },
    }


def slicer_dropdown(name: str, x: float, y: float, w: float, h: float, title: str, entity: str, col: str, z: int = 240) -> dict[str, Any]:
    return {
        "$schema": VIS_SCHEMA,
        "name": name,
        "position": pos(x, y, w, h, z),
        "visual": {
            "visualType": "slicer",
            "query": {
                "queryState": {
                    "Values": {"projections": [{"field": col_expr(entity, col), "queryRef": f"{entity}.{col}", "active": True}]}
                }
            },
            "objects": {
                "data": [{"properties": {"mode": lit_str("Dropdown")}}],
                "header": [{"properties": {"show": lit_bool(False)}}],
            },
            "visualContainerObjects": card_container(title, None, BG_CARD, BORDER_SUBTLE, 8),
        },
    }


def build_sidebar(active_id: str, nav_items: list[tuple[str, str]], scope_label: str, scope_color: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = [
        rect_panel(f"{active_id}_rail", 0, 0, 192, 720, BG_SIDEBAR, None, 0, 5),
        rect_panel(f"{active_id}_rail_line", 191, 0, 1, 720, "#2A3140", None, 0, 6),
        rect_panel(f"{active_id}_brand_bar", 16, 20, 4, 34, ACCENT_TERRA, None, 0, 20),
        rich_text(f"{active_id}_brand1", 26, 16, 155, 24, "BIRYANI", 16, TEXT_PRIMARY, "transparent", "Georgia", True, None, 0, 25),
        rich_text(f"{active_id}_brand2", 26, 39, 158, 18, "INTELLIGENCE STUDIO", 8, ACCENT_GOLD, "transparent", "Segoe UI", True, None, 0, 25),
        rich_text(f"{active_id}_nav_lbl", 18, 80, 155, 18, "WORKSPACE PAGES", 8, "#6F7685", "transparent", "Segoe UI", True, None, 0, 25),
    ]
    y = 104
    for pid, label in nav_items:
        is_act = pid == active_id
        items.append(nav_button(f"{active_id}_nav_{pid}", pid, label, y, is_act, 60))
        if is_act:
            items.append(rect_panel(f"{active_id}_actdot", 12, y + 6, 3, 24, ACCENT_TERRA, None, 0, 70))
        y += 44

    # Scope & Integrity Badge at bottom of sidebar
    items.extend(
        [
            rect_panel(f"{active_id}_badge_bg", 14, 618, 164, 82, BG_CARD, scope_color, 8, 25),
            rich_text(f"{active_id}_badge_t", 24, 628, 144, 18, scope_label, 9, scope_color, "transparent", "Segoe UI", True, None, 0, 35),
            rich_text(f"{active_id}_badge_s", 24, 648, 144, 44, "100% genuine public data.\nINR & GBP strictly isolated.\nNo fabricated profit/stock.", 8, TEXT_MUTED, "transparent", "Segoe UI", False, None, 0, 35),
        ]
    )
    return items


def build_pbir_report() -> None:
    def_dir = RP_DIR / "definition"
    pages_dir = def_dir / "pages"

    write_json(
        def_dir / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )

    write_json(
        def_dir / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.1.0/schema.json",
            "themeCollection": {
                "baseTheme": {
                    "name": "CY24SU10",
                    "type": "SharedResources",
                    "reportVersionAtImport": {"visual": "2.5.0", "report": "3.1.0", "page": "2.0.0"},
                },
                "customTheme": {
                    "name": "BiryaniIntelligenceStudio.json",
                    "type": "RegisteredResources",
                    "reportVersionAtImport": {"visual": "2.5.0", "report": "3.1.0", "page": "2.0.0"},
                },
            },
            "resourcePackages": [
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [
                        {"name": "BiryaniIntelligenceStudio.json", "path": "BiryaniIntelligenceStudio.json", "type": "CustomTheme"},
                        {"name": "bis_logo.svg", "path": "bis_logo.svg", "type": "Image"},
                    ],
                }
            ],
            "settings": {
                "useStylableVisualContainerHeader": True,
                "exportDataMode": "AllowSummarized",
                "defaultDrillFilterOtherVisuals": True,
            },
        },
    )

    nav_items = [
        ("p1_india_overview", "01   India Market Overview"),
        ("p2_city_intelligence", "02   City Intelligence"),
        ("p3_menu_pricing", "03   Menu Price Intelligence"),
        ("p4_competitive_intel", "04   Competitive Intelligence"),
        ("p5_uk_sales_command", "05   UK Sales Command"),
        ("p6_uk_biryani_products", "06   Biryani Product Intel"),
    ]

    # Build 6 pages — content canvas sits at x=208..1264 (width 1056px)
    pages_data: list[tuple[str, str, str, str, str, str, str, list[dict[str, Any]]]] = [
        (
            "p1_india_overview",
            "1. India Market Overview",
            "India Restaurant Market Overview",
            "Swiggy India nationwide public listing snapshot across 554 cities  ·  INR ₹  ·  Listings are NOT sales transactions",
            "INDIA  ·  INR ₹",
            ACCENT_TERRA,
            "KEY FINDING: Biryani-tagged listings represent 15.5% of Swiggy India (24,830 of 160,621) yet average lower ratings (3.77 vs 3.93) at a higher cost for two (₹309 vs ₹281). 52.0% remain unrated.",
            [
                slicer_dropdown("p1_s1", 1044, 18, 220, 52, "Filter by City", "SwiggyIndiaRestaurants", "city"),
                *kpi_card("p1_k1", 208, 86, 252, 86, "SwiggyIndiaRestaurants", "Total Restaurant Listings", "TOTAL LISTINGS", "Unique Swiggy India restaurants", ACCENT_TERRA),
                *kpi_card("p1_k2", 476, 86, 252, 86, "SwiggyIndiaRestaurants", "Biryani Restaurant Listings", "BIRYANI LISTINGS", "Tagged in name or cuisines", ACCENT_GOLD),
                *kpi_card("p1_k3", 744, 86, 252, 86, "SwiggyIndiaRestaurants", "Biryani Listing %", "BIRYANI MARKET SHARE", "Share of total city/India pool", ACCENT_GREEN),
                *kpi_card("p1_k4", 1012, 86, 252, 86, "SwiggyIndiaRestaurants", "Avg Rating", "AVG RATING (RATED)", "64,884 rated · 95,737 unrated", ACCENT_RED),
                chart_visual("p1_c1", "clusteredBarChart", 208, 188, 616, 258, "Top Cities: Total vs Biryani Listings", "Unique Swiggy listings in INR ₹ snapshot", "SwiggyIndiaRestaurants", "city", [("SwiggyIndiaRestaurants", "Total Restaurant Listings"), ("SwiggyIndiaRestaurants", "Biryani Restaurant Listings")]),
                donut_visual("p1_c2", 840, 188, 424, 258, "Biryani vs Non-Biryani Share", "Nationwide listing composition", "SwiggyIndiaRestaurants", "Biryani Segment", "SwiggyIndiaRestaurants", "Total Restaurant Listings"),
                chart_visual("p1_c3", "clusteredColumnChart", 208, 462, 504, 198, "Biryani Rating Tier Distribution", "52.0% of Biryani listings are unrated", "SwiggyIndiaRestaurants", "Rating Band", [("SwiggyIndiaRestaurants", "Biryani Restaurant Listings")]),
                table_visual("p1_t1", 728, 462, 536, 198, "Segment Comparison: Biryani vs Others", "Rated averages & listed cost for two (INR ₹)", [("col", "SwiggyIndiaRestaurants", "Biryani Segment"), ("meas", "SwiggyIndiaRestaurants", "Total Restaurant Listings"), ("meas", "SwiggyIndiaRestaurants", "Avg Rating"), ("meas", "SwiggyIndiaRestaurants", "Avg Cost for Two (INR)")]),
            ],
        ),
        (
            "p2_city_intelligence",
            "2. City Intelligence",
            "City & Market Intelligence",
            "Biryani concentration, rating spread & pricing benchmarks across 554 Indian cities  ·  INR ₹  ·  Listings snapshot",
            "INDIA  ·  INR ₹",
            ACCENT_TERRA,
            "KEY FINDING: Among top-12 metros, Hyderabad (22.3%), Bangalore (21.9%), and Chennai (20.1%) lead Biryani density. Ahmedabad (6.9%), Jaipur (7.2%), and Delhi (10.6%) show lower listing saturation.",
            [
                slicer_dropdown("p2_s1", 884, 18, 184, 52, "City", "SwiggyIndiaRestaurants", "city"),
                slicer_dropdown("p2_s2", 1080, 18, 184, 52, "Segment", "SwiggyIndiaRestaurants", "Biryani Segment"),
                *kpi_card("p2_k1", 208, 86, 252, 86, "SwiggyIndiaRestaurants", "Total Cities Covered", "CITIES COVERED", "Deduplicated Indian cities", ACCENT_GOLD),
                *kpi_card("p2_k2", 476, 86, 252, 86, "SwiggyIndiaRestaurants", "Biryani Listing %", "BIRYANI CONCENTRATION", "Share within selected filter", ACCENT_TERRA),
                *kpi_card("p2_k3", 744, 86, 252, 86, "SwiggyIndiaRestaurants", "Avg Cost for Two (INR)", "AVG COST FOR TWO", "Mean listed price (INR ₹)", ACCENT_GREEN),
                *kpi_card("p2_k4", 1012, 86, 252, 86, "SwiggyIndiaRestaurants", "Median Cost for Two (INR)", "MEDIAN COST FOR TWO", "Typical restaurant price point", ACCENT_GOLD),
                chart_visual("p2_c1", "clusteredBarChart", 208, 188, 520, 232, "Biryani Market Share % by City", "Ranked by percentage of city listings", "SwiggyIndiaRestaurants", "city", [("SwiggyIndiaRestaurants", "Biryani Listing %")]),
                chart_visual("p2_c2", "clusteredColumnChart", 744, 188, 520, 232, "Average Cost for Two by City (INR ₹)", "Listed restaurant price benchmark", "SwiggyIndiaRestaurants", "city", [("SwiggyIndiaRestaurants", "Avg Cost for Two (INR)")]),
                table_visual("p2_t1", 208, 436, 1056, 224, "City & Sub-Area Intelligence Matrix", "Drill into any city via slicer to inspect neighborhood-level listings, ratings & cost (INR ₹)", [("col", "SwiggyIndiaRestaurants", "city"), ("col", "SwiggyIndiaRestaurants", "sub_area"), ("meas", "SwiggyIndiaRestaurants", "Total Restaurant Listings"), ("meas", "SwiggyIndiaRestaurants", "Biryani Restaurant Listings"), ("meas", "SwiggyIndiaRestaurants", "Biryani Listing %"), ("meas", "SwiggyIndiaRestaurants", "Avg Rating"), ("meas", "SwiggyIndiaRestaurants", "Avg Cost for Two (INR)")]),
            ],
        ),
        (
            "p3_menu_pricing",
            "3. Menu Price Intelligence",
            "Menu Price Intelligence",
            "48,948 Swiggy menu items across 350 restaurants in Bangalore & Ahmedabad  ·  INR ₹  ·  Listed prices, NOT sales",
            "INDIA  ·  INR ₹",
            ACCENT_TERRA,
            "KEY FINDING: Family & handi packs skew average Biryani prices sharply upward (₹476.48 mean vs ₹335.00 median). Always benchmark single-serve pricing against the city median.",
            [
                slicer_dropdown("p3_s1", 884, 18, 184, 52, "City", "SwiggyIndiaMenus", "city"),
                slicer_dropdown("p3_s2", 1080, 18, 184, 52, "Diet", "SwiggyIndiaMenus", "veg_or_non_veg"),
                *kpi_card("p3_k1", 208, 86, 252, 86, "SwiggyIndiaMenus", "Median Biryani Price (INR)", "MEDIAN BIRYANI PRICE", "1,747 listed Biryani items", ACCENT_GREEN),
                *kpi_card("p3_k2", 476, 86, 252, 86, "SwiggyIndiaMenus", "Avg Biryani Price (INR)", "AVG BIRYANI PRICE", "Skewed by family packs", ACCENT_GOLD),
                *kpi_card("p3_k3", 744, 86, 252, 86, "SwiggyIndiaMenus", "Veg Biryani Avg Price (INR)", "VEG BIRYANI AVG", "Listed menu average (INR ₹)", ACCENT_GREEN),
                *kpi_card("p3_k4", 1012, 86, 252, 86, "SwiggyIndiaMenus", "Non-Veg Biryani Avg Price (INR)", "NON-VEG BIRYANI AVG", "Listed menu average (INR ₹)", ACCENT_RED),
                chart_visual("p3_c1", "clusteredColumnChart", 208, 188, 368, 236, "Bangalore vs Ahmedabad", "Median vs Mean Biryani price (INR ₹)", "SwiggyIndiaMenus", "city", [("SwiggyIndiaMenus", "Median Biryani Price (INR)"), ("SwiggyIndiaMenus", "Avg Biryani Price (INR)")]),
                chart_visual("p3_c2", "clusteredColumnChart", 592, 188, 376, 236, "Price Band Distribution", "Budget → Family / Luxury tiers", "SwiggyIndiaMenus", "Price Band", [("SwiggyIndiaMenus", "Biryani Menu Items")]),
                donut_visual("p3_c3", 984, 188, 280, 236, "Veg vs Non-Veg Mix", "Biryani menu item count", "SwiggyIndiaMenus", "veg_or_non_veg", "SwiggyIndiaMenus", "Biryani Menu Items"),
                table_visual("p3_t1", 208, 440, 1056, 220, "Premium & Budget Menu Item Explorer", "Sort by price_inr descending to inspect top premium handi/family packs (INR ₹)", [("col", "SwiggyIndiaMenus", "city"), ("col", "SwiggyIndiaMenus", "restaurant_name"), ("col", "SwiggyIndiaMenus", "item_name"), ("col", "SwiggyIndiaMenus", "veg_or_non_veg"), ("col", "SwiggyIndiaMenus", "Price Band"), ("col", "SwiggyIndiaMenus", "price_inr")]),
            ],
        ),
        (
            "p4_competitive_intel",
            "4. Competitive Intelligence",
            "Bengaluru Competitive Intelligence",
            "Zomato Bengaluru listing positioning: ratings, online ordering & table booking  ·  INR ₹  ·  Listings snapshot",
            "INDIA  ·  INR ₹",
            ACCENT_TERRA,
            "KEY FINDING: Biryani venues offering both online ordering & table booking average 3.91★ (545 ratings, ₹828 for two) vs 3.29★ (65 ratings, ₹396) with neither — correlation reflecting brand maturity, not causation.",
            [
                slicer_dropdown("p4_s1", 884, 18, 184, 52, "Area", "ZomatoBengaluru", "area"),
                slicer_dropdown("p4_s2", 1080, 18, 184, 52, "Online Order", "ZomatoBengaluru", "online_order"),
                *kpi_card("p4_k1", 208, 86, 252, 86, "ZomatoBengaluru", "Zomato Restaurant Listings", "ZOMATO LISTINGS", "Bengaluru market sample", ACCENT_GOLD),
                *kpi_card("p4_k2", 476, 86, 252, 86, "ZomatoBengaluru", "Zomato Biryani Listings", "BIRYANI LISTINGS", "13.4% share of Bengaluru", ACCENT_TERRA),
                *kpi_card("p4_k3", 744, 86, 252, 86, "ZomatoBengaluru", "Online Ordering Availability %", "ONLINE ORDERING %", "Share with delivery enabled", ACCENT_GREEN),
                *kpi_card("p4_k4", 1012, 86, 252, 86, "ZomatoBengaluru", "Table Booking Availability %", "TABLE BOOKING %", "Share offering dine-in booking", ACCENT_RED),
                chart_visual("p4_c1", "clusteredColumnChart", 208, 188, 520, 236, "Avg Rating by Service Model", "Online ordering × table booking", "ZomatoBengaluru", "Service Model", [("ZomatoBengaluru", "Zomato Avg Rating")]),
                chart_visual("p4_c2", "clusteredBarChart", 744, 188, 520, 236, "Top Areas by Biryani Concentration", "Zomato Bengaluru neighborhoods", "ZomatoBengaluru", "area", [("ZomatoBengaluru", "Zomato Biryani Listings")]),
                table_visual("p4_t1", 208, 440, 1056, 220, "Competitor Positioning Table (INR ₹)", "Inspect cost, votes, rating & booking capability across Bengaluru venues", [("col", "ZomatoBengaluru", "area"), ("col", "ZomatoBengaluru", "restaurant_name"), ("col", "ZomatoBengaluru", "online_order"), ("col", "ZomatoBengaluru", "table_booking"), ("col", "ZomatoBengaluru", "rating"), ("col", "ZomatoBengaluru", "num_ratings"), ("col", "ZomatoBengaluru", "avg_cost_for_two_inr")]),
            ],
        ),
        (
            "p5_uk_sales_command",
            "5. UK Sales Command Center",
            "UK Sales Command Center",
            "Independent London, UK Indian takeaway POS transactions (Sep 2015 – Aug 2019)  ·  GBP £  ·  Separate from India/INR",
            "LONDON UK  ·  GBP £",
            ACCENT_GOLD,
            "KEY FINDING: Weekends drive +68.5% higher daily revenue (£521.25 vs £309.38/day, Welch p < 0.0001). Demand concentrates sharply between 17:00 and 20:59, peaking at 18:00 (3,800 orders).",
            [
                slicer_dropdown("p5_s1", 884, 18, 184, 52, "Year", "DimDate_UK", "Year"),
                slicer_dropdown("p5_s2", 1080, 18, 184, 52, "Day Type", "DimDate_UK", "DayType"),
                *kpi_card("p5_k1", 208, 86, 252, 86, "UKTakeawayOrders", "UK Total Revenue (GBP)", "TOTAL REVENUE (GBP)", "1,207 active POS trading days", ACCENT_GOLD),
                *kpi_card("p5_k2", 476, 86, 252, 86, "UKTakeawayOrders", "UK Total Orders", "TOTAL ORDERS", "74,818 verified order lines", ACCENT_TERRA),
                *kpi_card("p5_k3", 744, 86, 252, 86, "UKTakeawayOrders", "UK Average Order Value (GBP)", "AVG ORDER VALUE", "Revenue per unique ticket", ACCENT_GREEN),
                *kpi_card("p5_k4", 1012, 86, 252, 86, "UKTakeawayOrders", "UK Peak Ordering Hour", "PEAK ORDER HOUR", "Highest order volume hour", ACCENT_RED),
                chart_visual("p5_c1", "lineChart", 208, 188, 636, 232, "Monthly Revenue Trend (GBP £)", "Real POS orders across 4 years", "DimDate_UK", "YearMonth", [("UKTakeawayOrders", "UK Total Revenue (GBP)")], sort_desc=False),
                chart_visual("p5_c2", "clusteredColumnChart", 860, 188, 404, 232, "Weekday vs Weekend Daily Revenue", "+68.5% weekend lift (GBP £)", "DimDate_UK", "DayType", [("UKTakeawayOrders", "UK Daily Revenue (GBP)")]),
                matrix_heatmap("p5_c3", 208, 436, 636, 224, "Hourly × Day-of-Week Revenue Heatmap (GBP £)", "Peak dinner intensity matrix (apply conditional color scale in Format pane)", "UKTakeawayOrders", "order_hour", "DimDate_UK", "DayOfWeek", "UKTakeawayOrders", "UK Total Revenue (GBP)"),
                chart_visual("p5_c4", "lineChart", 860, 436, 404, 224, "Daily Revenue Trend (GBP £)", "Filter Year/Quarter for detail", "DimDate_UK", "Date", [("UKTakeawayOrders", "UK Total Revenue (GBP)")], sort_desc=False),
            ],
        ),
        (
            "p6_uk_biryani_products",
            "6. Biryani Product Intel",
            "Biryani Product Intelligence",
            "Product revenue rankings, protein mix & ordering patterns (London, UK POS)  ·  GBP £  ·  No COGS/profit in source",
            "LONDON UK  ·  GBP £",
            ACCENT_GOLD,
            "KEY FINDING: Biryani generates £28,463.10 (6.37% of revenue across 2,146 orders). Chicken & Chicken Tikka lead (46.2% of Biryani sales), followed by Lamb (21.0%) and Vegetable (12.8%).",
            [
                slicer_dropdown("p6_s1", 884, 18, 184, 52, "Biryani Protein", "UKTakeawayOrders", "Biryani Protein"),
                slicer_dropdown("p6_s2", 1080, 18, 184, 52, "Year", "DimDate_UK", "Year"),
                *kpi_card("p6_k1", 208, 86, 252, 86, "UKTakeawayOrders", "UK Biryani Revenue (GBP)", "BIRYANI REVENUE (GBP)", "10 real Biryani varieties", ACCENT_GOLD),
                *kpi_card("p6_k2", 476, 86, 252, 86, "UKTakeawayOrders", "UK Biryani Revenue Share %", "REVENUE CONTRIBUTION", "Share of £446,517.45 total", ACCENT_TERRA),
                *kpi_card("p6_k3", 744, 86, 252, 86, "UKTakeawayOrders", "UK Biryani Orders", "BIRYANI ORDERS", "Unique tickets containing Biryani", ACCENT_GREEN),
                *kpi_card("p6_k4", 1012, 86, 252, 86, "UKTakeawayOrders", "UK Biryani Avg Unit Price (GBP)", "AVG UNIT PRICE", "£9.95 – £12.95 menu range", ACCENT_GOLD),
                chart_visual("p6_c1", "clusteredBarChart", 208, 188, 560, 232, "Top Biryani Varieties by Revenue (GBP £)", "Ranked by total sales", "UKTakeawayOrders", "item_name", [("UKTakeawayOrders", "UK Biryani Revenue (GBP)")]),
                donut_visual("p6_c2", 784, 188, 480, 232, "Biryani Mix: Chicken vs Lamb vs Veg vs Seafood", "Biryani revenue by protein type", "UKTakeawayOrders", "Biryani Protein", "UKTakeawayOrders", "UK Biryani Revenue (GBP)"),
                table_visual("p6_t1", 208, 436, 1056, 224, "Full Product Sales Performance (London, UK POS — GBP £)", "Orders, units sold, avg unit price & revenue (no COGS/profit data available)", [("col", "UKTakeawayOrders", "item_name"), ("col", "UKTakeawayOrders", "Biryani Protein"), ("meas", "UKTakeawayOrders", "UK Total Orders"), ("meas", "UKTakeawayOrders", "UK Units Sold"), ("meas", "UKTakeawayOrders", "UK Total Revenue (GBP)")]),
            ],
        ),
    ]

    page_ids = [p[0] for p in pages_data]
    write_json(
        pages_dir / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": page_ids,
            "activePageName": page_ids[0],
        },
    )

    for page_id, display_name, title, subtitle, scope_label, scope_color, insight, visuals in pages_data:
        pdir = pages_dir / page_id
        vdir = pdir / "visuals"
        write_json(
            pdir / "page.json",
            {
                "$schema": PAGE_SCHEMA,
                "name": page_id,
                "displayName": display_name,
                "displayOption": "FitToPage",
                "height": 720,
                "width": 1280,
                "objects": {
                    "background": [{"properties": {"color": solid_color(BG_CANVAS), "transparency": lit_num(0)}}],
                    "outspace": [{"properties": {"color": solid_color("#0F1117")}}],
                },
            },
        )

        # Persistent luxury dark sidebar + editorial header + bottom insight strip
        chrome = [
            *build_sidebar(page_id, nav_items, scope_label, scope_color),
            rich_text(f"{page_id}_title", 208, 16, 650, 34, title, 22, TEXT_PRIMARY, "transparent", "Georgia", True, None, 0, 40),
            rich_text(f"{page_id}_sub", 208, 50, 668, 22, subtitle, 10, TEXT_MUTED, "transparent", "Segoe UI", False, None, 0, 40),
            rect_panel(f"{page_id}_ins_bg", 208, 672, 1056, 34, BG_SIDEBAR, BORDER_SUBTLE, 8, 30),
            rect_panel(f"{page_id}_ins_ac", 208, 672, 4, 34, scope_color, None, 0, 35),
            rich_text(f"{page_id}_ins_tx", 222, 679, 1030, 22, insight, 9, TEXT_PRIMARY, "transparent", "Segoe UI", False, None, 0, 40),
        ]

        for vis in [*chrome, *visuals]:
            write_json(vdir / vis["name"] / "visual.json", vis)


def main() -> None:
    build_pbip_root()
    build_tmdl_model()
    build_pbir_report()
    print("BIRYANI INTELLIGENCE STUDIO built successfully!")
    print(f"  Project: {PBI_DIR / (PROJ_NAME + '.pbip')}")
    print(f"  Theme:   {RP_DIR / 'StaticResources' / 'RegisteredResources' / 'BiryaniIntelligenceStudio.json'}")
    print(f"  Pages:   6 luxury dark SaaS pages with left sidebar navigation")


if __name__ == "__main__":
    main()
