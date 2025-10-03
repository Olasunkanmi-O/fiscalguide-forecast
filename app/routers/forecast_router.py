# app/routers/forecast_router.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import pandas as pd
from app.services.pipeline import fetch_user_transactions, run_forecast_pipeline
from app.services.normalize import normalize_transactions
from app.llm.llm_client import call_llm  # async LLM call

router = APIRouter()

class ForecastRequest(BaseModel):
    user_id: int
    forecast_days: Optional[int] = 7

@router.post("/")
async def forecast_endpoint(req: ForecastRequest):
    # Step 1: Fetch raw transactions
    try:
        raw_df = fetch_user_transactions(req.user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch transactions: {e}")

    if raw_df.empty:
        raise HTTPException(status_code=404, detail="No transactions found for this user")

    # Step 2: Normalize
    df = normalize_transactions(raw_df)

    # Step 3: Decide rolling vs forecast
    min_txns = 20  # threshold
    use_full_forecast = len(df) >= min_txns

    if not use_full_forecast:
        # Ensure timestamp
        if "timestamp" not in df.columns:
            if "ds" in df.columns:
                df["timestamp"] = pd.to_datetime(df["ds"])
            else:
                df["timestamp"] = pd.date_range(end=pd.Timestamp.today(), periods=len(df))

        df = df.set_index("timestamp")
        df.index = pd.to_datetime(df.index)

        # Rolling spend
        recent_avg = df["amount"].rolling("14D").mean().dropna()
        recent_avg = recent_avg.iloc[-1] if not recent_avg.empty else 0.0

        # Build payload for LLM
        insight_payload = {
            "user_id": req.user_id,
            "insight_type": "rolling_average",
            "rolling_average": round(recent_avg, 2)
        }

        try:
            llm_response = await call_llm(insight_payload)
        except Exception as e:
            print(f"⚠️ LLM call failed for user {req.user_id}: {e}")
            llm_response = (
                f"Not enough data for a reliable {req.forecast_days}-day forecast. "
                f"Showing 14-day rolling average instead: £{recent_avg:.2f}."
            )

        return {
            "user_id": req.user_id,
            "insight_type": "rolling_average",
            "message": llm_response,
            "rolling_average": round(recent_avg, 2)
        }

    # Step 4: Full forecast pipeline
    try:
        forecast_payload = run_forecast_pipeline(req.user_id)
    except Exception as e:
        return {
            "user_id": req.user_id,
            "insight_type": "error",
            "message": f"Forecast calculation failed: {e}",
            "rolling_average": 0
        }

    # Step 5: LLM summarization of forecast
    try:
        insight_payload = {
            "user_id": req.user_id,
            "insight_type": "forecast",
            **forecast_payload
        }
        llm_response = await call_llm(insight_payload)
    except Exception as e:
        print(f"⚠️ LLM call failed for user {req.user_id}: {e}")
        llm_response = "Forecast generated. Check details in the payload."

    insight_payload["message"] = llm_response
    return insight_payload
