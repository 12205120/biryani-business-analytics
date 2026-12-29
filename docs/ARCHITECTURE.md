# Project Architecture — Biryani Business Analytics Platform

This diagram shows the complete end-to-end architecture — from **genuine public data sources** through **Python cleaning**, **dual SQL verification (SQLite + MySQL 8.0)**, **Python EDA & reporting**, and **Power BI semantic modeling**.

Notice the **strict separation** between **India Market Snapshots (INR ₹)** and **Independent London, UK POS Transactions (GBP £)**.

```mermaid
flowchart TB
    subgraph SRC["1. Genuine Public Sources (Preserved Untouched in data/raw_sources/)"]
        S1["Swiggy India Nationwide\nrest.json.zip (CC0-1.0)\n181,404 raw listings | INR"]
        S2["Swiggy India Menus\nSwiggy.csv (BLR & AMD)\n50,046 raw items | INR"]
        S3["Zomato Bengaluru\nzomato_bangalore.csv\n7,105 raw listings | INR"]
        S4["UK Indian Takeaway POS\nrestaurant-1-orders.csv\n74,818 raw lines | GBP"]
    end

    subgraph PY_CLEAN["2. Python Forensic Audit & Cleaning (src/)"]
        A1["audit_real_sources.py &\ninspect_real_structures.py\n(ID-collision & dup checks)"]
        C1["clean_real_data.py\n(Dedup, parse, null/outlier rules)\n-> data_quality_audit.txt"]
    end

    subgraph CLEAN["3. Cleaned Source-Specific CSVs (data/cleaned/)"]
        CL1["swiggy_india_restaurants_clean.csv\n160,621 rows | INR"]
        CL2["swiggy_india_menus_clean.csv\n48,948 rows | INR"]
        CL3["zomato_bengaluru_clean.csv\n7,105 rows | INR"]
        CL4["uk_indian_takeaway_orders_clean.csv\n74,818 rows | GBP"]
    end

    subgraph DB["4. Relational Databases (Zero Fake Cross-Source Joins)"]
        SQ["SQLite\nbiryani_real_analytics.db\n(Q1-Q9 Reference)"]
        MY["MySQL 8.0.46 (utf8mb4)\nbiryani_business_analytics\n(4 Tables + etl_load_audit)\n(Q1-Q14 + Indexes/CTEs/Windows)"]
    end

    subgraph EDA["5. Python Advanced EDA & Automated Reporting"]
        E1["eda_pipeline.py\n(Profiling, IQR, Welch t-tests,\n11 PNG charts, SQL check)"]
        E2["generate_reports.py &\nbuild_notebook.py"]
        OUT["eda_report.html\nbusiness_insights_report.md\nbiryani_business_eda.ipynb\n11 PNGs (INR & GBP separate)"]
    end

    subgraph PBI["6. Power BI Desktop (PBIP / TMDL / PBIR)"]
        SM["Semantic Model (TMDL v1600)\n4 MySQL Import Tables + DimDate_UK\n43 DAX Measures | 1 Active Rel."]
        RPT["6-Page Report (PBIR)\nPages 1-4: India INR (Amber/Slate)\nPages 5-6: UK GBP (Cobalt/Indigo)"]
    end

    S1 & S2 & S3 & S4 --> A1 --> C1
    C1 --> CL1 & CL2 & CL3 & CL4
    CL1 & CL2 & CL3 & CL4 --> SQ
    CL1 & CL2 & CL3 & CL4 --> MY
    SQ -. "9/9 EXACT MATCH\nmysql_validation.py" .-> MY
    CL1 & CL2 & CL3 & CL4 --> E1 --> E2 --> OUT
    SQ -. "14/14 EXACT MATCH" .-> E1
    MY --> SM --> RPT
```

## Key Architectural Principles
1. **Immutability of Raw Data:** Original downloaded files in `data/raw_sources/` are never overwritten or edited.
2. **Source & Currency Isolation:** `INR ₹` market snapshots and `GBP £` real POS transactions are never merged, summed, or joined.
3. **Forensic Join Governance:** `Swiggy.csv`'s URL numeric suffix was proven to be a local sequence ID (`1..350`) that collides with true Swiggy platform IDs in `rest.json`, so no fake join is created.
4. **Dual-Engine Verification:** Every key analytical figure is reconciled across **Python Pandas**, **SQLite**, **MySQL 8.0**, and **live Power BI DAX**.
5. **GitHub Security & Licensing Safety:** `.env`, raw/cleaned third-party datasets, and the 56 MB SQLite binary are excluded via `.gitignore`.
