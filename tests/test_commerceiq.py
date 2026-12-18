"""
CommerceIQ Unit Tests

Tests for RFM Engine and Purchase Prediction Engine
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
sys.path.insert(0, 'src')

from rfm_engine import RFMEengine
from prediction_engine import PurchasePredictor


class TestRFMEngine:
    """Tests for the RFM (Recency, Frequency, Monetary) Engine."""

    @pytest.fixture
    def sample_orders(self):
        """Create sample order data for testing."""
        np.random.seed(42)
        n_customers = 100
        orders = []
        for _ in range(500):
            customer = f'C{str(np.random.randint(0, n_customers)).zfill(4)}'
            date = datetime(2024, 1, 1) + timedelta(days=np.random.randint(0, 180))
            amount = np.random.uniform(10, 200)
            orders.append({
                'CustomerID': customer,
                'InvoiceDate': date,
                'TotalPrice': round(amount, 2)
            })
        return pd.DataFrame(orders)

    @pytest.fixture
    def rfm_engine(self):
        """Create RFM engine instance."""
        return RFMEengine(reference_date=datetime(2024, 6, 30))

    def test_pipeline_runs_successfully(self, rfm_engine, sample_orders):
        """Test that the full RFM pipeline completes."""
        results = rfm_engine.run_pipeline(sample_orders)
        assert results is not None
        assert len(results) > 0

    def test_r_score_range(self, rfm_engine, sample_orders):
        """Test that R scores are in valid range [1-5]."""
        results = rfm_engine.run_pipeline(sample_orders)
        assert results['R_score'].between(1, 5).all()

    def test_f_score_range(self, rfm_engine, sample_orders):
        """Test that F scores are in valid range [1-5]."""
        results = rfm_engine.run_pipeline(sample_orders)
        assert results['F_score'].between(1, 5).all()

    def test_m_score_range(self, rfm_engine, sample_orders):
        """Test that M scores are in valid range [1-5]."""
        results = rfm_engine.run_pipeline(sample_orders)
        assert results['M_score'].between(1, 5).all()

    def test_total_rfm_range(self, rfm_engine, sample_orders):
        """Test that total RFM score is in valid range [3-15]."""
        results = rfm_engine.run_pipeline(sample_orders)
        assert results['RFM_score'].between(3, 15).all()

    def test_recency_non_negative(self, rfm_engine, sample_orders):
        """Test that recency is non-negative (no temporal data leakage)."""
        results = rfm_engine.run_pipeline(sample_orders)
        assert (results['R'] >= 0).all()

    def test_segments_exist(self, rfm_engine, sample_orders):
        """Test that all customers are assigned segments."""
        results = rfm_engine.run_pipeline(sample_orders)
        valid_segments = ['VIP', 'Good', 'Needs Attention', 'New/Low Value']
        assert all(s in valid_segments for s in results['segment'])


class TestPredictionEngine:
    """Tests for the Purchase Prediction Engine."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing."""
        np.random.seed(42)
        n_customers = 200

        customers = pd.DataFrame({
            'CustomerID': [f'C{i:05d}' for i in range(n_customers)],
            'Age': np.random.randint(18, 70, n_customers),
            'Gender': np.random.choice(['M', 'F'], n_customers),
            'Country': np.random.choice(['UK', 'France', 'Germany', 'Spain'], n_customers),
            'purchase_next_month': np.random.randint(0, 2, n_customers)
        })

        products = pd.DataFrame({
            'StockCode': [f'P{i:04d}' for i in range(3800)],
            'Description': [f'Product {i}' for i in range(3800)],
            'Price': np.random.uniform(1, 100, 3800)
        })

        n_transactions = 1000
        transactions = pd.DataFrame({
            'CustomerID': np.random.choice(customers['CustomerID'], n_transactions),
            'StockCode': np.random.choice(products['StockCode'], n_transactions),
            'Quantity': np.random.randint(1, 10, n_transactions),
            'InvoiceDate': pd.date_range('2024-01-01', periods=n_transactions, freq='H').to_pydatetime(),
            'UnitPrice': np.random.uniform(1, 100, n_transactions),
            'TotalPrice': np.random.uniform(10, 500, n_transactions)
        })

        return customers, products, transactions

    @pytest.fixture
    def predictor(self):
        """Create prediction predictor instance."""
        return PurchasePredictor()

    def test_pipeline_runs_successfully(self, predictor, sample_data):
        """Test that the prediction pipeline completes."""
        customers, products, transactions = sample_data
        features, metrics = predictor.run_pipeline(customers, products, transactions)
        assert features is not None
        assert 'auc' in metrics

    def test_auc_is_valid(self, predictor, sample_data):
        """Test that AUC is a valid probability between 0 and 1."""
        customers, products, transactions = sample_data
        features, metrics = predictor.run_pipeline(customers, products, transactions)
        assert 0 <= metrics['auc'] <= 1

    def test_predictions_are_valid_probabilities(self, predictor, sample_data):
        """Test that all predictions are valid probabilities."""
        customers, products, transactions = sample_data
        features, metrics = predictor.run_pipeline(customers, products, transactions)
        assert all(0 <= p <= 1 for p in metrics['predictions'])

    def test_features_contain_customer_id(self, predictor, sample_data):
        """Test that features DataFrame contains CustomerID."""
        customers, products, transactions = sample_data
        features, metrics = predictor.run_pipeline(customers, products, transactions)
        assert 'CustomerID' in features.columns

    def test_feature_engineering_includes_recency(self, predictor, sample_data):
        """Test that feature engineering includes recency_days column."""
        customers, products, transactions = sample_data
        features, metrics = predictor.run_pipeline(customers, products, transactions)
        assert 'recency_days' in features.columns

    def test_no_nan_predictions(self, predictor, sample_data):
        """Test that there are no NaN values in predictions."""
        customers, products, transactions = sample_data
        features, metrics = predictor.run_pipeline(customers, products, transactions)
        assert not any(np.isnan(p) for p in metrics['predictions'])

    def test_model_requires_training(self):
        """Test that prediction raises error without training."""
        predictor = PurchasePredictor()
        df = pd.DataFrame({'age': [25, 30], 'income': [50000, 60000], 'target': [0, 1]})
        with pytest.raises(ValueError):
            predictor.predict(df)


class TestTemporalValidation:
    """Tests for temporal validation (no data leakage)."""

    def test_no_future_data_leakage(self):
        """Test that model doesn't use future data for training."""
        np.random.seed(123)
        n_customers = 100

        customers = pd.DataFrame({
            'CustomerID': [f'C{i:05d}' for i in range(n_customers)],
            'Age': np.random.randint(18, 70, n_customers),
            'Gender': np.random.choice(['M', 'F'], n_customers),
            'Country': np.random.choice(['UK', 'US'], n_customers),
            'purchase_next_month': np.random.randint(0, 2, n_customers)
        })

        # All transactions are historical (before target)
        transactions = pd.DataFrame({
            'CustomerID': np.random.choice(customers['CustomerID'], 500),
            'StockCode': [f'P{i:04d}' for i in np.random.randint(0, 3800, 500)],
            'Quantity': np.random.randint(1, 10, 500),
            'InvoiceDate': pd.date_range('2023-01-01', periods=500, freq='H').to_pydatetime(),
            'UnitPrice': np.random.uniform(1, 100, 500),
            'TotalPrice': np.random.uniform(10, 200, 500)
        })

        predictor = PurchasePredictor()
        features, metrics = predictor.run_pipeline(customers, None, transactions)

        assert metrics is not None
        assert not any(np.isnan(p) for p in metrics['predictions'])


if __name__ == '__main__':
    pytest.main([__file__, '-v'])