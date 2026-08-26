"""
Engagement feature engineering for the sampled KKBox user set.

Builds per-user features from members_sample.csv, transactions_sample.csv,
and user_logs_sample.csv — the inputs to both the K-means segmentation
(notebook 02) and the churn model (notebook 03).

Fill this in as you work through the notebooks; suggested features:

  Recency      - days since last listening session (from user_logs)
  Frequency    - active days per month (from user_logs)
  Depth        - avg songs played, unique songs, seconds listened per session
  Skip rate    - skipped songs / total songs played
  Plan value   - current plan price, payment method (from transactions)
  Auto-renew   - is_auto_renew flag (from transactions)
  Tenure       - days since registration (from members)
"""

import pandas as pd
from pathlib import Path

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"


def load_processed():
    members = pd.read_csv(PROCESSED_DIR / "members_sample.csv")
    transactions = pd.read_csv(PROCESSED_DIR / "transactions_sample.csv")
    user_logs = pd.read_csv(PROCESSED_DIR / "user_logs_sample.csv")
    train = pd.read_csv(PROCESSED_DIR / "train_sample.csv")
    return members, transactions, user_logs, train


def build_engagement_features(user_logs: pd.DataFrame) -> pd.DataFrame:
    """TODO: aggregate user_logs to one row per user (recency, frequency, depth)."""
    raise NotImplementedError


def build_transaction_features(transactions: pd.DataFrame) -> pd.DataFrame:
    """TODO: aggregate transactions to one row per user (plan value, auto-renew)."""
    raise NotImplementedError
