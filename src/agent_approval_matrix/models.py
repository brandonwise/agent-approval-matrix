from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


@dataclass
class ToolSpec:
    name: str
    controls: List[str] = field(default_factory=list)
    direction: str = "internal"
    authenticated: bool = False
    network: bool = False
    notes: str = ""


@dataclass
class Manifest:
    name: str
    framework: str
    deployment: str = "dev"
    data_sensitivity: str = "internal"
    tools: List[ToolSpec] = field(default_factory=list)


@dataclass
class ToolAssessment:
    name: str
    normalized_name: str
    decision: str
    score: int
    summary: str
    reasons: List[str] = field(default_factory=list)
    missing_controls: List[str] = field(default_factory=list)
    recommended_controls: List[str] = field(default_factory=list)


@dataclass
class PolicySummary:
    auto_allow: List[str] = field(default_factory=list)
    require_approval: List[str] = field(default_factory=list)
    deny: List[str] = field(default_factory=list)
    rollout_controls: List[str] = field(default_factory=list)


@dataclass
class AuditReport:
    name: str
    framework: str
    deployment: str
    data_sensitivity: str
    overall_decision: str
    overall_score: int
    tools: List[ToolAssessment] = field(default_factory=list)
    policy: PolicySummary = field(default_factory=PolicySummary)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
