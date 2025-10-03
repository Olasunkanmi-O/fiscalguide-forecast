import pandas as pd
from sqlalchemy import create_engine
from app.services.normalize import normalize_transactions
from app.services.forecast import prepare_weekly_cashflow, forecast_cashflow
from app.services.llm_payload import build_insight_payload



# Database connection
engine = create_engine("postgresql://postgres:Ola$unkanmi12@localhost/fiscalguide")

# User to process
user_id = 39

def fetch_user_transactions(user_id: int) -> pd.DataFrame:
    query = f"""
        SELECT date, description, amount
        FROM transactions
        WHERE user_id = {user_id}
        ORDER BY date ASC
    """
    return pd.read_sql(query, engine)

def run_forecast_pipeline(user_id: int):
    # Step 1: Load and normalize
    raw_df = fetch_user_transactions(user_id)
    df = normalize_transactions(raw_df)

    # Step 2: Split for validation
    print(f"\n📊 Total transactions for user {user_id}: {len(df)}")
    print(f"Date range: {df['timestamp'].min()} → {df['timestamp'].max()}")

    if (df["timestamp"].max() - df["timestamp"].min()).days < 90:
        split_date = df["timestamp"].min() + pd.Timedelta(days=14)  # use first 2 weeks as train
    else:
        split_date = df["timestamp"].max() - pd.Timedelta(days=90)

    train_df = df[df["timestamp"] <= split_date]
    test_df = df[df["timestamp"] > split_date]

    # Step 3: Weekly aggregation
    weekly_train = prepare_weekly_cashflow(train_df)
    weekly_test = prepare_weekly_cashflow(test_df)
    print("\n🔍 Weekly training data:")
    print(weekly_train.tail())
    print(f"Total rows: {len(weekly_train)}")

    # Step 4: Forecast
    # Step 4: Forecast or fallback to rolling average
    if len(weekly_train.dropna()) < 4:
        print("⚠️ Not enough weekly data to generate a reliable forecast.")

        # Compute rolling average from recent transactions
        recent_avg = df["amount"].rolling("14D", on="timestamp").mean().dropna().iloc[-1] if not df.empty else 0.0

        print(f"📊 Showing 14-day rolling average instead: £{recent_avg:.2f}")

        payload = {
            "user_id": user_id,
            "insight_type": "rolling_average",
            "rolling_average": round(recent_avg, 2),
            "message": "We don’t yet have enough data to generate a forecast, but here’s your recent spending average based on the last 14 days."
        }

        print("\n🧠 Insight payload:")
        print(payload)
        return payload
    else:
        forecast_df = forecast_cashflow(weekly_train, periods=len(weekly_test))



    # Step 5: Build insight payload
    trend = "downward"
    seasonality = {"peak_months": ["December", "March"], "low_months": ["August", "October"]}
    regressor_summary = {
        "txn_count_last_30d": "positive correlation",
        "rolling_30d_spend": "negative correlation",
        "is_salary_week": "spikes cash flow",
        "is_subscription": "drains cash flow"
    }

    payload = build_insight_payload(user_id, forecast_df, weekly_test, trend, seasonality, regressor_summary)

    # Step 6: Log output
    print(f"\n📈 Forecast for user {user_id}:")
    print(forecast_df.tail(3))
    print("\n🧠 Insight payload:")
    print(payload)

    return payload

if __name__ == "__main__":
    run_forecast_pipeline(user_id)