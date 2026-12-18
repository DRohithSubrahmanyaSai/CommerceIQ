-- =============================================================================
-- CommerceIQ: Customer Purchases Fact Table
-- =============================================================================
-- Aggregated customer purchase history for next purchase prediction

{{ config(materialized='table') }}

WITH orders_with_features AS (
    SELECT
        o.customer_id,
        o.InvoiceDate,
        o.TotalPrice,
        o.Quantity,
        o.product_id,
        o.product_name,
        -- Customer features
        c.Country,
        -- Calculate features within the observation window
        COUNT(*) OVER (PARTITION BY o.customer_id) AS total_orders,
        SUM(o.TotalPrice) OVER (PARTITION BY o.customer_id) AS total_spent,
        AVG(o.TotalPrice) OVER (PARTITION BY o.customer_id) AS avg_order_value,
        MIN(o.InvoiceDate) OVER (PARTITION BY o.customer_id) AS first_order_date,
        MAX(o.InvoiceDate) OVER (PARTITION BY o.customer_id) AS last_order_date,
        -- Recency from last order to now
        DATEDIFF('day', MAX(o.InvoiceDate) OVER (PARTITION BY o.customer_id), CURRENT_DATE) AS recency_days
    FROM {{ ref('orders_raw') }} o
    LEFT JOIN {{ ref('customers_raw') }} c
        ON o.customer_id = c.customer_id
)

SELECT
    customer_id,
    Country,
    COUNT(DISTINCT InvoiceDate) AS order_count_last_year,
    SUM(TotalPrice) AS total_spent_last_year,
    AVG(TotalPrice) AS avg_order_value,
    SUM(Quantity) AS total_items,
    MIN(InvoiceDate) AS first_order,
    MAX(InvoiceDate) AS last_order,
    DATEDIFF('day', MAX(InvoiceDate), CURRENT_DATE) AS recency_days,
    CASE
        WHEN DATEDIFF('day', MAX(InvoiceDate), CURRENT_DATE) <= 30 THEN 1
        ELSE 0
    END AS will_purchase_next_month,
    CURRENT_TIMESTAMP AS updated_at
FROM orders_with_features
WHERE InvoiceDate >= DATEADD('year', -1, CURRENT_DATE)
GROUP BY customer_id, Country