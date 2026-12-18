-- =============================================================================
-- CommerceIQ: RFM Summary Table
-- =============================================================================
-- Customer RFM (Recency, Frequency, Monetary) summary for customer segmentation

{{ config(materialized='table') }}

WITH rfm_base AS (
    SELECT
        customer_id,
        -- Recency: Days since last purchase
        DATEDIFF('day', MAX(InvoiceDate), CURRENT_DATE) AS recency_days,
        -- Frequency: Number of purchases
        COUNT(*) AS frequency_count,
        -- Monetary: Total spending
        SUM(TotalPrice) AS monetary_value
    FROM {{ ref('orders_raw') }}
    WHERE InvoiceDate < CURRENT_DATE
    GROUP BY customer_id
)

SELECT
    customer_id,
    recency_days,
    frequency_count,
    monetary_value,
    -- RFM scores (1-5 scale)
    CASE
        WHEN recency_days <= 30 THEN 5
        WHEN recency_days <= 60 THEN 4
        WHEN recency_days <= 90 THEN 3
        WHEN recency_days <= 180 THEN 2
        ELSE 1
    END AS r_score,
    CASE
        WHEN frequency_count >= 10 THEN 5
        WHEN frequency_count >= 5 THEN 4
        WHEN frequency_count >= 3 THEN 3
        WHEN frequency_count >= 2 THEN 2
        ELSE 1
    END AS f_score,
    CASE
        WHEN monetary_value >= 5000 THEN 5
        WHEN monetary_value >= 2500 THEN 4
        WHEN monetary_value >= 1000 THEN 3
        WHEN monetary_value >= 500 THEN 2
        ELSE 1
    END AS m_score,
    -- RFM total score
    r_score + f_score + m_score AS rfm_score,
    -- Customer segment
    CASE
        WHEN rfm_score >= 13 THEN 'VIP - Best Customers'
        WHEN rfm_score >= 10 THEN 'Good - Loyal Customers'
        WHEN rfm_score >= 7 THEN 'Needs Attention'
        ELSE 'New/Low Value'
    END AS segment,
    CURRENT_TIMESTAMP AS updated_at
FROM rfm_base
ORDER BY rfm_score DESC