from typing import List

from agent_approval_matrix.models import AuditReport, ToolAssessment


def _render_tool(assessment: ToolAssessment) -> str:
    lines: List[str] = [
        f"- **{assessment.name}** → `{assessment.decision}` (score: {assessment.score})",
        f"  - normalized as `{assessment.normalized_name}`",
        f"  - {assessment.summary}",
    ]
    for reason in assessment.reasons:
        lines.append(f"  - {reason}")
    if assessment.missing_controls:
        lines.append("  - missing controls: " + ", ".join(assessment.missing_controls))
    lines.append("  - recommended controls: " + ", ".join(assessment.recommended_controls))
    return "\n".join(lines)


def render_markdown(report: AuditReport) -> str:
    tool_sections = "\n".join(_render_tool(item) for item in report.tools)
    return f"""# agent-approval-matrix report

## Overview

- Agent: `{report.name}`
- Framework: `{report.framework}`
- Deployment: `{report.deployment}`
- Data sensitivity: `{report.data_sensitivity}`
- Overall decision: `{report.overall_decision}`
- Highest risk score: `{report.overall_score}`

## Tool decisions

{tool_sections}

## Suggested rollout policy

- Auto-allow: {', '.join(report.policy.auto_allow) or 'none'}
- Require approval: {', '.join(report.policy.require_approval) or 'none'}
- Deny until fixed: {', '.join(report.policy.deny) or 'none'}
- Baseline controls: {', '.join(report.policy.rollout_controls) or 'none'}
"""
