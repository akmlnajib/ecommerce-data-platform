DROP TABLE IF EXISTS warehouse.dim_products;

CREATE TABLE warehouse.dim_products AS
SELECT DISTINCT
product_id,
product_category_name,
product_weight_g,
product_length_cm,
product_height_cm,
product_width_cm
FROM staging.products;