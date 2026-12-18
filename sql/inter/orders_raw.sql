-- =============================================================================
-- CommerceIQ: Raw Orders Table
-- =============================================================================
-- This is a staging model for raw transaction data
-- Source: UCI Online Retail II Dataset

{{ config(materialized='table') }}

WITH source_data AS (
    SELECT
        InvoiceNo,
        StockCode,
        Description,
        Quantity,
        InvoiceDate,
        UnitPrice,
        CustomerID,
        Country
    FROM {{ source('raw', 'online_retail') }}
)

SELECT
    InvoiceNo,
    CAST(StockCode AS VARCHAR) AS product_id,
    TRIM(Description) AS product_name,
    Quantity,
    InvoiceDate,
    UnitPrice,
    Quantity * UnitPrice AS TotalPrice,
    CAST(CustomerID AS VARCHAR) AS customer_id,
    Country,
    CURRENT_TIMESTAMP AS created_at
FROM source_data
WHERE Quantity > 0
    AND UnitPrice > 0
    AND CustomerID IS NOT NULL