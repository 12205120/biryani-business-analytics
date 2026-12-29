"""
mysql_load_data.py
------------------
Phase 4: Safely creates/populates the MySQL 8.0 database `biryani_business_analytics`
from the 4 GENUINE cleaned CSV files in `data/cleaned/`.

Security & credentials:
- ZERO hardcoded passwords.
- Reads configuration from environment variables or a local `.env` file (gitignored):
    MYSQL_HOST      (default: localhost)
    MYSQL_PORT      (default: 3306)
    MYSQL_USER      (default: root)
    MYSQL_PASSWORD  (required; prompts securely via getpass if interactive and unset)
    MYSQL_DATABASE  (default: biryani_business_analytics)

Data integrity rules:
- Preserves raw sources (`data/raw_sources/`) completely untouched.
- Uses `utf8mb4` so all non-ASCII characters are stored accurately.
- Loads each dataset into its own independent source-specific table.
- Records exact CSV vs MySQL row counts in `etl_load_audit`.
"""

from __future__ import annotations

import getpass
import math
import os
import pathlib
import sys
from typing import Any

import pandas as pd
import pymysql
from dotenv import load_dotenv

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "cleaned"
SQL_DIR = ROOT / "sql"

# Load local .env if present (never committed to git)
load_dotenv(ROOT / ".env")

DB_NAME = os.getenv("MYSQL_DATABASE", "biryani_business_analytics")
BATCH_SIZE = 5000

TABLE_SPECS = [
    {
        "table": "swiggy_india_restaurants",
        "csv": "swiggy_india_restaurants_clean.csv",
        "country_currency": "India / INR",
        "bool_cols": ["is_biryani_tagged"],
        "int_cols": ["swiggy_restaurant_id"],
        "float_cols": ["rating", "cost_for_two_inr"],
    },
    {
        "table": "swiggy_india_menus",
        "csv": "swiggy_india_menus_clean.csv",
        "country_currency": "India / INR",
        "bool_cols": ["is_biryani_restaurant", "is_biryani_item"],
        "int_cols": ["menu_line_id", "restaurant_no"],
        "float_cols": ["rating", "cost_per_person_inr", "price_inr"],
    },
    {
        "table": "zomato_bengaluru",
        "csv": "zomato_bengaluru_clean.csv",
        "country_currency": "India / INR",
        "bool_cols": ["is_biryani_tagged"],
        "int_cols": ["zomato_id", "num_ratings"],
        "float_cols": ["rating", "avg_cost_for_two_inr"],
    },
    {
        "table": "uk_indian_takeaway_orders",
        "csv": "uk_indian_takeaway_orders_clean.csv",
        "country_currency": "London, UK / GBP",
        "bool_cols": ["is_biryani_item", "is_weekend"],
        "int_cols": [
            "order_line_id",
            "order_number",
            "order_hour",
            "quantity",
            "reported_order_line_count",
        ],
        "float_cols": ["unit_price_gbp", "line_revenue_gbp"],
    },
]


def get_connection(database: str | None = None) -> pymysql.connections.Connection:
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD")

    if password is None:
        if sys.stdin.isatty():
            password = getpass.getpass(f"Enter MySQL password for {user}@{host}:{port}: ")
        else:
            raise RuntimeError(
                "MYSQL_PASSWORD is not set. Set MYSQL_HOST, MYSQL_PORT, MYSQL_USER, "
                "MYSQL_PASSWORD in environment variables or a local `.env` file."
            )

    kwargs: dict[str, Any] = {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "charset": "utf8mb4",
        "autocommit": False,
    }
    if database:
        kwargs["database"] = database
    return pymysql.connect(**kwargs)


def execute_sql_file(cursor: pymysql.cursors.Cursor, path: pathlib.Path) -> None:
    """Execute a multi-statement SQL script, skipping comment-only blocks."""
    raw = path.read_text(encoding="utf-8")
    statements = []
    for chunk in raw.split(";"):
        lines = [ln for ln in chunk.splitlines() if not ln.strip().startswith("--")]
        body = "\n".join(lines).strip()
        if body:
            statements.append(body)
    for stmt in statements:
        cursor.execute(stmt)


def normalize_value(val: Any) -> Any:
    """Convert pandas NA / NaN / numpy scalars cleanly for PyMySQL."""
    if val is None:
        return None
    if isinstance(val, float) and math.isnan(val):
        return None
    if pd.isna(val):
        return None
    if hasattr(val, "item"):
        return val.item()
    return val


def load_table(conn: pymysql.connections.Connection, spec: dict[str, Any]) -> tuple[int, int]:
    csv_path = CLEAN_DIR / spec["csv"]
    df = pd.read_csv(csv_path, encoding="utf-8")

    for col in spec["bool_cols"]:
        df[col] = df[col].astype(int)
    for col in spec["int_cols"]:
        df[col] = df[col].astype("Int64")

    cols = list(df.columns)
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(f"`{c}`" for c in cols)
    insert_sql = f"INSERT INTO `{spec['table']}` ({col_list}) VALUES ({placeholders})"

    rows_data = [
        tuple(normalize_value(v) for v in row)
        for row in df.itertuples(index=False, name=None)
    ]

    with conn.cursor() as cur:
        cur.execute(f"DELETE FROM `{spec['table']}`")
        for start in range(0, len(rows_data), BATCH_SIZE):
            cur.executemany(insert_sql, rows_data[start : start + BATCH_SIZE])
        cur.execute(f"SELECT COUNT(*) FROM `{spec['table']}`")
        mysql_count = int(cur.fetchone()[0])

        match_flag = 1 if mysql_count == len(df) else 0
        cur.execute(
            """
            INSERT INTO etl_load_audit
                (table_name, source_csv, country_currency, csv_row_count, mysql_row_count, count_match)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (spec["table"], spec["csv"], spec["country_currency"], len(df), mysql_count, match_flag),
        )
    conn.commit()
    return len(df), mysql_count


def main() -> None:
    print(f"Step 1: Connecting to MySQL server to ensure database `{DB_NAME}` exists...")
    server_conn = get_connection(database=None)
    try:
        with server_conn.cursor() as cur:
            execute_sql_file(cur, SQL_DIR / "mysql_create_database.sql")
        server_conn.commit()
    finally:
        server_conn.close()

    print(f"Step 2: Creating tables & indexes in `{DB_NAME}`...")
    db_conn = get_connection(database=DB_NAME)
    try:
        with db_conn.cursor() as cur:
            execute_sql_file(cur, SQL_DIR / "mysql_create_tables.sql")
        db_conn.commit()

        print("Step 3: Loading genuine cleaned CSV files (utf8mb4, batched)...")
        all_match = True
        for spec in TABLE_SPECS:
            csv_n, mysql_n = load_table(db_conn, spec)
            ok = csv_n == mysql_n
            all_match = all_match and ok
            status = "PASS" if ok else "FAIL"
            print(
                f"  [{status}] {spec['table']:28s} | CSV={csv_n:>7,} | MySQL={mysql_n:>7,} "
                f"| {spec['country_currency']}"
            )

        if not all_match:
            sys.exit(1)
        print("\nAll 4 real datasets loaded into MySQL successfully!")
    finally:
        db_conn.close()


if __name__ == "__main__":
    main()
