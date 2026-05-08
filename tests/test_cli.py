import json
from pathlib import Path

from agent_approval_matrix.cli import main


def test_cli_writes_reports(tmp_path: Path) -> None:
    fixture = Path("examples/claude-research-bot.yaml")
    output = tmp_path / "report.json"
    markdown = tmp_path / "report.md"

    exit_code = main(["audit", str(fixture), "--output", str(output), "--markdown", str(markdown)])

    assert exit_code == 0
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["overall_decision"] == "allow"
    assert markdown.read_text(encoding="utf-8").startswith("# agent-approval-matrix report")


def test_cli_fail_on_approve_returns_non_zero(tmp_path: Path) -> None:
    fixture = Path("examples/openclaw-release-bot.yaml")
    output = tmp_path / "report.json"

    exit_code = main(["audit", str(fixture), "--output", str(output), "--fail-on", "approve"])

    assert exit_code == 1
