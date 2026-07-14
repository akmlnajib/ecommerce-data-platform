#!/bin/bash
# =========================================================================
# init_db.sh - PostgreSQL initialization script
# Runs once when the postgres container first starts.
# Creates:
#   - airflow DB & user (for Airflow metadata)
#   - warehouse DB & user (for data warehouse)
#   - Schemas inside warehouse DB
# Note: Metabase uses an embedded H2 DB, no PostgreSQL needed.
# =========================================================================
set -e

echo "Creating databases and users..."

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL

    -- Airflow metadata DB
    CREATE USER airflow WITH PASSWORD 'airflow';
    CREATE DATABASE airflow OWNER airflow;
    GRANT ALL PRIVILEGES ON DATABASE airflow TO airflow;

    -- Data Warehouse DB
    CREATE USER warehouse WITH PASSWORD 'warehouse123';
    CREATE DATABASE warehouse OWNER warehouse;
    GRANT ALL PRIVILEGES ON DATABASE warehouse TO warehouse;

EOSQL

echo "Creating warehouse schemas..."

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "warehouse" <<-EOSQL

    -- Raw layer: data loaded directly from source
    CREATE SCHEMA IF NOT EXISTS raw;
    -- Staging layer: cleaned & typed data (dbt views)
    CREATE SCHEMA IF NOT EXISTS staging;
    -- Intermediate layer: business logic applied (dbt tables)
    CREATE SCHEMA IF NOT EXISTS intermediate;
    -- Mart layer: analytics-ready aggregations (dbt tables)
    CREATE SCHEMA IF NOT EXISTS mart;

    -- Grant all permissions to warehouse user
    GRANT ALL PRIVILEGES ON SCHEMA raw TO warehouse;
    GRANT ALL PRIVILEGES ON SCHEMA staging TO warehouse;
    GRANT ALL PRIVILEGES ON SCHEMA intermediate TO warehouse;
    GRANT ALL PRIVILEGES ON SCHEMA mart TO warehouse;

    -- Allow future objects to be accessible
    ALTER DEFAULT PRIVILEGES FOR USER warehouse IN SCHEMA raw GRANT ALL ON TABLES TO warehouse;
    ALTER DEFAULT PRIVILEGES FOR USER warehouse IN SCHEMA staging GRANT ALL ON TABLES TO warehouse;
    ALTER DEFAULT PRIVILEGES FOR USER warehouse IN SCHEMA intermediate GRANT ALL ON TABLES TO warehouse;
    ALTER DEFAULT PRIVILEGES FOR USER warehouse IN SCHEMA mart GRANT ALL ON TABLES TO warehouse;

EOSQL

echo "Database initialization complete!"
