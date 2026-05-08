from agent_approval_matrix.models import Manifest, ToolSpec
from agent_approval_matrix.policy import assess_tool, audit_manifest


def test_low_risk_read_is_allow() -> None:
    manifest = Manifest(
        name="reader",
        framework="openclaw",
        tools=[ToolSpec(name="read", controls=["audit_log"])],
    )
    assessment = assess_tool(manifest, manifest.tools[0])
    assert assessment.decision == "allow"


def test_exec_without_guardrails_is_deny() -> None:
    manifest = Manifest(
        name="runner",
        framework="openclaw",
        deployment="prod",
        tools=[ToolSpec(name="exec", controls=["audit_log"])],
    )
    assessment = assess_tool(manifest, manifest.tools[0])
    assert assessment.decision == "deny"
    assert "allowlist" in assessment.missing_controls
    assert "sandbox" in assessment.missing_controls


def test_message_with_approval_is_still_approve_not_deny() -> None:
    manifest = Manifest(
        name="notifier",
        framework="openclaw",
        deployment="prod",
        data_sensitivity="restricted",
        tools=[
            ToolSpec(
                name="message",
                direction="external",
                controls=["human_approval", "audit_log", "rate_limit"],
            )
        ],
    )
    report = audit_manifest(manifest)
    assert report.overall_decision == "approve"
    assert report.policy.require_approval == ["message"]
