from prophet import Prophet
import pandas as pd

def prepare_weekly_cashflow(df):
    df = df.copy()
    df["week"] = df["timestamp"].dt.to_period("W").apply(lambda r: r.start_time)
    weekly_df = df.groupby("week").agg({
        "amount": "sum",
        "is_subscription": "sum",
        "is_salary_week": "sum",
        "rolling_30d_spend": "mean",
        "txn_count_last_30d": "mean"
    }).reset_index()

    weekly_df.columns = ["ds", "y", "subs", "salary", "rolling_spend", "txn_count"]
    return weekly_df

def forecast_cashflow(df, periods=12):
    model = Prophet()
    model.add_regressor("subs")
    model.add_regressor("salary")
    model.add_regressor("rolling_spend")
    model.add_regressor("txn_count")

    model.fit(df)

    future = model.make_future_dataframe(periods=periods, freq="W")
    future = future.merge(df[["ds", "subs", "salary", "rolling_spend", "txn_count"]], on="ds", how="left")
    future.ffill(inplace=True)

    forecast = model.predict(future)
    return forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]]