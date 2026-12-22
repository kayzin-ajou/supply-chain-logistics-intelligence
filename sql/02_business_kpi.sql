
    CREATE OR REPLACE TABLE analytics.kpi_summary AS
    SELECT
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days
,
            COUNT(DISTINCT product_id) AS products,
            COUNT(DISTINCT market) AS markets,
            COUNT(DISTINCT order_country) AS countries,
            COUNT(DISTINCT category_name) AS categories,
            MIN(order_date) AS start_date,
            MAX(order_date) AS end_date
        FROM analytics.v_supply_chain;
    


    CREATE OR REPLACE TABLE analytics.monthly_performance AS
    SELECT
            year_month, year, month,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY year_month, year, month
        ORDER BY year_month, year, month;
    


    CREATE OR REPLACE TABLE analytics.yearly_performance AS
    SELECT
            year,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY year
        ORDER BY year;
    


    CREATE OR REPLACE TABLE analytics.market_performance AS
    SELECT
            market,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY market
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.country_performance AS
    SELECT
            order_country,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY order_country
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.region_performance AS
    SELECT
            market, order_region,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY market, order_region
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.category_performance AS
    SELECT
            category_name,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY category_name
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.product_performance AS
    SELECT
            product_id, product_name, category_name,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY product_id, product_name, category_name
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.department_performance AS
    SELECT
            department_name,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY department_name
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.segment_performance AS
    SELECT
            customer_segment,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY customer_segment
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.shipping_performance AS
    SELECT
            shipping_mode,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY shipping_mode
        ORDER BY net_sales DESC;
    


    CREATE OR REPLACE TABLE analytics.delivery_status_summary AS
    SELECT
            delivery_performance,
            
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days

        FROM analytics.v_supply_chain
        GROUP BY delivery_performance
        ORDER BY net_sales DESC;
    