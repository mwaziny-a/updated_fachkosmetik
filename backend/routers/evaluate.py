from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import logging

from services.evaluation_service import EvaluationService
from models.evaluation_schemas import EvaluationResponse

router = APIRouter()
logger = logging.getLogger(__name__)
evaluation_service = EvaluationService()


class EvaluateRequest(BaseModel):
    report: Dict[str, Any]


@router.post(
    "/evaluate",
    response_model=EvaluationResponse,
    summary="Score a completed cosmetic report across 7 quality dimensions",
)
async def evaluate_report(body: EvaluateRequest):
    """
    Accepts a report dict (from /analyze raw_json) and returns
    an automated quality evaluation with scores and verdict.
    """
    if not body.report:
        raise HTTPException(status_code=400, detail="report field is required and cannot be empty.")

    try:
        result = await evaluation_service.evaluate_report(body.report)
        return result
    except Exception as e:
        logger.exception(f"Evaluation error: {e}")
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {e}")