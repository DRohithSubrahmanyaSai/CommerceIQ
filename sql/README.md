# CommerceIQ SQL Models

This directory contains dbt models for the CommerceIQ project.

## Model Structure

### Staging (inter/)
- `orders_raw.sql` - Raw transaction data with derived columns
- `customers_raw.sql` - Raw customer data with deduplication

### Marts (marts/)
- `rfm_summary.sql` - RFM analysis summary with customer segments
- `customer_purchases.sql` - Customer purchase history for prediction

## Setup

1. Create a source called `raw` with table `online_retail`
2. Run `dbt run` to build models

## Lineage

```
raw.online_retail
    ↓
inter.orders_raw
    ↓
marts.rfm_summary
    ↓
marts.customer_purchases
```