from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class AuditRequest(BaseModel):
    url: str = Field(..., description="Target business website URL to audit")
    business_name: Optional[str] = Field(None, description="Optional business name")
    industry: Optional[str] = Field(None, description="Optional industry context")
    api_key: Optional[str] = Field(None, description="Optional custom Groq/xAI API key")

class EvidenceItem(BaseModel):
    check_id: str
    check_name: str
    status: str  # "PASS", "FAIL", "WARNING"
    score_earned: float
    max_score: float
    summary: str
    evidence_detail: str
    exact_code_found: Optional[str] = None
    expected_code: Optional[str] = None
    affected_page: str

class ScoreCategory(BaseModel):
    name: str
    score: float
    max_score: float
    weight_percentage: float
    summary: str

class PrioritizedFix(BaseModel):
    id: int
    title: str
    category: str
    impact: str  # "HIGH", "MEDIUM", "LOW"
    effort: str  # "LOW", "MEDIUM", "HIGH"
    priority_score: float
    plain_explanation: str
    jargon_explained: Optional[str] = None
    copy_paste_fix: str
    code_language: str = "json"

class AuditReport(BaseModel):
    report_id: str
    timestamp: str
    target_url: str
    business_name: str
    industry: str
    overall_score: float
    visibility_grade: str  # "A+", "A", "B", "C", "D", "F"
    categories: List[ScoreCategory]
    evidence: List[EvidenceItem]
    prioritized_fixes: List[PrioritizedFix]
    llm_benchmark: Dict[str, Any]
    copy_paste_ready: Dict[str, str]

class SampleReportSummary(BaseModel):
    report_id: str
    business_name: str
    target_url: str
    overall_score: float
    visibility_grade: str
    timestamp: str
