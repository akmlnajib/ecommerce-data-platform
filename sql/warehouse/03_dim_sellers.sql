DROP TABLE IF EXISTS warehouse.dim_sellers;

CREATE TABLE warehouse.dim_sellers AS
SELECT DISTINCT
seller_id,
seller_city,
seller_state
FROM staging.sellers;