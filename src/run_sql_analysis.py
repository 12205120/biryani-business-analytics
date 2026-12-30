"""
run_sql_analysis.py
-------------------
Phase 3: Loads the 4 cleaned REAL datasets into a local SQLite database
(`data/biryani_real_analytics.db`), applies `sql/01_create_tables.sql`,
executes every query in `sql/02_analytics_queries.sql`, and saves the
real, verified query results to `reports/sql_analysis_results.txt`.
"""

from __future__ import annotations

import pathlib
import sqlite3

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "cleaned"
SQL_DIR = ROOT / "sql"
DB_PATH = ROOT / "data" / "biryani_real_analytics.db"
OUT_TXT = ROOT / "reports" / "sql_analysis_results.txt"


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    try:
        ddl = (SQL_DIR / "01_create_tables.sql").read_text(encoding="utf-8")
        conn.executescript(ddl)

        # Load each cleaned real CSV into its own independent table
        table_files = {
            "swiggy_india_restaurants": "swiggy_india_restaurants_clean.csv",
            "swiggy_india_menus": "swiggy_india_menus_clean.csv",
            "zomato_bengaluru": "zomato_bengaluru_clean.csv",
            "uk_indian_takeaway_orders": "uk_indian_takeaway_orders_clean.csv",
        }

        report: list[str] = [
            "=" * 78,
            "BIRYANI BUSINESS ANALYTICS PLATFORM — VERIFIED SQL ANALYSIS RESULTS",
            "=" * 78,
            f"Database: {DB_PATH.name} (SQLite)",
            "All outputs below were computed directly by SQL from real public datasets.",
            "",
            "ROW COUNTS LOADED:",
        ]

        for tbl, fname in table_files.items():
            df = pd.read_csv(CLEAN_DIR / fname)
            # Convert boolean flags to SQLite 0/1 integers cleanly
            for col in df.select_dtypes(include=["bool"]).columns:
                df[col] = df[col].astype(int)
            df.to_sql(tbl, conn, if_exists="append", index=False)
            cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
            report.append(f"  - {tbl:28s}: {cnt:>7,} rows")

        # Split and execute each named query in 02_analytics_queries.sql
        raw_sql = (SQL_DIR / "02_analytics_queries.sql").read_text(encoding="utf-8")
        statements = [s.strip() for s in raw_sql.split(";") if s.strip()]

        for stmt in statements:
            # Extract the descriptive `-- Qx:` comment header
            lines = stmt.splitlines()
            title_lines = [ln.lstrip("- ").strip() for ln in lines if ln.strip().startswith("-- Q")]
            sql_body = "\n".join(ln for ln in lines if not ln.strip().startswith("--")).strip()
            if not sql_body:
                continue
            title = title_lines[0] if title_lines else "SQL Query"
            result_df = pd.read_sql_query(sql_body, conn)
            report.append("\n" + "-" * 78)
            report.append(title)
            report.append("-" * 78)
            report.append(result_df.to_string(index=False))
    finally:
        conn.close()
    text = "\n".join(report)
    OUT_TXT.write_text(text, encoding="utf-8")
    print(text)
    print(f"\nSQL report saved to: {OUT_TXT}")


if __name__ == "__main__":
    main()
