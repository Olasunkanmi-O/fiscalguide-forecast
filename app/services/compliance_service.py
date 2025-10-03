# app/services/compliance_service.py
import pandas as pd
from app.services.pipeline import fetch_user_transactions
from app.services.llm_service import analyze_compliance  # will use LLM

async def run_compliance_check(user_id: str, scope: str):
    """
    Entry point for compliance checks.
    """
    txns = await fetch_user_transactions(user_id)
    df = pd.DataFrame(txns)

    if df.empty:
        return {"status": "no_data", "message": "No transactions available"}

    # For now, just pass to LLM for placeholder analysis
    summary = await analyze_compliance(df, scope)

    return {
        "status": "ok",
        "scope": scope,
        "summary": summary
    }
