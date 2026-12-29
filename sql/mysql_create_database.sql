-- ============================================================================
-- mysql_create_database.sql
-- Biryani Business Analytics Platform — Phase 4 (MySQL 8.0+)
--
-- Creates the database `biryani_business_analytics` with full Unicode support
-- (`utf8mb4` / `utf8mb4_0900_ai_ci`) so non-ASCII characters in Indian menu
-- categories, dish names, and Zomato restaurant names are preserved losslessly.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS biryani_business_analytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE biryani_business_analytics;

-- Verify active database & character set
SELECT
    DATABASE() AS active_database,
    @@character_set_database AS db_charset,
    @@collation_database AS db_collation,
    VERSION() AS mysql_version;
