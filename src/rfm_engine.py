"""
CommerceIQ RFM Engine

Implements RFM (Recency, Frequency, Monetary) analysis for customer segmentation.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class RFMEengine:
    """RFM (Recency, Frequency, Monetary) Customer Segmentation Engine."""

    def __init__(self, reference_date: Optional[datetime] = None):
        """
        Initialize RFM engine.

        Args:
            reference_date: Date to calculate recency from. Defaults to today.
        """
        self.reference_date = reference_date or datetime.now()
        self.rfm_scores_ = None

    def calculate_rfm(
        self,
        orders_df: pd.DataFrame,
        customer_col: str = 'CustomerID',
        date_col: str = 'InvoiceDate',
        amount_col: str = 'TotalPrice'
    ) -> pd.DataFrame:
        """
        Calculate RFM values for all customers.

        Args:
            orders_df: DataFrame with order data
            customer_col: Name of customer ID column
            date_col: Name of order date column
            amount_col: Name of order amount column

        Returns:
            DataFrame with R, F, M values for each customer
        """
        if not isinstance(orders_df[date_col].dtype, pd.DatetimeTZDtype) and \
           not pd.api.types.is_datetime64_any_dtype(orders_df[date_col]):
            orders_df = orders_df.copy()
            orders_df[date_col] = pd.to_datetime(orders_df[date_col])

        # Aggregate by customer - calculate Recency, Frequency, Monetary
        rfm = orders_df.groupby(customer_col).agg({
            date_col: lambda x: self.reference_date - x.max(),  # Recency
            amount_col: 'sum'  # Monetary
        }).reset_index()

        # Calculate Frequency (count of orders) separately
        freq = orders_df.groupby(customer_col).size().reset_index(name='F')
        rfm = rfm.merge(freq, on=customer_col)

        rfm.columns = [customer_col, 'R', 'M', 'F']  # Reorder
        rfm = rfm[[customer_col, 'R', 'F', 'M']]  # Ensure correct order
        rfm['R'] = rfm['R'].dt.days  # Convert recency to days

        return rfm

    def score_rfm(
        self,
        rfm_df: pd.DataFrame,
        r_bins: int = 5,
        f_bins: int = 5,
        m_bins: int = 5
    ) -> pd.DataFrame:
        """
        Score customers on RFM scale (1-5).

        Lower R score = more recent = higher score
        Higher F score = more frequent = higher score
        Higher M score = higher monetary = higher score

        Args:
            rfm_df: DataFrame with R, F, M columns
            r_bins: Number of bins for R score
            f_bins: Number of bins for F score
            m_bins: Number of bins for M score

        Returns:
            DataFrame with R, F, M scores added
        """
        df = rfm_df.copy()

        # Score R (lower is better, so we reverse)
        df['R_score'] = pd.qcut(df['R'], q=r_bins, labels=False, duplicates='drop') + 1

        # Score F (higher is better)
        df['F_score'] = pd.qcut(df['F'], q=f_bins, labels=False, duplicates='drop') + 1

        # Score M (higher is better)
        df['M_score'] = pd.qcut(df['M'], q=m_bins, labels=False, duplicates='drop') + 1

        # Handle edge cases where there might be fewer unique values than bins
        for col in ['R_score', 'F_score', 'M_score']:
            if df[col].nunique() < int(df[col].max()):
                # If we have ties, assign same score to tied values
                df[col] = df[col].fillna(df[col].mode().iloc[0] if not df[col].mode().empty else 1)

        df['RFM_score'] = df['R_score'] + df['F_score'] + df['M_score']

        return df

    def segment_customers(
        self,
        scored_df: pd.DataFrame,
        vip_threshold: int = 11,
        good_threshold: int = 8
    ) -> pd.DataFrame:
        """
        Segment customers based on RFM scores.

        Args:
            scored_df: DataFrame with R, F, M scores
            vip_threshold: Score threshold for VIP customers
            good_threshold: Score threshold for Good customers

        Returns:
            DataFrame with segment labels added
        """
        df = scored_df.copy()

        conditions = [
            df['RFM_score'] >= vip_threshold,
            df['RFM_score'] >= good_threshold,
            df['RFM_score'] >= 6
        ]
        choices = ['VIP', 'Good', 'Needs Attention']

        df['segment'] = np.select(conditions, choices, default='New/Low Value')

        return df

    def run_pipeline(
        self,
        orders_df: pd.DataFrame,
        customer_col: str = 'CustomerID',
        date_col: str = 'InvoiceDate',
        amount_col: str = 'TotalPrice'
    ) -> pd.DataFrame:
        """
        Run the complete RFM analysis pipeline.

        Args:
            orders_df: DataFrame with order data
            customer_col: Name of customer ID column
            date_col: Name of order date column
            amount_col: Name of order amount column

        Returns:
            Complete RFM analysis DataFrame
        """
        # Step 1: Calculate RFM values
        rfm = self.calculate_rfm(orders_df, customer_col, date_col, amount_col)

        # Step 2: Score RFM
        scored = self.score_rfm(rfm)

        # Step 3: Segment customers
        segmented = self.segment_customers(scored)

        self.rfm_scores_ = segmented

        return segmented


def run_pipeline():
    """Run a demonstration of the RFM engine."""
    logger.info("Running RFM Engine demonstration...")

    # Create sample data
    np.random.seed(42)
    n_customers = 100
    n_orders = 500

    customers = [f'C{str(i).zfill(5)}' for i in range(n_customers)]

    orders = []
    for _ in range(n_orders):
        customer = np.random.choice(customers)
        date = datetime(2024, 1, 1) + timedelta(days=np.random.randint(0, 180))
        amount = np.random.uniform(10, 200)
        orders.append({
            'CustomerID': customer,
            'InvoiceDate': date,
            'TotalPrice': round(amount, 2)
        })

    orders_df = pd.DataFrame(orders)

    # Run RFM analysis
    engine = RFMEengine(reference_date=datetime(2024, 6, 30))
    results = engine.run_pipeline(orders_df)

    # Show segment counts
    print("\nCustomer Segments:")
    print(results['segment'].value_counts())

    # Save results
    results.to_csv('../reports/rfm_analysis.csv', index=False)
    logger.info("RFM analysis complete!")