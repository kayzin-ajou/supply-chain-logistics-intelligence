CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE OR REPLACE TABLE staging.supply_chain AS
SELECT *
FROM read_parquet('data/processed/supply_chain_clean.parquet');

-- Customer dimension
CREATE OR REPLACE TABLE analytics.dim_customer AS
SELECT
    customer_id,
    customer_segment,
    customer_country,
    ROW_NUMBER() OVER (
        ORDER BY customer_id,
                 customer_segment,
                 customer_country
    ) AS customer_key
FROM (
    SELECT DISTINCT
        customer_id,
        customer_segment,
        customer_country
    FROM staging.supply_chain
);

-- Product dimension
CREATE OR REPLACE TABLE analytics.dim_product AS
SELECT
    product_card_id AS product_id,
    product_name,
    category_id,
    category_name,
    department_id,
    department_name,
    ROW_NUMBER() OVER (
        ORDER BY product_card_id,
                 product_name,
                 category_id,
                 category_name,
                 department_id,
                 department_name
    ) AS product_key
FROM (
    SELECT DISTINCT
        product_card_id,
        product_name,
        category_id,
        category_name,
        department_id,
        department_name
    FROM staging.supply_chain
);

-- Date dimension
CREATE OR REPLACE TABLE analytics.dim_date AS
SELECT
    CAST(d AS DATE) AS date_id,
    YEAR(d) AS year,
    MONTH(d) AS month,
    QUARTER(d) AS quarter,
    DAY(d) AS day,
    DAYNAME(d) AS weekday,
    MONTHNAME(d) AS month_name,
    STRFTIME(d, '%Y-%m') AS year_month,
    DAYOFWEEK(d) IN (0, 6) AS is_weekend
FROM GENERATE_SERIES(
    (SELECT MIN(order_date)::DATE
     FROM staging.supply_chain),
    (SELECT MAX(order_date)::DATE
     FROM staging.supply_chain),
    INTERVAL 1 DAY
) AS t(d);

-- Geography dimension
CREATE OR REPLACE TABLE analytics.dim_geography AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY market, order_region,
                 order_country, order_state, order_city
    ) AS geography_id,
    *
FROM (
    SELECT DISTINCT
        market,
        order_region,
        order_country,
        order_state,
        order_city
    FROM staging.supply_chain
);

-- Fact table: one row per order item
CREATE OR REPLACE TABLE analytics.fact_order_items AS
SELECT
    s.order_item_id,
    s.order_id,
    c.customer_key,
    p.product_key,
    g.geography_id,
    s.order_date::DATE AS date_id,
    s.order_date,
    s.shipping_date,
    s.order_hour,
    s.payment_type,
    s.order_status,
    s.delivery_status,
    s.delivery_performance,
    s.shipping_mode,
    s.order_item_quantity AS quantity,
    s.order_item_product_price AS unit_price,
    s.sales AS gross_sales,
    s.net_sales,
    s.profit,
    s.order_item_discount AS discount_amount,
    s.discount_pct,
    s.profit_margin_pct,
    s.actual_shipping_days,
    s.scheduled_shipping_days,
    s.shipping_delay_days,
    s.is_late,
    s.is_canceled,
    s.is_loss
FROM staging.supply_chain s
JOIN analytics.dim_customer c
    ON s.customer_id = c.customer_id
    AND s.customer_segment IS NOT DISTINCT FROM c.customer_segment
    AND s.customer_country IS NOT DISTINCT FROM c.customer_country
JOIN analytics.dim_product p
    ON s.product_card_id = p.product_id
    AND s.product_name IS NOT DISTINCT FROM p.product_name
    AND s.category_id IS NOT DISTINCT FROM p.category_id
    AND s.category_name IS NOT DISTINCT FROM p.category_name
    AND s.department_id IS NOT DISTINCT FROM p.department_id
    AND s.department_name IS NOT DISTINCT FROM p.department_name
JOIN analytics.dim_geography g
    ON s.market IS NOT DISTINCT FROM g.market
    AND s.order_region IS NOT DISTINCT FROM g.order_region
    AND s.order_country IS NOT DISTINCT FROM g.order_country
    AND s.order_state IS NOT DISTINCT FROM g.order_state
    AND s.order_city IS NOT DISTINCT FROM g.order_city;

-- Business analytics view
CREATE OR REPLACE VIEW analytics.v_supply_chain AS
SELECT
    f.*,
    c.customer_id,
    c.customer_segment,
    c.customer_country,
    p.product_id,
    p.product_name,
    p.category_name,
    p.department_name,
    g.market,
    g.order_region,
    g.order_country,
    g.order_state,
    g.order_city,
    d.year,
    d.month,
    d.quarter,
    d.weekday,
    d.year_month,
    d.is_weekend
FROM analytics.fact_order_items f
JOIN analytics.dim_customer c USING (customer_key)
JOIN analytics.dim_product p USING (product_key)
JOIN analytics.dim_geography g USING (geography_id)
JOIN analytics.dim_date d USING (date_id);
