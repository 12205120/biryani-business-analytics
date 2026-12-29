"""
config.py
---------
Central configuration file for the Biryani Business Analytics Platform.

Why keep settings in one file?
Instead of repeating folder paths, dates, or random seeds across multiple scripts,
every script imports them from here. That makes the project easier to maintain
and guarantees reproducible results.
"""

from pathlib import Path

# Resolve the project root folder (parent of `src/`)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Data and report directories
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
CLEANED_DATA_DIR = DATA_DIR / "cleaned"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Ensure output directories exist when scripts run
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
CLEANED_DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Output CSV file paths (Phase 1)
BRANCHES_CSV = RAW_DATA_DIR / "branches.csv"
PRODUCTS_CSV = RAW_DATA_DIR / "products.csv"
CUSTOMERS_CSV = RAW_DATA_DIR / "customers.csv"
SALES_CSV = RAW_DATA_DIR / "sales.csv"
INVENTORY_CSV = RAW_DATA_DIR / "inventory.csv"

# Validation report path (Phase 1)
PHASE1_REPORT_TXT = REPORTS_DIR / "phase1_validation_report.txt"

# Reproducibility seed: anyone running the generator gets the exact same data
RANDOM_SEED = 42

# 12 full calendar months (365 days)
START_DATE = "2025-01-01"
END_DATE = "2025-12-31"

# Dataset sizing targets
NUM_CUSTOMERS = 4500

# Base average orders per branch per day (before weekend/seasonal multipliers).
# Across 8 branches and 365 days, ~2.2-2.5 items per order produces ~30,000+ line items.
BASE_ORDERS_PER_BRANCH_DAY = {
    "BR001": 6.4,  # Hyderabad - Flagship (highest volume)
    "BR002": 5.8,  # Bengaluru - Koramangala (tech crowd, strong delivery)
    "BR003": 5.5,  # Mumbai - Bandra West
    "BR004": 5.1,  # Delhi - Connaught Place
    "BR005": 4.6,  # Chennai - Anna Nagar
    "BR006": 4.9,  # Kolkata - Park Street
    "BR007": 4.0,  # Pune - Hinjewadi
    "BR008": 4.3,  # Lucknow - Hazratganj
}

# Monthly seasonality multipliers reflecting Indian restaurant & festival demand
MONTHLY_SEASONALITY = {
    1: 1.08,   # Jan: New Year & pleasant winter
    2: 1.00,   # Feb: Steady demand
    3: 1.03,   # Mar: Holi & spring gatherings
    4: 0.90,   # Apr: Summer heat starts
    5: 0.85,   # May: Peak summer dip for heavy meals
    6: 0.88,   # Jun: Early monsoon / summer tail
    7: 0.94,   # Jul: Monsoon (higher delivery, moderate dine-in)
    8: 0.97,   # Aug: Independence Day / Rakhi boost
    9: 1.02,   # Sep: Festive build-up
    10: 1.18,  # Oct: Navratri / Durga Puja / Dussehra
    11: 1.24,  # Nov: Diwali & wedding season peak
    12: 1.28,  # Dec: Winter & year-end celebrations
}

# Day-of-week multipliers (0=Monday ... 6=Sunday)
WEEKDAY_MULTIPLIER = {
    0: 0.82,  # Monday
    1: 0.86,  # Tuesday
    2: 0.92,  # Wednesday
    3: 0.98,  # Thursday
    4: 1.22,  # Friday
    5: 1.50,  # Saturday
    6: 1.44,  # Sunday
}
