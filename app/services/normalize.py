import pandas as pd
import numpy as np

# Column mappings based on your CSV
DATE_COL = "timestamp"
DESCRIPTION_COL = "description"
DEBIT_COL = "debit"
CREDIT_COL = "credit"
ACCOUNT_ID_COL = "account_id"

def normalize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Rename columns to match pipeline expectations
    df.rename(columns={
        "date": "timestamp",
        "description": "description",
        "amount": "amount"
    }, inplace=True)

    # Parse timestamp
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # Coerce amount
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)

    # Clean description
    df["description"] = df["description"].fillna("").astype(str)

    # Feature flags
    df["is_subscription"] = df["description"].str.contains("NETFLIX|SPOTIFY|APPLE|SUBSCRIPTION", case=False, na=False)
    df["is_salary_week"] = df["description"].str.contains("SALARY|PAYROLL|WAGES|INCOME", case=False, na=False)

    # Rolling features
    df = df.sort_values("timestamp").set_index("timestamp")
    df["rolling_30d_spend"] = df["amount"].rolling("30D").sum()
    df["txn_count_last_30d"] = df["amount"].rolling("30D").count()
    df = df.reset_index()

    return df