DROP TABLE IF EXISTS warehouse.fact_orders;

CREATE TABLE warehouse.fact_orders AS
SELECT
oi.order_id,
o.customer_id,
oi.product_id,
oi.seller_id,
o.order_purchase_timestamp,
p.payment_type,
p.payment_value,
oi.price,
oi.freight_value
FROM staging.order_items oi
LEFT JOIN staging.orders o
ON oi.order_id = o.order_id
LEFT JOIN staging.payments p
ON oi.order_id = p.order_id;