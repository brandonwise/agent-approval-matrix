from agent_approval_matrix.catalog import get_tool_profile, normalize_tool_name


def test_claude_aliases_normalize() -> None:
    assert normalize_tool_name("Bash", "claude") == "exec"
    assert normalize_tool_name("WebSearch", "claude") == "web_search"


def test_openai_aliases_normalize() -> None:
    assert normalize_tool_name("computer_use_preview", "openai") == "computer_use"
    assert normalize_tool_name("file_search", "openai") == "read"


def test_unknown_mcp_prefix_maps_to_mcp() -> None:
    assert normalize_tool_name("mcp__jira_search", "claude") == "mcp"
    assert get_tool_profile("mcp").summary.startswith("Third-party")
