# app/llm/llm_client.py
import os
import logging
from openai import AsyncOpenAI
from dotenv import load_dotenv
import json
import pandas as pd

load_dotenv()
logger = logging.getLogger(__name__)

client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

async def call_llm(payload: dict) -> str:
    """
    Takes the forecast payload (or rolling average fallback) and generates a user-friendly English insight.
    """
    # Build prompt depending on whether it's a rolling average or full forecast
    if payload.get("insight_type") == "rolling_average":
        prompt = (
            f"You are a financial assistant. The user's transaction history is insufficient "
            f"to produce a forecast. However, the recent 14-day average spending is £{payload['rolling_average']:.2f}. "
            f"Provide a concise insight and recommendation for the user in plain English."
        )
    else:
        # full forecast payload
        forecast_summary = json.dumps(payload["forecast"], indent=2)
        prompt = (
            f"You are a financial assistant. Here is the user's weekly cashflow forecast:\n"
            f"{forecast_summary}\n\n"
            f"Trend: {payload['trend']}\n"
            f"Seasonality: {payload['seasonality']}\n"
            f"Regressors: {payload['regressors']}\n"
            f"Actuals: {json.dumps(payload['actuals'], indent=2)}\n\n"
            f"Provide a concise summary in plain English and actionable insights for the user."
        )

    try:
        messages = [{"role": "user", "content": prompt}]
        response = await client.chat.completions.create(
            model="openai.gpt-oss-120b-1:0",
            messages=messages,
            temperature=0.3,
            max_tokens=512
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"❌ LLM call failed: {e}")
        return "LLM inference failed."



async def analyze_compliance(df: pd.DataFrame, scope: str) -> str:
    """
    Placeholder compliance analysis using LLM.
    Later we’ll add rule-based + anomaly detection here.
    """
    sample = df.head(10).to_dict(orient="records")  # keep payload light

    prompt = f"""
    You are a compliance assistant. Review these transactions:
    {sample}

    Scope: {scope}.
    Provide a short compliance-related note (e.g. VAT issues, deductible hints, missing receipts).
    """

    response = await openai.ChatCompletion.acreate(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a compliance analyst."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
    )

    return response.choices[0].message["content"]
