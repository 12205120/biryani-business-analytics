# Python Scripts & Notebook Documentation

Every script is modular, reproducible, and operates strictly on genuine public datasets (zero Faker, zero random synthetic rows).

## Recommended Execution Order

| Order | File | Purpose | Key Inputs | Key Outputs |
|---:|---|---|---|---|
| 1 | `src/audit_real_sources.py` | Initial inspection of raw downloaded files (shapes, nulls, duplicates, Biryani keyword hits, date ranges) | `data/raw_sources/*` | Console audit summary |
| 2 | `src/inspect_real_structures.py` | Forensic inspection of `rest.json` nesting, `Swiggy.csv` ID collision check, malformed summary rows, and UK POS duplicate lines | `data/raw_sources/*` | Forensic console findings |
| 3 | `src/clean_real_data.py` | Deterministic cleaning, deduplication, regex numeric parsing, invalid-value handling, and audit logging | `data/raw_sources/*` | 4 cleaned CSVs in `data/cleaned/` + `reports/data_quality_audit.txt` |
| 4 | `src/run_sql_analysis.py` | Loads the 4 cleaned CSVs into SQLite and executes `sql/02_analytics_queries.sql` | `data/cleaned/*.csv`, `sql/01_*.sql`, `sql/02_*.sql` | `data/biryani_real_analytics.db` + `reports/sql_analysis_results.txt` |
| 5 | `sql/mysql_load_data.py` | Securely loads cleaned CSVs into MySQL 8.0 (`utf8mb4`, batched, credentials via `.env`) and populates `etl_load_audit` | `.env`, `data/cleaned/*.csv`, `sql/mysql_create_*.sql` | Live MySQL `biryani_business_analytics` |
| 6 | `sql/mysql_validation.py` | Reconciles CSV ↔ SQLite ↔ MySQL row counts, PK uniqueness & `Q1–Q9` cell-by-cell | `.env`, SQLite DB, cleaned CSVs | `reports/mysql_validation_report.md` |
| 7 | `src/eda_pipeline.py` | Full Phase 5 profiling, IQR outliers, Welch t-tests (`scipy.stats`), 11 Matplotlib/Seaborn PNGs, and SQL reconciliation | `data/cleaned/*.csv`, SQLite DB | 11 PNGs in `reports/visualizations/` + `reports/eda_metrics_summary.json` |
| 8 | `src/generate_reports.py` | Renders executive HTML EDA report (`jinja2`) and evidence-based Markdown insights report dynamically from JSON | `reports/eda_metrics_summary.json` | `reports/eda_report.html`, `reports/business_insights_report.md` |
| 9 | `src/build_notebook.py` | Generates & schema-validates (`nbformat`) the reproducible EDA Jupyter notebook importing `eda_pipeline.py` | `src/eda_pipeline.py` | `notebooks/biryani_business_eda.ipynb` |
| 10 | `src/build_powerbi_project.py` | Builds the standards-compliant Power BI Project (`.pbip` + TMDL v1600 + 6-page PBIR report) connected to MySQL | MySQL metadata | `powerbi/BiryaniBusinessAnalytics.*` |

## Legacy Note
- `src/config.py` remains from initial workspace scaffolding and is not imported by the active real-data pipeline (`audit_real_sources.py` onward). It contains no synthetic records and can safely be ignored or archived later.

## Security Practice
- No script contains hardcoded database passwords.
- `sql/mysql_load_data.py` and `sql/mysql_validation.py` read credentials from local `.env` (gitignored) or environment variables; `.env.example` holds placeholder keys only.
