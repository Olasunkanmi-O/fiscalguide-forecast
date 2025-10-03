# app/routers/compliance_router.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.services.compliance_service import run_compliance_check

router = APIRouter()

class ComplianceRequest(BaseModel):
    user_id: str
    scope: Optional[str] = "basic"  # could be "basic", "tax", "vat", etc.


@router.post("/compliance")
async def compliance_check(req: ComplianceRequest):
    try:
        result = await run_compliance_check(req.user_id, req.scope)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
