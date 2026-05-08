# Market signals

## Top opportunity clusters

### 1) Approval and governance layers for agent actions

Why it matters:
- Teams are already asking for human approval checkpoints instead of blind autonomy.
- Governance is shifting from policy docs to runtime controls.
- Buyers are explicitly rewarding tools that pair automation with oversight.

Evidence:
- Reddit — WIP Agent Approval Dashboard: <https://www.reddit.com/r/AI_Agents/comments/1ch49ti/wip_agent_approval_dashboard/>
- Reddit — Human approval tool for agent workflows: <https://www.reddit.com/r/LangChain/comments/1bv2hcf/a_human_approval_tool_for_your_agent_workflows/>
- X — JetBrains on why approval flows break down in real agent workflows: <https://x.com/jetbrains/status/2034691659020050864>
- X — ConductorOne governance gap summary: <https://x.com/Basemail_ai/status/2031362578132377857>
- Product Hunt — Mindra bakes in governance and human oversight: <https://www.producthunt.com/products/mindra>
- Product Hunt — Hipocampus sells governed operators with approvals and escalation: <https://www.producthunt.com/products/hipocampus>

### 2) Observability and eval tooling is hot, but the trust layer is still fragmented

Why it matters:
- There is obvious willingness to pay for monitoring and eval tooling.
- Most launches focus on traces, feedback loops, or debugging.
- A lightweight approval-policy layer can complement that stack instead of fighting for the same wedge.

Evidence:
- X — direct complaint about gaps in agent observability: <https://x.com/Siddhant_K_code/status/2032834557628788940>
- Product Hunt — Foil: monitor agents with context, drift, and failure detection: <https://www.producthunt.com/products/foil>
- Product Hunt — PandaProbe: trace, evaluate, monitor, and debug AI agents: <https://www.producthunt.com/products/pandaprobe>
- Product Hunt — Glass: continuous improvement for AI agents: <https://www.producthunt.com/products/glass-3>
- Product Hunt — Future AGI: evaluation, observability, and optimization platform: <https://www.producthunt.com/products/future-agi>
- Reddit — ProductManagement thread referencing agents that span observability, codebase analysis, and action planning: <https://www.reddit.com/r/ProductManagement/comments/1cnc209/what_is_your_ai_agent_strategy/>

### 3) Agent tooling and team workflow automation are exploding across ecosystems

Why it matters:
- The tool surface is getting bigger fast.
- More capabilities means more risk classification work for PMs and platform owners.
- Cross-framework policy language is still annoyingly manual.

Evidence:
- GitHub — agent-skills: 32k+ stars for reusable coding-agent skills: <https://github.com/addyosmani/agent-skills>
- GitHub — goose: 44k+ stars for an extensible coding agent: <https://github.com/aaif-goose/goose>
- GitHub — open-agents: 5k+ stars for cloud-agent scaffolding: <https://github.com/vercel-labs/open-agents>
- Product Hunt — AI Workflow Automation category framing AI inside defined control loops: <https://www.producthunt.com/categories/ai-workflow-automation>
- Product Hunt — Relay.app sells teams of AI agents across app workflows: <https://www.producthunt.com/products/relay-app>
- Product Hunt — ZooClaw pitches a routed team of AI specialists on OpenClaw: <https://www.producthunt.com/products/zooclaw>

## Chosen bet

Build the smallest useful approval-policy layer for agent ecosystems:

- audit an OpenClaw, Claude, or OpenAI tool manifest
- classify each capability into allow / approve / deny
- spell out the missing controls before a team turns autonomy on
