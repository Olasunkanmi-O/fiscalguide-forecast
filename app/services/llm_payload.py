def build_insight_payload(user_id, forecast_df, weekly_test, trend, seasonality, regressor_summary):
    forecast = forecast_df.tail(3)[["ds", "yhat", "yhat_lower", "yhat_upper"]].to_dict(orient="records")
    actuals = weekly_test.tail(2)[["ds", "y"]].to_dict(orient="records")
    return {
        "user_id": user_id,
        "forecast": forecast,
        "trend": trend,
        "seasonality": seasonality,
        "regressors": regressor_summary,
        "actuals": actuals,
        "goal": "Generate 3 user-facing insights that explain what’s happening and what actions the user might consider."
    }