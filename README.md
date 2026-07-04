# 🤖 CrewAI vs LangGraph — Same Use Case, Two Paradigms

Implementation of the same 3-agent pipeline (researcher → writer → reviewer) in two different frameworks, to empirically compare their tradeoffs — not from marketing materials, but from real code.

**Use case:** given a technical topic, the system researches it in depth, drafts a structured technical report, and critically reviews it to eliminate vague or unsupported claims.

---

## Why this comparison?

CrewAI and LangGraph are the two dominant frameworks for multi-agent orchestration in 2026. Most comparisons are theoretical. This one implements the same problem in both and documents the real differences in architecture, developer experience, and protocol support.

---

## Implementations

### CrewAI — team paradigm
```
crewai create crew → crew.jsonc + agents/*.jsonc
[Researcher] → context → [Writer] → context → [Reviewer]
  (ScrapeWebsiteTool)                           → report.md
```

You define **who** each agent is (role, goal, backstory) and **what task** it executes. The framework handles context passing between agents.

### LangGraph — state graph paradigm
```
State: {topic, research, draft, final_report, human_approved}
START → [research] → [draft] → [request_approval]
                                      ↓ conditional
                               yes → [review] → END
                               no  → [research] ← cycle
```

You define **how state flows** (nodes, edges, conditions). Total and explicit control, including cycles and native human-in-the-loop.

---

## Empirical Comparison

| Criterion | CrewAI | LangGraph |
|---|---|---|
| **Initial setup** | Interactive CLI, automatic scaffolding | Python file from scratch |
| **Paradigm** | Role-based (who does what) | State-based (how information flows) |
| **Human-in-the-loop** | Manual per task | Native — program actually pauses and waits for real input |
| **Cycles/retry** | Not native | Native with `add_conditional_edges` |
| **Dev interface** | ✅ TUI with live progress and token counters | ❌ Terminal only — LangSmith needed for observability |
| **Modifying behavior** | Edit JSONC | Edit Python — more comfortable for developers |
| **Traceability** | Requires CrewAI AMP (paid) | Native checkpointer (free) + LangSmith |
| **Native MCP support** | ✅ `crewai-tools[mcp]` | ⚠️ Via community integration |
| **Cost per run (Haiku 4.5)** | ~$0.13-0.16 | ~$0.03 (verified with LangSmith) |

---

## Installation & Usage

### CrewAI
```bash
cd crewai/
pip install crewai
uv add "crewai[anthropic]"
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
crewai run
# Topic: "CrewAI framework for multi-agent orchestration"
```

### LangGraph
```bash
cd langgraph/
pip install langgraph langchain-anthropic python-dotenv
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
# Optional: add LangSmith variables for observability
python agent.py
# Topic: "LangGraph framework for stateful agent orchestration"
```

### Observability with LangSmith (LangGraph)

Add these variables to your `.env` file:
```
LANGSMITH_API_KEY=ls__...
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=your-project-name
```
LangGraph detects them automatically — no code changes needed.

---

## Repository Structure

```
crewai/
├── agents/                    ← agent definitions in JSONC
├── crew.jsonc                 ← crew and task configuration
├── cliente_mcp.py             ← MCP client consuming external MCP server
└── pyproject.toml

langgraph/
├── agent.py                   ← full graph with State, Nodes and Edges
└── report_langgraph.md        ← sample output
```

---

## Empirical Findings

**CrewAI has better out-of-the-box DX**
The native TUI (visual progress, live token counters, activity log per tool call) makes debugging intuitive without extra configuration.

**LangGraph is more comfortable to modify**
Paradoxically, editing plain Python is more straightforward than navigating CrewAI's CLI and JSONC once you understand the graph pattern.

**LangGraph's human-in-the-loop is qualitatively different**
In CrewAI it's an optional field on a task. In LangGraph, the program actually pauses — the checkpointer saves state and you can resume hours later.

**LangGraph's Reviewer produced more rigorous output**
It identified internal contradictions in the draft ("agnostic but coupled to LangChain") that CrewAI's Reviewer missed. Likely because the State is cleaner without execution log noise.

**Windows environment issues:**
- CrewAI: venv conflict (external vs uv's internal `.venv`), `crewai[anthropic]` required as separate extra
- LangGraph: no issues — standard pip install, works cleanly on Python 3.13

---

## When to Choose Each

**Use CrewAI when:**
- You need rapid prototyping
- The team includes non-technical profiles
- MCP/A2A interoperability is a priority from day one
- The workflow is predominantly sequential

**Use LangGraph when:**
- You need cycles, conditional branching, or non-linear flows
- Human-in-the-loop is a real architectural requirement
- Full traceability is a regulatory requirement (fintech, healthtech)
- The team is technical and prefers total control

---

## Related Projects

- **Project #3** — the `cliente_mcp.py` in CrewAI connects to a [custom MCP server](https://github.com/KaisoDiego/mcp-polinizacion-cruzada) exposing cross-pollination tools for software architecture

---

## Stack

- `crewai`, `crewai-tools` — multi-agent orchestration
- `langgraph`, `langchain-anthropic` — state graph
- `anthropic` — LLM SDK (Claude Haiku 4.5)
- `langsmith` — observability and tracing (free tier)
