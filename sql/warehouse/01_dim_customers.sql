DROP TABLE IF EXISTS warehouse.dim_customers;

CREATE TABLE warehouse.dim_customers AS
SELECT DISTINCT
customer_id,
customer_unique_id,
customer_city,
customer_state
FROM staging.customers;