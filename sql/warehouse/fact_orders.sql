CREATE TABLE warehouse.fact_orders AS
SELECT
o.order_id,
o.customer_id,
p.payment_value,
o.order_purchase_timestamp
FROM staging.orders o
LEFT JOIN staging.payments p
ON o.order_id=p.order_id;