"""EvoPay API schema definitions.

Defines Pydantic models for authentication, risk scoring, attack simulation,
incident triage, and analytics payloads passed across subsystem boundaries.
"""

from pydantic import BaseModel
from typing import Any


class HealthResponse(BaseModel):
    """Health check response schema."""
    status: str
    service: str


class AuthRequest(BaseModel):
    """User registration and authentication credentials."""
    email: str
    password: str
    display_name: str | None = None


class UserResponse(BaseModel):
    """Authenticated user profile representation."""
    id: str
    email: str
    display_name: str


class ActionRequest(BaseModel):
    """Generic action dispatch payload."""
    action: str


class AttackGenerateRequest(BaseModel):
    """Parameters for synthetic Red Team attack generation."""
    strategy: str = "Composite Attack"
    attack_type: str | None = None
    generation: int = 1


class AttackEvolveRequest(BaseModel):
    """Target attack identifier for genetic mutation."""
    attack_id: str


class ThreatPatternRequest(BaseModel):
    """Catalog item definition for emerging threat vectors."""
    name: str
    description: str
    severity: str = "MEDIUM"


class InvestigationRequest(BaseModel):
    """Contextual entity or transaction payload for automated deep-dive triage."""
    entity_id: str | None = None
    transaction_id: str | None = None
    transaction: dict[str, Any] | None = None
    network: dict[str, Any] | None = None
    notes: str = "Manual investigation opened"


class SimulationStartRequest(BaseModel):
    """Adversarial simulation execution parameters."""
    attack_id: str | None = None


class DefenseAdaptRequest(BaseModel):
    """Model adaptation trigger following confirmed defense blind spot."""
    pattern: str = "DEFENSE BLIND SPOT"


class IncidentActionRequest(BaseModel):
    """Incident status transition payload."""
    status: str


class RiskAnalysisResponse(BaseModel):
    """Composite 4-signal risk breakdown and policy recommendation."""
    risk_score: int
    classification: str
    signals: dict[str, Any]
    reasons: list[str]
    recommended_action: str


class InvestigatorResponse(BaseModel):
    """Automated root-cause finding with supporting evidence."""
    finding: str
    evidence: list[str]
    risk: str
    attack_type: str
    recommended_action: str
    risk_score: int
    signals: dict[str, Any]
    analysis_mode: str


class TransactionResponse(BaseModel):
    """Payment transaction entity representation."""
    id: str
    customer_id: str
    merchant_id: str
    amount: int
    location: str
    payment_method: str
    risk_score: int
    status: str
    device_id: str
    created_at: str
    synthetic: bool = True


class IncidentResponse(BaseModel):
    """Flagged fraud incident requiring analyst verification or intervention."""
    id: str
    title: str
    severity: str
    status: str
    created_at: str
    transaction_id: str | None = None
    attack_id: str | None = None
    risk_score: int | None = None
    reasons: str | list[str] | None = None
    synthetic: bool = True


class AttackResponse(BaseModel):
    """Synthetic attack campaign metadata and evasion efficacy."""
    id: str
    name: str
    severity: str
    status: str
    accounts: int
    devices: int
    merchants: int
    transactions: int
    created_at: str
    attack_type: str | None = None
    attack_score: int | None = None
    detection_score: int | None = None
    evasion_success: int | bool | None = None
    generation: int | None = 1
    synthetic: bool = True


class SimulationResponse(BaseModel):
    """Red vs. Blue Team simulation run progress and detection score."""
    id: str
    status: str
    stage: int
    detection_score: float | None
    created_at: str
    attack_id: str | None = None


class AnalyticsResponse(BaseModel):
    """High-level platform telemetry and defensive performance metrics."""
    mean_detection_score: float | None
    false_positive_rate: float | None
    average_response_time: float | None
    daily_events: list[dict[str, Any]]
    model_version: str | None = None


class NetworkResponse(BaseModel):
    """Graph structure containing nodes and shared link relationships."""
    nodes: list[dict[str, Any]]
    relationships: list[dict[str, Any]]


class DefenseAdaptResponse(BaseModel):
    """Defensive adaptation delta before and after rule hardening."""
    before_detection_score: float | None
    after_detection_score: float | None
    model_version: str | None
    pattern: str


class AuditEventResponse(BaseModel):
    """Tamper-evident log entry for compliance and auditability."""
    id: int
    event_type: str
    entity_id: str
    details: str
    created_at: str


class ModelVersionResponse(BaseModel):
    """Trained model snapshot and evaluation metrics."""
    id: int
    version: str
    training_samples: int
    precision: float
    recall: float
    f1: float
    created_at: str


class DashboardResponse(BaseModel):
    """Aggregated dashboard telemetry payload for landing view."""
    metrics: dict[str, Any]
    transactions: list[TransactionResponse]
    incidents: list[IncidentResponse]
