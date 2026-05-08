from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class ToolProfile:
    name: str
    base_score: int
    summary: str
    hard_controls: List[str] = field(default_factory=list)
    soft_controls: List[str] = field(default_factory=list)
    recommended_controls: List[str] = field(default_factory=list)


FRAMEWORK_ALIASES: Dict[str, Dict[str, str]] = {
    "openclaw": {
        "read": "read",
        "write": "write",
        "edit": "edit",
        "apply_patch": "edit",
        "exec": "exec",
        "browser": "browser",
        "message": "message",
        "web_fetch": "web_fetch",
        "web_search": "web_search",
        "memory_search": "read",
        "memory_get": "read",
        "sessions_spawn": "delegate",
        "sessions_send": "delegate",
        "subagents": "delegate",
        "image_generate": "generate",
        "video_generate": "generate",
    },
    "claude": {
        "read": "read",
        "write": "write",
        "edit": "edit",
        "multiedit": "edit",
        "bash": "exec",
        "websearch": "web_search",
        "webfetch": "web_fetch",
        "task": "delegate",
    },
    "openai": {
        "web_search_preview": "web_search",
        "web_search": "web_search",
        "file_search": "read",
        "computer_use_preview": "computer_use",
        "computer_use": "computer_use",
        "code_interpreter": "code_interpreter",
        "image_generation": "generate",
    },
}


TOOL_PROFILES: Dict[str, ToolProfile] = {
    "read": ToolProfile(
        name="read",
        base_score=8,
        summary="Internal read-only capability.",
        recommended_controls=["audit_log"],
    ),
    "web_fetch": ToolProfile(
        name="web_fetch",
        base_score=12,
        summary="Public web retrieval with low side effects.",
        recommended_controls=["audit_log"],
    ),
    "web_search": ToolProfile(
        name="web_search",
        base_score=14,
        summary="Search capability with external retrieval.",
        recommended_controls=["audit_log"],
    ),
    "write": ToolProfile(
        name="write",
        base_score=28,
        summary="Local write capability.",
        soft_controls=["audit_log"],
        recommended_controls=["rollback"],
    ),
    "edit": ToolProfile(
        name="edit",
        base_score=30,
        summary="Local code or content edits.",
        soft_controls=["audit_log"],
        recommended_controls=["rollback"],
    ),
    "exec": ToolProfile(
        name="exec",
        base_score=48,
        summary="Shell or command execution.",
        hard_controls=["sandbox", "allowlist"],
        soft_controls=["audit_log"],
        recommended_controls=["dry_run"],
    ),
    "browser": ToolProfile(
        name="browser",
        base_score=40,
        summary="Authenticated or stateful browser automation.",
        hard_controls=["human_approval"],
        soft_controls=["audit_log"],
        recommended_controls=["session_recording"],
    ),
    "computer_use": ToolProfile(
        name="computer_use",
        base_score=46,
        summary="General computer control with wide side-effect potential.",
        hard_controls=["human_approval"],
        soft_controls=["audit_log"],
        recommended_controls=["session_recording"],
    ),
    "message": ToolProfile(
        name="message",
        base_score=42,
        summary="External communications or posting capability.",
        hard_controls=["human_approval"],
        soft_controls=["audit_log"],
        recommended_controls=["rate_limit"],
    ),
    "delegate": ToolProfile(
        name="delegate",
        base_score=24,
        summary="Spawns or routes work to other agents.",
        soft_controls=["audit_log"],
        recommended_controls=["task_scope"],
    ),
    "code_interpreter": ToolProfile(
        name="code_interpreter",
        base_score=42,
        summary="Sandboxed code execution.",
        hard_controls=["sandbox"],
        soft_controls=["audit_log"],
        recommended_controls=["artifact_review"],
    ),
    "generate": ToolProfile(
        name="generate",
        base_score=22,
        summary="Generative output creation with low direct side effects.",
        soft_controls=["audit_log"],
        recommended_controls=["human_review"],
    ),
    "mcp": ToolProfile(
        name="mcp",
        base_score=44,
        summary="Third-party tool or server access with delegated permissions.",
        hard_controls=["auth_scope"],
        soft_controls=["audit_log"],
        recommended_controls=["vendor_review"],
    ),
    "unknown": ToolProfile(
        name="unknown",
        base_score=40,
        summary="Unknown capability; treat with caution.",
        hard_controls=["human_approval"],
        soft_controls=["audit_log"],
        recommended_controls=["tool_review"],
    ),
}


def normalize_tool_name(tool_name: str, framework: str) -> str:
    normalized_framework = framework.lower().strip()
    raw = tool_name.lower().strip()
    aliases = FRAMEWORK_ALIASES.get(normalized_framework, {})
    if raw in aliases:
        return aliases[raw]
    if raw.startswith("mcp__") or raw.startswith("mcp:"):
        return "mcp"
    if any(token in raw for token in ["bash", "shell", "command", "exec"]):
        return "exec"
    if any(token in raw for token in ["browser", "computer_use", "computer-use"]):
        return "computer_use"
    if any(token in raw for token in ["message", "email", "slack", "discord", "telegram", "post"]):
        return "message"
    if any(token in raw for token in ["fetch", "crawl"]):
        return "web_fetch"
    if "search" in raw:
        return "web_search"
    if any(token in raw for token in ["read", "file_search"]):
        return "read"
    if any(token in raw for token in ["write", "create"]):
        return "write"
    if any(token in raw for token in ["edit", "patch"]):
        return "edit"
    return raw if raw in TOOL_PROFILES else "unknown"


def get_tool_profile(tool_name: str) -> ToolProfile:
    return TOOL_PROFILES.get(tool_name, TOOL_PROFILES["unknown"])
