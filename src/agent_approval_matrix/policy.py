from typing import Iterable, List, Set

from agent_approval_matrix.catalog import get_tool_profile, normalize_tool_name
from agent_approval_matrix.models import (
    AuditReport,
    Manifest,
    PolicySummary,
    ToolAssessment,
    ToolSpec,
)

PRODUCTION_DEPLOYMENTS = {"prod", "production"}
SENSITIVE_DATA = {"restricted", "secret"}
EXTERNAL_DIRECTIONS = {"external", "public", "third_party"}


def assess_tool(manifest: Manifest, tool: ToolSpec) -> ToolAssessment:
    normalized_name = normalize_tool_name(tool.name, manifest.framework)
    profile = get_tool_profile(normalized_name)
    controls = {item.lower().strip() for item in tool.controls}
    recommended_controls: Set[str] = set(profile.recommended_controls)
    score = profile.base_score
    reasons: List[str] = [profile.summary]

    if (
        manifest.deployment.lower() in PRODUCTION_DEPLOYMENTS
        and normalized_name not in {"read", "web_fetch", "web_search"}
    ):
        score += 8
        reasons.append("Production deployment raises the bar for side effects.")

    if (
        manifest.data_sensitivity.lower() in SENSITIVE_DATA
        and normalized_name
        in {"message", "browser", "computer_use", "mcp", "exec", "code_interpreter"}
    ):
        score += 8
        reasons.append("Sensitive data increases the blast radius for this capability.")

    if tool.direction.lower() in EXTERNAL_DIRECTIONS:
        score += 10
        reasons.append("The tool crosses an external boundary.")
        recommended_controls.update(["rate_limit", "data_minimization"])

    if tool.network:
        score += 6
        reasons.append("Network access expands the risk surface.")

    if tool.authenticated and normalized_name in {"browser", "computer_use", "mcp"}:
        score += 8
        reasons.append("Authenticated context means the agent can act with live authority.")

    if (
        normalized_name in {"write", "edit"}
        and manifest.deployment.lower() in PRODUCTION_DEPLOYMENTS
    ):
        recommended_controls.add("rollback")

    if normalized_name in {"exec", "code_interpreter"}:
        recommended_controls.update(["artifact_review", "time_limit"])

    hard_missing = [item for item in profile.hard_controls if item not in controls]
    soft_missing = [item for item in profile.soft_controls if item not in controls]
    if hard_missing:
        score += 20 * len(hard_missing)
        reasons.append("Critical controls are missing: " + ", ".join(hard_missing) + ".")
    if soft_missing:
        score += 8 * len(soft_missing)
        reasons.append("Recommended audit controls are missing: " + ", ".join(soft_missing) + ".")

    missing_controls = sorted(set(hard_missing + soft_missing))
    recommended_controls.update(profile.hard_controls)
    recommended_controls.update(profile.soft_controls)

    if normalized_name == "unknown":
        reasons.append("Unknown tools should not auto-run until someone classifies them.")

    if hard_missing or score >= 80:
        decision = "deny"
    elif score >= 30 or soft_missing:
        decision = "approve"
    else:
        decision = "allow"

    return ToolAssessment(
        name=tool.name,
        normalized_name=normalized_name,
        decision=decision,
        score=score,
        summary=profile.summary,
        reasons=reasons,
        missing_controls=missing_controls,
        recommended_controls=sorted(recommended_controls),
    )


def build_policy_summary(assessments: Iterable[ToolAssessment]) -> PolicySummary:
    auto_allow: List[str] = []
    require_approval: List[str] = []
    deny: List[str] = []
    rollout_controls: List[str] = []

    for assessment in assessments:
        if assessment.decision == "allow":
            auto_allow.append(assessment.name)
        elif assessment.decision == "approve":
            require_approval.append(assessment.name)
        else:
            deny.append(assessment.name)
        for control in assessment.recommended_controls:
            if control not in rollout_controls:
                rollout_controls.append(control)

    return PolicySummary(
        auto_allow=auto_allow,
        require_approval=require_approval,
        deny=deny,
        rollout_controls=rollout_controls,
    )


def audit_manifest(manifest: Manifest) -> AuditReport:
    assessments = [assess_tool(manifest, tool) for tool in manifest.tools]
    overall_score = max((item.score for item in assessments), default=0)
    decisions = {item.decision for item in assessments}
    if "deny" in decisions:
        overall_decision = "deny"
    elif "approve" in decisions:
        overall_decision = "approve"
    else:
        overall_decision = "allow"

    return AuditReport(
        name=manifest.name,
        framework=manifest.framework,
        deployment=manifest.deployment,
        data_sensitivity=manifest.data_sensitivity,
        overall_decision=overall_decision,
        overall_score=overall_score,
        tools=assessments,
        policy=build_policy_summary(assessments),
    )
