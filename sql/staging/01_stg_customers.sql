DROP TABLE IF EXISTS staging.customers;

CREATE TABLE staging.customers AS
SELECT
customer_id,
customer_unique_id,
TRIM(UPPER(customer_city)) AS customer_city,
UPPER(customer_state) AS customer_state
FROM raw.customers;