# CrewAI vs LangGraph — Same Use Case, Two Paradigms

## Overview

This repository implements the same three-stage agentic pipeline in two different frameworks:

**Researcher → Writer → Reviewer**

The purpose is to compare how CrewAI and LangGraph model and orchestrate the same problem, focusing on architecture, control flow, human-in-the-loop, iteration, observability, and developer experience.

This is an engineering experiment rather than a claim that one framework is universally better.

## Use Case

Given a technical topic, the system:

1. researches the topic,
2. produces a structured report,
3. reviews the result for quality and consistency.

The same conceptual workflow is implemented twice so that the main architectural differences between the frameworks can be observed with the problem itself kept as consistent as possible.

## Architectures

### CrewAI

The CrewAI implementation models the workflow around specialized agents and their responsibilities:

**Researcher → Writer → Reviewer**

The implementation uses the role/task-oriented paradigm of CrewAI. Agents receive goals and tools appropriate to their responsibilities, while task context is passed between stages.

This makes the collaboration model relatively direct: each agent has a role, performs a task, and contributes an output to the next stage.

### LangGraph

The LangGraph implementation models the workflow as an explicit state graph:

**START → Research → Draft → Human Approval → Review → END**

The graph maintains shared state containing information such as:

- topic,
- research,
- draft,
- final report,
- human approval.

The approval step creates an explicit decision point. Depending on the state, the graph can continue to review or return to an earlier stage.

This makes transitions, branching, iteration, and state changes explicit parts of the architecture.

## What the Comparison Shows

| Dimension | CrewAI | LangGraph |
|---|---|---|
| Primary abstraction | Agents, roles and tasks | State, nodes and edges |
| Workflow definition | Agent/task collaboration | Explicit graph |
| Control flow | Higher-level | Explicit |
| Human-in-the-loop | Task-oriented interaction | Explicit pause/resume and state |
| Conditional cycles | Less central to the abstraction | Native graph pattern |
| State management | Context passed between tasks | Shared explicit state |
| Initial development | Fast to prototype | More structure to define |
| Fine-grained control | Lower | Higher |
| Best fit | Role-based agent collaboration | Stateful, branching workflows |

These differences are architectural rather than merely syntactic. The framework influences how the system itself is designed and debugged.

## Empirical Observations

The comparison was based on implementing and running the same conceptual pipeline in both frameworks.

### Developer experience

CrewAI provided a more direct way to express the researcher/writer/reviewer collaboration through agents and tasks.

LangGraph required more explicit modeling of state and transitions, but that additional structure made workflow behavior easier to reason about once the graph was established.

### Human-in-the-loop

The LangGraph implementation makes the approval step a first-class part of the workflow.

Instead of treating approval as an external action around the workflow, the graph represents it as a state transition. This makes it possible to pause execution, preserve state, and continue from the appropriate point.

### Iteration and branching

LangGraph's graph representation makes conditional paths and cycles explicit.

For example:

**Review → problem detected → return to research/drafting**

This pattern is useful when an agentic workflow cannot be represented adequately as a simple linear sequence.

### Output quality

In the tested scenario, the LangGraph reviewer identified an internal contradiction that the CrewAI reviewer did not identify.

This is an observation from this experiment, not evidence that LangGraph reviewers are inherently more accurate. The result can depend on prompts, models, tools, state, and implementation details.

## Key Architectural Insight

The main difference is the mental model used to describe the system.

With CrewAI, the natural question is:

> Which agent is responsible for this task?

With LangGraph, the natural questions become:

> What state does the system have?

> Which node executes next?

> Under what condition does the workflow branch or loop?

This distinction becomes increasingly important as workflows require retries, conditional paths, persistent state, approval gates, or more explicit control over execution.

## When to Use Each

### CrewAI

CrewAI is a strong fit when the primary problem is organizing collaboration between specialized agents.

Typical characteristics:

- role-based agent teams,
- relatively straightforward task sequences,
- rapid prototyping,
- teams that benefit from a higher-level agent abstraction.

### LangGraph

LangGraph is a strong fit when the workflow requires explicit orchestration and state management.

Typical characteristics:

- conditional branching,
- cycles and retries,
- human-in-the-loop,
- persistent state,
- long-running workflows,
- fine-grained control over execution.

The choice should therefore be driven by workflow requirements rather than by assuming that one framework is universally superior.

## What I Would Measure in a Larger Benchmark

A single implementation is useful for understanding architecture, but it is not enough to establish general performance differences.

A broader comparison could evaluate several topics and record:

- research quality,
- factual accuracy,
- unsupported claims,
- report quality,
- reviewer effectiveness,
- number of model calls,
- number of iterations,
- latency,
- token usage,
- cost,
- tool failures,
- recovery behavior,
- human intervention frequency.

This would separate qualitative architectural observations from statistically stronger empirical conclusions.

## Environment Notes

During development, the two implementations also exposed differences in dependency and environment setup.

The CrewAI implementation required additional attention to its Python environment and package extras, while the LangGraph implementation worked with a more conventional Python/pip setup in the tested environment.

These observations are environment-specific and should not be interpreted as permanent properties of either framework.

## Limitations

This comparison has several limitations:

- It uses a single conceptual use case.
- The implementations are not guaranteed to generate identical model calls.
- Prompting and framework defaults can influence results.
- Output quality was not evaluated with a formal benchmark.
- Cost and latency measurements depend on model configuration and execution environment.
- Framework APIs and capabilities evolve over time.

The goal is therefore to understand architectural trade-offs rather than produce a definitive framework ranking.

## Related Experiments

- **n8n agent cross-pollination** — experiment with visual workflow automation and the distinction between declared capabilities and actually executable tools.
- **Custom MCP server** — experiment with exposing deterministic capabilities as executable tools that an agent can invoke.

## Technologies

- Python
- CrewAI
- LangGraph
- LLM-based agents
- Human-in-the-loop workflows
- Web/tool integration
- MCP concepts

## Final Takeaway

CrewAI and LangGraph solve related problems at different levels of abstraction.

**CrewAI:** organize collaboration between agents.

**LangGraph:** explicitly orchestrate stateful agent workflows.

The important engineering question is not which framework is "best", but which abstraction provides the right balance of simplicity, control, observability, and failure handling for the workflow being built.
