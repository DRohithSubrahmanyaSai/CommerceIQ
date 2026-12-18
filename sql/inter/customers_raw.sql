-- =============================================================================
-- CommerceIQ: Raw Customers Table
-- =============================================================================
-- Customer demographics and attributes

{{ config(materialized='table') }}

WITH source_data AS (
    SELECT
        CustomerID,
        Country
    FROM {{ source('raw', 'online_retail') }}
)

SELECT
    CAST(CustomerID AS VARCHAR) AS customer_id,
    Country,
    CURRENT_TIMESTAMP AS created_at
FROM source_data
WHERE CustomerID IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY Country) = 1