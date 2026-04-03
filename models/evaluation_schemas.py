from pydantic import BaseModel, Field
from typing import List, Optional


class DimensionScore(BaseModel):
    score: int = Field(..., ge=1, le=5)
    justification: str


class EvaluationScores(BaseModel):
    specificity: DimensionScore
    internal_consistency: DimensionScore
    escalation_order: DimensionScore
    tone_compliance: DimensionScore
    ethics_compliance: DimensionScore
    clinical_plausibility: DimensionScore
    completeness: DimensionScore


class EvaluationResult(BaseModel):
    scores: EvaluationScores
    total: int = Field(..., ge=0, le=35)
    verdict: str
    top_issues: List[str]
    strongest_point: str


class EvaluationResponse(BaseModel):
    success: bool
    evaluation: Optional[EvaluationResult] = None
    error: Optional[str] = None

    @property
    def passed(self) -> bool:
        return self.evaluation is not None and self.evaluation.verdict == "PASS"