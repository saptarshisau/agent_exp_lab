# Project Brief

_Last updated: 2026-10-28 · Stage A (explore and validate)_

## Starting idea (provisional)

An agent that runs tools or multi-step tasks often fails the same way more than once.
The initial idea: record each failure as a structured experience (context, failure,
cause, attempted recovery, outcome), then on later tasks retrieve relevant experiences
and decide whether to **reuse, adapt or reject** the lesson.

Source: [`references/initial-idea_failure-aware-agents.pdf`](references/initial-idea_failure-aware-agents.pdf)

## What has changed after a first literature pass (2026-10-28)

The broad version, "store lessons from failures and successes and retrieve them," is
**already well covered**. ExpeL (2023/24), ReasoningBank (ICLR 2026), Agent Workflow
Memory and LifeMem (2026) all do variants of it, and ReasoningBank explicitly learns
from failures. See [`LITERATURE.md`](LITERATURE.md).

The parts that still look open are narrower. They are about **the decision to use a
memory, not the act of storing it**:

- When should an agent *trust, adapt or ignore* a retrieved lesson?
- How do we measure and prevent **negative transfer**, where an old lesson is applied in
  a context where it is now wrong? Hu et al. (2026) find that negative transfer
  falls hardest on difficult cases. Wang et al. (Oct 2026) show that stored
  abstractions can *reproduce* errors over time.

This is a hypothesis about where a gap might be. It is not yet a confirmed gap.

## Candidate research questions (to choose from or reject)

| # | Question | Why it might matter | Main risk |
|---|---|---|---|
| RQ-1 | Can an explicit **applicability check** (verify a lesson's preconditions against the current state before acting on it) cut harmful reuse without losing the benefit of memory? | Directly targets negative transfer and is falsifiable with programmatic metrics | Could reduce to "a better prompt"; must show it beats simple baselines |
| RQ-2 | Under **environment drift** (a tool or API changes behaviour after lessons were learned), do memory agents recover more slowly than memoryless ones, and can lessons that expire based on evidence fix this? | Realistic (APIs change), measurable, and close to the anti-persistence finding | Overlap with Wang et al. 2610.27406 must be checked carefully |
| RQ-3 | Which **representation** (raw trace / free-text lesson / structured record with explicit scope) gives the best ratio of benefit to harm? | This was your original secondary question | Hu et al. 2604.27003 already partially answers it |

## Constraints and preferences

- RAG and vector search can be infrastructure, but the contribution must be about agent
  **behaviour** (decision-making, memory use, recovery), not retrieval.
- Evidence comes first and deadlines second. Use the smallest valid experiment.
- Prefer environments with **programmatic success signals**, such as ALFWorld, tool/API
  sandboxes or code tasks, over LLM-judged ones.

## Open questions for the human

1. Compute and budget: API models (which provider?), local models via Ollama, or both?
2. Which kind of task is most interesting to you: tool/API use, web navigation,
   embodied text games (ALFWorld) or coding?
3. What output are you aiming for: a workshop paper, a conference paper or a thesis chapter?
   This sets how much baseline coverage we need.
