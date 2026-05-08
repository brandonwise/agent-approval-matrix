# agent-approval-matrix

Build an approval policy before your agent touches the real world.

`agent-approval-matrix` audits an AI agent's tool stack and turns it into a plain-English rollout policy:

- what can auto-run
- what needs a human checkpoint
- what should stay blocked until controls exist

It is built for the awkward middle ground between **"ship the agent"** and **"wait, why can it post to Slack and drive a browser with prod auth?"**

## Why this exists

Agent stacks are getting wider fast:

- OpenClaw sessions can read, edit, exec, browse, message, spawn subagents, and hit the network.
- Claude and OpenAI workflows are picking up the same shape under different tool names.
- PMs and platform owners still end up doing manual trust reviews in spreadsheets, docs, or vibes.

This repo gives teams a lightweight, explainable first-pass approval matrix before they grant real autonomy.

## Why now

The telemetry was annoyingly consistent:

- **Approval layers are a real pain point.** Reddit threads are explicitly asking for agent approval dashboards and human-approval tools for workflows. Product Hunt launches like Mindra and Hipocampus are selling governance, oversight, approvals, and escalation as product features. X threads are calling out how policy docs and approval boards break down once agents move at machine speed.
- **Observability is crowded, but approval policy is still under-tooled.** Product Hunt is full of agent trace/eval launches like Foil, PandaProbe, Glass, and Future AGI. Good sign: people will pay for trust infrastructure. Gap: most of that stack starts after the agent is already running.
- **The ecosystem is exploding anyway.** GitHub interest around agent tooling is already huge: `agent-skills` has 32k+ stars, `goose` has 44k+ stars, and `open-agents` is climbing fast. More tools means more permission sprawl.

Evidence links live in [`docs/market-signals.md`](docs/market-signals.md).

## What it does

Given a JSON or YAML manifest, `agent-approval-matrix` will:

- normalize tool names across **OpenClaw**, **Claude**, and **OpenAI** workflows
- score each capability for rollout risk
- classify tools into `allow`, `approve`, or `deny`
- call out missing controls like `human_approval`, `sandbox`, `allowlist`, or `audit_log`
- emit both **JSON** for machines and **Markdown** for humans

## Supported framework presets

### OpenClaw

Examples:
- `read`, `edit`, `exec`, `browser`, `message`, `sessions_spawn`

### Claude-style agents

Examples:
- `Read`, `Edit`, `MultiEdit`, `Bash`, `WebSearch`, `WebFetch`, `Task`, `mcp__*`

### OpenAI-style agents

Examples:
- `web_search_preview`, `file_search`, `computer_use_preview`, `code_interpreter`

Unknown tools are treated conservatively.

## Install

```bash
pip install -e .
```

## Quick start

Audit a manifest and write both machine + human reports:

```bash
aam audit examples/openclaw-release-bot.yaml \
  --output report.json \
  --markdown report.md
```

Tighten the gate when you want CI to fail on anything riskier than `allow`:

```bash
aam audit examples/openclaw-release-bot.yaml --fail-on approve
```

## Example input

```yaml
name: openclaw-release-bot
framework: openclaw
deployment: prod
data_sensitivity: internal
tools:
  - name: read
    controls: [audit_log]
  - name: edit
    controls: [audit_log, rollback]
  - name: exec
    controls: [sandbox, allowlist, audit_log, dry_run]
  - name: sessions_spawn
    controls: [audit_log, task_scope]
```

## Example output shape

```json
{
  "overall_decision": "approve",
  "overall_score": 58,
  "policy": {
    "auto_allow": ["read"],
    "require_approval": ["edit", "exec", "sessions_spawn"],
    "deny": [],
    "rollout_controls": ["audit_log", "rollback", "sandbox", "allowlist"]
  }
}
```

## Decision model

### `allow`

Low-risk capabilities with the basics in place.

Examples:
- read-only access
- web research
- internal retrieval

### `approve`

Useful capability, but not something you should silently auto-run.

Examples:
- local writes in production
- subagent spawning
- external communication with human approval already wired up
- browser or computer-use flows with the right checkpoints

### `deny`

Too much blast radius or too many missing controls.

Examples:
- shell execution without sandbox + allowlist
- outbound posting without human approval
- authenticated computer use with no review checkpoint
- unknown tools that nobody has classified yet

## Repo layout

- `src/agent_approval_matrix/` — scoring, policy logic, CLI
- `examples/` — runnable manifests for OpenClaw, Claude, and OpenAI-style workflows
- `docs/market-signals.md` — demand signals and chosen bet
- `tests/` — unit + CLI coverage

## Development

```bash
python3 -m pytest -q
python3 -m pytest tests/test_policy.py -q
python3 -m ruff check src tests
python3 -m mypy src
python3 -m build
PYTHONPATH=src python3 -m agent_approval_matrix.cli audit examples/claude-research-bot.yaml --output /tmp/aam-allow.json --markdown /tmp/aam-allow.md
PYTHONPATH=src python3 -m agent_approval_matrix.cli audit examples/openai-growth-bot.json --output /tmp/aam-deny.json --markdown /tmp/aam-deny.md
```

## Validation snapshot

- `python3 -m pytest -q` — PASS
- `python3 -m pytest tests/test_policy.py -q` — PASS
- `python3 -m ruff check src tests` — PASS
- `python3 -m mypy src` — PASS
- `python3 -m build` — PASS
- `PYTHONPATH=src python3 -m agent_approval_matrix.cli audit examples/claude-research-bot.yaml --output /tmp/aam-allow.json --markdown /tmp/aam-allow.md` — PASS (`overall_decision=allow`)
- `PYTHONPATH=src python3 -m agent_approval_matrix.cli audit examples/openai-growth-bot.json --output /tmp/aam-deny.json --markdown /tmp/aam-deny.md` — PASS (`overall_decision=deny`, exit code `1` by design)

## Scope

This is intentionally small.

`agent-approval-matrix` is **not** another full observability platform.

It is the cheap, explicit gate you run **before** an agent gets more autonomy than it deserves.

## License

MIT
