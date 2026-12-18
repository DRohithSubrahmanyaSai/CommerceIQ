"""
CommerceIQ Data Preparation Module

Loads and prepares the UCI Online Retail II dataset for analysis.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
import logging
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


def load_retail_data(
    filepath: str,
    sheet_name: str = 'Year 2010',
    nrows: Optional[int] = None
) -> pd.DataFrame:
    """
    Load the UCI Online Retail II dataset.

    The dataset is available at:
    https://archive.ics.uci.edu/dataset/501/online+retail+ii

    Args:
        filepath: Path to the Excel file
        sheet_name: Sheet name to load (Year 2010 or Year 2011)
        nrows: Limit rows for testing

    Returns:
        DataFrame with retail transaction data
    """
    logger.info(f"Loading data from {filepath}, sheet: {sheet_name}")

    df = pd.read_excel(
        filepath,
        sheet_name=sheet_name,
        nrows=nrows,
        engine='openpyxl'
    )

    logger.info(f"Loaded {len(df)} transactions")
    return df


def clean_retail_data(
    df: pd.DataFrame,
    remove_invoices_no_products: bool = True,
    remove_negative_quantities: bool = True
) -> pd.DataFrame:
    """
    Clean the retail data by removing invalid records.

    Args:
        df: Raw DataFrame
        remove_invoices_no_products: Remove records with blank stock codes
        remove_negative_quantities: Remove returns (negative quantities)

    Returns:
        Cleaned DataFrame
    """
    df = df.copy()
    initial_count = len(df)

    # Standardize column names
    df.columns = [c.strip().replace(' ', '_') for c in df.columns]

    # Remove records with no customer ID
    df = df[df['CustomerID'].notna()]
    logger.debug(f"Removed {initial_count - len(df)} records with no customer ID")

    # Remove records with blank/unknown stock codes
    if remove_invoices_no_products:
        df = df[df['StockCode'].str.strip() != '']
        df = df[df['StockCode'].str.contains('^[A-Z]', na=False) == False]  # Remove gift cards

    # Remove negative quantities (returns)
    if remove_negative_quantities:
        df = df[df['Quantity'] > 0]

    # Remove cancelled invoices (starting with 'C')
    df = df[~df['InvoiceNo'].astype(str).str.startswith('C')]

    # Remove zero prices
    df = df[df['UnitPrice'] > 0]

    logger.info(f"Cleaned data: {len(df)} records ({initial_count - len(df)} removed)")

    return df


def engineer_features(
    df: pd.DataFrame,
    reference_date: Optional[datetime] = None
) -> pd.DataFrame:
    """
    Engineer features from transaction data.

    Args:
        df: Cleaned transaction DataFrame
        reference_date: Reference date for recency calculation

    Returns:
        DataFrame with derived features
    """
    df = df.copy()

    # Ensure proper date format
    if not pd.api.types.is_datetime64_any_dtype(df['InvoiceDate']):
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

    reference_date = reference_date or df['InvoiceDate'].max()

    # Calculate total price
    df['TotalPrice'] = df['Quantity'] * df['UnitPrice']

    # Extract date features
    df['InvoiceYear'] = df['InvoiceDate'].dt.year
    df['InvoiceMonth'] = df['InvoiceDate'].dt.month
    df['InvoiceDay'] = df['InvoiceDate'].dt.day
    df['InvoiceDayOfWeek'] = df['InvoiceDate'].dt.dayofweek
    df['InvoiceHour'] = df['InvoiceDate'].dt.hour

    # Add reference date for recency calculation
    df['ReferenceDate'] = reference_date

    return df


def create_rfm_features(
    df: pd.DataFrame,
    reference_date: Optional[datetime] = None
) -> pd.DataFrame:
    """
    Create RFM features for each customer.

    Args:
        df: Transaction DataFrame
        reference_date: Reference date for recency

    Returns:
        DataFrame with RFM features per customer
    """
    reference_date = reference_date or df['InvoiceDate'].max()

    rfm = df.groupby('CustomerID').agg({
        'InvoiceDate': lambda x: (reference_date - x.max()).days,  # Recency
        'InvoiceNo': 'count',  # Frequency
        'TotalPrice': 'sum'  # Monetary
    }).reset_index()

    rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']

    return rfm


def prepare_data(
    filepath: str,
    sheet_name: str = 'Year 2010',
    nrows: Optional[int] = None,
    clean: bool = True,
    engineer: bool = True
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Full data preparation pipeline.

    Args:
        filepath: Path to Excel data file
        sheet_name: Sheet to load
        nrows: Limit rows for testing
        clean: Apply cleaning
        engineer: Apply feature engineering

    Returns:
        Tuple of (clean_transactions, rfm_features)
    """
    # Load
    df = load_retail_data(filepath, sheet_name, nrows)

    # Clean
    if clean:
        df = clean_retail_data(df)

    # Engineer features
    if engineer:
        df = engineer_features(df)

    # Create RFM
    rfm = create_rfm_features(df)

    return df, rfm


def run_demo():
    """Run a demonstration of the data preparation."""
    logger.info("Running CommerceIQ Data Preparation Demo")

    # Create synthetic data for demo (since we may not have the actual file)
    np.random.seed(42)
    n_records = 10000

    data = {
        'InvoiceNo': [f'{i:05d}' for i in np.random.randint(1, 50000, n_records)],
        'StockCode': [f'P{i:04d}' for i in np.random.randint(0, 3800, n_records)],
        'Description': [f'Product {i}' for i in np.random.randint(0, 3800, n_records)],
        'Quantity': np.random.randint(1, 20, n_records),
        'InvoiceDate': pd.date_range('2009-12-01', periods=n_records, freq='min').to_pydatetime(),
        'UnitPrice': np.round(np.random.uniform(1, 200, n_records), 2),
        'CustomerID': [f'C{i:05d}' for i in np.random.randint(1, 4300, n_records)],
        'Country': np.random.choice(['United Kingdom', 'France', 'Germany', 'Spain'], n_records)
    }

    df = pd.DataFrame(data)
    logger.info(f"Created {len(df)} synthetic records")

    # Process
    df_clean, rfm = prepare_data.__wrapped__(df) if hasattr(prepare_data, '__wrapped__') else (df, None)

    return df, rfm


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    df, rfm = run_demo()
    print(f"\nTransactions: {len(df)}")
    if rfm is not None:
        print(f"Customers with RFM: {len(rfm)}")
        print(f"\nRFM Summary:")
        print(rfm.describe())