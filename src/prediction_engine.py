"""
CommerceIQ Purchase Prediction Engine

Predicts customer purchase likelihood using XGBoost.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import roc_auc_score, classification_report
import xgboost as xgb
import logging
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class PurchasePredictor:
    """XGBoost-based purchase prediction engine."""

    def __init__(
        self,
        n_estimators: int = 100,
        max_depth: int = 6,
        learning_rate: float = 0.1,
        random_state: int = 42
    ):
        """
        Initialize the purchase predictor.

        Args:
            n_estimators: Number of boosting rounds
            max_depth: Maximum tree depth
            learning_rate: Learning rate for boosting
            random_state: Random seed for reproducibility
        """
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.learning_rate = learning_rate
        self.random_state = random_state

        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = None

    def prepare_features(
        self,
        customers_df: pd.DataFrame,
        products_df: pd.DataFrame,
        transactions_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Prepare features for prediction.

        Args:
            customers_df: Customer data
            products_df: Product data
            transactions_df: Transaction history

        Returns:
            Feature DataFrame with encoded categorical values
        """
        logger.info("Preparing features...")

        # Aggregate transaction features
        cust_agg = transactions_df.groupby('CustomerID').agg({
            'TotalPrice': ['sum', 'mean', 'count'],
            'InvoiceDate': ['min', 'max'],
            'StockCode': 'nunique'
        }).reset_index()

        # Flatten column names
        cust_agg.columns = ['CustomerID', 'total_spent', 'avg_order_value',
                           'num_orders', 'first_order', 'last_order', 'num_products']

        # Calculate recency
        reference_date = transactions_df['InvoiceDate'].max()
        cust_agg['recency_days'] = (reference_date - cust_agg['last_order']).dt.days

        # Calculate frequency
        cust_agg['frequency'] = cust_agg['num_orders']

        # Monetary
        cust_agg['monetary'] = cust_agg['total_spent']

        # Merge with customer data
        features = customers_df.merge(cust_agg, on='CustomerID', how='left')

        # Encode categorical columns
        categorical_cols = features.select_dtypes(include=['object']).columns.tolist()
        categorical_cols = [c for c in categorical_cols if c not in ['CustomerID', 'target']]

        for col in categorical_cols:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
                features[col] = self.label_encoders[col].fit_transform(features[col].astype(str))
            else:
                features[col] = features[col].astype(str).map(
                    lambda x: self.label_encoders[col].transform([x])[0]
                    if x in self.label_encoders[col].classes_ else -1
                )

        # Fill missing values
        features = features.fillna(0)

        return features

    def train(
        self,
        train_df: pd.DataFrame,
        target_col: str = 'purchase_next_month'
    ) -> 'PurchasePredictor':
        """
        Train the purchase prediction model.

        Args:
            train_df: Training DataFrame with features and target
            target_col: Name of target column

        Returns:
            self
        """
        logger.info("Training purchase prediction model...")

        # Separate features and target - exclude non-numeric and ID columns
        exclude_cols = ['CustomerID', 'Segment', target_col]
        feature_cols = [c for c in train_df.columns
                       if c not in exclude_cols and train_df[c].dtype in ['int64', 'float64', 'int32', 'float32']]
        self.feature_names = feature_cols

        X = train_df[feature_cols].fillna(0)
        y = train_df[target_col]

        # Scale features
        X_scaled = self.scaler.fit_transform(X)

        # Train XGBoost model
        self.model = xgb.XGBClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            learning_rate=self.learning_rate,
            random_state=self.random_state,
            eval_metric='logloss',
            use_label_encoder=False
        )

        self.model.fit(X_scaled, y)

        logger.info("Model training complete!")
        return self

    def predict(
        self,
        df: pd.DataFrame,
        proba: bool = True
    ) -> np.ndarray:
        """
        Make purchase predictions.

        Args:
            df: DataFrame with features
            proba: If True, return probabilities; else return class labels

        Returns:
            Predictions array
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")

        feature_cols = self.feature_names
        X = df[feature_cols].fillna(0)
        X_scaled = self.scaler.transform(X)

        if proba:
            return self.model.predict_proba(X_scaled)[:, 1]
        else:
            return self.model.predict(X_scaled)

    def evaluate(
        self,
        test_df: pd.DataFrame,
        target_col: str = 'purchase_next_month'
    ) -> Dict:
        """
        Evaluate model performance.

        Args:
            test_df: Test DataFrame
            target_col: Name of target column

        Returns:
            Dictionary with metrics
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")

        predictions = self.predict(test_df, proba=True)
        actual = test_df[target_col]

        auc = roc_auc_score(actual, predictions)

        return {
            'auc': auc,
            'predictions': predictions,
            'actual': actual.values
        }

    def run_pipeline(
        self,
        customers_df: pd.DataFrame,
        products_df: pd.DataFrame,
        transactions_df: pd.DataFrame,
        target_col: str = 'purchase_next_month'
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Run the complete prediction pipeline.

        Args:
            customers_df: Customer data
            products_df: Product data
            transactions_df: Transaction history
            target_col: Target column name

        Returns:
            Predictions DataFrame and metrics dict
        """
        # Prepare features
        features = self.prepare_features(customers_df, products_df, transactions_df)

        # Split data
        train_size = int(len(features) * 0.8)
        train_df = features.iloc[:train_size].copy()
        test_df = features.iloc[train_size:].copy()

        # Train model
        self.train(train_df, target_col)

        # Evaluate
        metrics = self.evaluate(test_df, target_col)

        return features, metrics


def run_pipeline():
    """Run a demonstration of the prediction engine."""
    logger.info("Running Purchase Prediction Engine demonstration...")

    # Create sample data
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

    # Generate transactions
    n_transactions = 1000
    transactions = pd.DataFrame({
        'CustomerID': np.random.choice(customers['CustomerID'], n_transactions),
        'StockCode': np.random.choice(products['StockCode'], n_transactions),
        'Quantity': np.random.randint(1, 10, n_transactions),
        'InvoiceDate': pd.date_range('2024-01-01', periods=n_transactions, freq='H').to_pydatetime(),
        'UnitPrice': np.random.uniform(1, 100, n_transactions),
        'TotalPrice': np.random.uniform(10, 500, n_transactions)
    })

    # Run prediction
    predictor = PurchasePredictor()
    predictions, metrics = predictor.run_pipeline(customers, products, transactions)

    print(f"\nModel AUC: {metrics['auc']:.3f}")

    # Save predictions
    import pathlib
    reports_dir = pathlib.Path(__file__).parent.parent / 'reports'
    reports_dir.mkdir(exist_ok=True)
    predictions.to_csv(reports_dir / 'predictions.csv', index=False)
    logger.info("Purchase prediction complete!")