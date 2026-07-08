DROP TABLE IF EXISTS staging.orders;

CREATE TABLE staging.orders AS
SELECT
order_id,
customer_id,
order_status,
order_purchase_timestamp,
order_delivered_customer_date,
order_estimated_delivery_date
FROM raw.orders;