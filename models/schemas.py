from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class InterventionLevel(str, Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    SPECIALIST = "specialist"


class UrgencyLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TreatmentItem(BaseModel):
    treatment_type: str
    product_example: Optional[str] = None
    dosage: Optional[str] = None
    technique: Optional[str] = None
    expected_result: str
    sessions_needed: Optional[str] = None
    intervention_level: str = "medium"


class FaceZone(BaseModel):
    zone_id: str
    zone_name: str
    zone_name_ar: Optional[str] = None
    concern: str
    urgency: str = "medium"
    treatments: List[TreatmentItem] = []
    do_not: Optional[str] = None


class PriorityItem(BaseModel):
    rank: int
    zone_id: str
    reason: str


class CosmeticReport(BaseModel):
    overall_summary: str
    face_zones: List[FaceZone]
    priority_order: List[PriorityItem]
    total_estimated_cost_range: Optional[str] = None
    overall_disclaimer: str


class QualityCheck(BaseModel):
    passed: bool
    score: float = Field(..., ge=0.0, le=1.0)
    issues: List[str]
    face_detected: bool
    face_count: int


class AnalysisResponse(BaseModel):
    success: bool
    quality_check: QualityCheck
    report: Optional[CosmeticReport] = None
    raw_json: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None


# Legacy compat — kept for recommendation engine
class RecommendationItem(BaseModel):
    category: str
    title: str
    description: str
    priority: int = Field(..., ge=1, le=10)
    intervention_level: InterventionLevel
    estimated_impact: str
    notes: Optional[str] = None