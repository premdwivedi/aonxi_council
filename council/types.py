from typing import List, Optional, Literal
from pydantic import BaseModel, Field

# --- Respondent Types ---

class RespondentOutput(BaseModel):
    role: Literal["Growth", "Risk", "Ops"]
    content: str
    citations: List[str] = Field(description="Snippets of memory used as evidence")

# --- Judge Types ---

class PairwiseVerdict(BaseModel):
    winner_role: Literal["Growth", "Risk", "Ops", "Draw"]
    reasoning: str
    better_evidence_use: Literal["A", "B", "None"]
    better_risk_management: Literal["A", "B", "None"]

class RubricScore(BaseModel):
    evidence_score: int = Field(ge=0, le=10)
    risk_score: int = Field(ge=0, le=10)
    actionability_score: int = Field(ge=0, le=10)
    constraint_score: int = Field(ge=0, le=10)
    reasoning: str

# --- Decision Types ---

class DecisionObject(BaseModel):
    id: str
    prompt: str
    winner_id: Literal["Growth", "Risk", "Ops", "None", "Human_Review_Required"]
    confidence: float = Field(ge=0.0, le=1.0)
    top_3_reasons: List[str]
    risks_identified: List[str]
    required_human_approval: bool
    final_policy_text: str
    citations_used: List[str]

# --- Audit Log Types ---

class AuditLog(BaseModel):
    timestamp: str
    prompt: str
    retrieved_evidence: List[str]
    candidates: List[RespondentOutput]
    judge_scores: List[dict] # Storing flexible dicts for pairwise/rubric outputs
    final_decision: DecisionObject
