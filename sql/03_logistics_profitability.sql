
    CREATE OR REPLACE TABLE analytics.logistics_market_shipping AS
    SELECT
            market, shipping_mode,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY market, shipping_mode
        ORDER BY late_items DESC;
    


    CREATE OR REPLACE TABLE analytics.logistics_region_shipping AS
    SELECT
            market, order_region, shipping_mode,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY market, order_region, shipping_mode
        ORDER BY late_items DESC;
    


    CREATE OR REPLACE TABLE analytics.logistics_country AS
    SELECT
            order_country,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY order_country
        ORDER BY late_items DESC;
    


    CREATE OR REPLACE TABLE analytics.logistics_category AS
    SELECT
            category_name,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY category_name
        ORDER BY late_items DESC;
    


    CREATE OR REPLACE TABLE analytics.logistics_monthly_shipping AS
    SELECT
            year_month, shipping_mode,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY year_month, shipping_mode
        ORDER BY late_items DESC;
    


    CREATE OR REPLACE TABLE analytics.logistics_weekday AS
    SELECT
            weekday,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY weekday
        ORDER BY late_items DESC;
    


    CREATE OR REPLACE TABLE analytics.logistics_hourly AS
    SELECT
            order_hour,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY order_hour
        ORDER BY late_items DESC;
    


    CREATE OR REPLACE TABLE analytics.logistics_segment AS
    SELECT
            customer_segment,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY customer_segment
        ORDER BY late_items DESC;
    


    CREATE OR REPLACE TABLE analytics.logistics_delay_distribution AS
    SELECT
        shipping_mode,
        shipping_delay_days,
        COUNT(*) AS item_records,
        COUNT(DISTINCT order_id) AS orders
    FROM analytics.v_supply_chain
    WHERE is_canceled = 0
    GROUP BY shipping_mode, shipping_delay_days
    ORDER BY shipping_mode, shipping_delay_days;
    


    CREATE OR REPLACE TABLE analytics.logistics_priority AS
    WITH base AS (
        SELECT
            shipping_mode,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales

        FROM analytics.v_supply_chain
        GROUP BY shipping_mode
    )
    SELECT
        *,
        ROUND(
            100.0 * late_items /
            NULLIF(SUM(late_items) OVER (), 0), 2
        ) AS late_volume_share_pct,
        ROUND(
            100.0 * total_positive_delay_days /
            NULLIF(
                SUM(total_positive_delay_days) OVER (), 0
            ), 2
        ) AS delay_burden_share_pct,
        DENSE_RANK() OVER (
            ORDER BY late_items DESC
        ) AS volume_priority_rank,
        DENSE_RANK() OVER (
            ORDER BY total_positive_delay_days DESC
        ) AS delay_priority_rank
    FROM base
    ORDER BY volume_priority_rank;
    


    CREATE OR REPLACE TABLE analytics.profit_market AS
    SELECT
            market,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

        FROM analytics.v_supply_chain
        GROUP BY market
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.profit_category AS
    SELECT
            category_name,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

        FROM analytics.v_supply_chain
        GROUP BY category_name
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.profit_product AS
    SELECT
            product_id, product_name, category_name,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

        FROM analytics.v_supply_chain
        GROUP BY product_id, product_name, category_name
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.profit_segment AS
    SELECT
            customer_segment,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

        FROM analytics.v_supply_chain
        GROUP BY customer_segment
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.profit_shipping AS
    SELECT
            shipping_mode,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

        FROM analytics.v_supply_chain
        GROUP BY shipping_mode
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.profit_delivery_status AS
    SELECT
            delivery_performance,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

        FROM analytics.v_supply_chain
        GROUP BY delivery_performance
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.profit_monthly AS
    SELECT
            year_month,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

        FROM analytics.v_supply_chain
        GROUP BY year_month
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.profit_order_status AS
    SELECT
            order_status,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

        FROM analytics.v_supply_chain
        GROUP BY order_status
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.profit_discount_band AS
    WITH base AS (
        SELECT *,
            CASE
                WHEN discount_pct < 5 THEN '0–<5%'
                WHEN discount_pct < 10 THEN '5–<10%'
                WHEN discount_pct < 15 THEN '10–<15%'
                WHEN discount_pct < 20 THEN '15–<20%'
                ELSE '20%+'
            END AS discount_band,
            FLOOR(LEAST(discount_pct, 20)/5)
                AS band_order
        FROM analytics.v_supply_chain
    )
    SELECT
        discount_band,
        band_order,
        
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount

    FROM base
    GROUP BY discount_band, band_order
    ORDER BY band_order;
    


    CREATE OR REPLACE TABLE analytics.profit_product_pareto AS
    WITH products AS (
        SELECT
            product_id,
            ANY_VALUE(product_name) AS product_name,
            SUM(net_sales) AS net_sales,
            SUM(profit) AS recorded_profit
        FROM analytics.v_supply_chain
        GROUP BY product_id
    ),
    ranked AS (
        SELECT
            *,
            ROW_NUMBER() OVER (
                ORDER BY net_sales DESC, product_id
            ) AS sales_rank,
            100.0 * net_sales /
                NULLIF(SUM(net_sales) OVER (), 0)
                AS sales_share_pct,
            100.0 * SUM(net_sales) OVER (
                ORDER BY net_sales DESC, product_id
                ROWS BETWEEN UNBOUNDED PRECEDING
                AND CURRENT ROW
            ) / NULLIF(
                SUM(net_sales) OVER (), 0
            ) AS cumulative_sales_pct
        FROM products
    )
    SELECT
        *,
        CASE
            WHEN cumulative_sales_pct-sales_share_pct < 80
                THEN 'A'
            WHEN cumulative_sales_pct-sales_share_pct < 95
                THEN 'B'
            ELSE 'C'
        END AS abc_class
    FROM ranked
    ORDER BY sales_rank;
    


    CREATE OR REPLACE TABLE analytics.profit_loss_drivers AS
    SELECT
        category_name,
        COUNT(*) AS loss_items,
        ROUND(SUM(-profit), 2) AS recorded_loss_amount,
        ROUND(SUM(net_sales), 2) AS associated_net_sales
    FROM analytics.v_supply_chain
    WHERE profit < 0
    GROUP BY category_name
    ORDER BY recorded_loss_amount DESC;
    