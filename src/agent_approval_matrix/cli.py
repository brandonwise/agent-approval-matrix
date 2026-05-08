import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

import yaml

from agent_approval_matrix.models import Manifest, ToolSpec
from agent_approval_matrix.policy import audit_manifest
from agent_approval_matrix.report import render_markdown


def _parse_tool(raw: Any) -> ToolSpec:
    if isinstance(raw, str):
        return ToolSpec(name=raw)
    if not isinstance(raw, dict):
        raise ValueError("Each tool entry must be a string or object.")
    return ToolSpec(
        name=str(raw.get("name", "")).strip(),
        controls=[str(item) for item in raw.get("controls", [])],
        direction=str(raw.get("direction", "internal")),
        authenticated=bool(raw.get("authenticated", False)),
        network=bool(raw.get("network", False)),
        notes=str(raw.get("notes", "")),
    )


def load_manifest(path: Path) -> Manifest:
    raw_text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yaml", ".yml"}:
        data = yaml.safe_load(raw_text)
    else:
        data = json.loads(raw_text)
    if not isinstance(data, dict):
        raise ValueError("Manifest root must be an object.")
    tools_raw = data.get("tools", [])
    if not isinstance(tools_raw, list):
        raise ValueError("tools must be a list.")
    tools = [_parse_tool(item) for item in tools_raw]
    if any(not item.name for item in tools):
        raise ValueError("Each tool needs a name.")
    return Manifest(
        name=str(data.get("name", path.stem)),
        framework=str(data.get("framework", "openclaw")),
        deployment=str(data.get("deployment", "dev")),
        data_sensitivity=str(data.get("data_sensitivity", "internal")),
        tools=tools,
    )


def write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def write_markdown(path: Path, markdown: str) -> None:
    path.write_text(markdown.rstrip() + "\n", encoding="utf-8")


def evaluate_exit_code(decision: str, fail_on: str) -> int:
    if fail_on == "deny":
        return 1 if decision == "deny" else 0
    return 1 if decision in {"approve", "deny"} else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aam",
        description="Audit agent tool stacks into approval policies.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit_parser = subparsers.add_parser("audit", help="Audit a JSON/YAML manifest.")
    audit_parser.add_argument("input", help="Path to a manifest file.")
    audit_parser.add_argument("--output", help="Write JSON report to this path.")
    audit_parser.add_argument("--markdown", help="Write Markdown report to this path.")
    audit_parser.add_argument(
        "--fail-on",
        choices=["deny", "approve"],
        default="deny",
        help="Exit non-zero on deny only, or on approve/deny.",
    )
    return parser


def run_audit(args: argparse.Namespace) -> int:
    manifest = load_manifest(Path(args.input))
    report = audit_manifest(manifest)
    payload = report.to_dict()
    markdown = render_markdown(report)

    if args.output:
        write_json(Path(args.output), payload)
    if args.markdown:
        write_markdown(Path(args.markdown), markdown)

    print(json.dumps(payload, indent=2))
    return evaluate_exit_code(report.overall_decision, args.fail_on)


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.command == "audit":
        return run_audit(args)
    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    sys.exit(main())
