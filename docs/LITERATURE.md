# Literature

_Last updated: 2026-10-28._ Status key: **read** = abstract or paper checked this
project · **recalled** = from prior knowledge, not yet re-verified · **to-read**.

## Matrix

| Paper | Status | What it stores | When/how it's used | Learns from failures? | Benchmarks | Relevance / gap left |
|---|---|---|---|---|---|---|
| **Reflexion** — Shinn et al., NeurIPS 2023 ([arXiv 2303.11366](https://arxiv.org/abs/2303.11366)) | recalled | Verbal self-reflections after a failed trial | Retried on the **same** task | Yes (within-task) | ALFWorld, HotpotQA, HumanEval | Foundation; but no cross-task reuse |
| **ExpeL** — Zhao et al., AAAI 2024 ([arXiv 2308.10144](https://arxiv.org/abs/2308.10144)) | read | Success/failure trajectories + extracted natural-language insights | Insights + similar successful trajectories injected at inference | Yes (contrasts success vs failure) | HotpotQA, ALFWorld, WebShop, FEVER | Very close to the original idea |
| **Voyager** — Wang et al., 2023 ([arXiv 2305.16291](https://arxiv.org/abs/2305.16291)) | recalled | Executable skill library (code) | Retrieved skills reused | Indirectly (iterative refinement) | Minecraft | Skill reuse, not failure memory |
| **Agent Workflow Memory** — Wang et al., 2024 ([arXiv 2409.07429](https://arxiv.org/abs/2409.07429)) | recalled | Reusable workflows induced from trajectories | Workflows added to context | Mostly successes | WebArena, Mind2Web | Baseline in ReasoningBank |
| **ReasoningBank** — Ouyang et al., ICLR 2026 ([arXiv 2509.25140](https://arxiv.org/abs/2509.25140), [blog](https://research.google/blog/reasoningbank-enabling-agents-to-learn-from-experience/)) | read | Structured items (title / description / content) distilled from self-judged successes **and failures** | Top-k embedding retrieval into system prompt; simple append | **Yes, explicitly** | WebArena, Mind2Web, SWE-Bench-Verified | **Closest competitor.** Uses an LLM-as-judge for correctness; append-only memory; no explicit applicability check |
| **When Continual Learning Moves to Memory** — Hu, Long, Wang, Apr 2026 ([arXiv 2604.27003](https://arxiv.org/abs/2604.27003)) | read (abstract) | Studies representation × organisation of memory | Sequential tasks | — | ALFWorld, BabyAI | Abstract procedural memory transfers better than raw trajectories; **negative transfer falls hardest on hard cases**; forgetting trade-off |
| **LifeMem** — Sep 2026 ([arXiv 2609.12655](https://arxiv.org/abs/2609.12655)) | read (abstract) | Skills distilled from workflow-clustered trajectories | Retrieve skills + trajectories | — | 10 envs, 13k+ tasks | Cross-environment transfer and forgetting; task order matters |
| **More Memory, Worse Agents** — Wang, Panaganti, Zhou, Oct 2026 ([arXiv 2610.27406](https://arxiv.org/abs/2610.27406)) | read (abstract) | Raw trajectories only; guidance built **on demand and discarded** ("Anti-Persistence") | Adaptive selector decides whether and how to build guidance | — | Not named in abstract | **Must read in full.** Shows stored abstractions reproduce errors. Overlaps with RQ-1/RQ-2 |
| **MemoryGraft** — Dec 2025 ([arXiv 2512.16962](https://arxiv.org/abs/2512.16962)) | to-read | — | — | — | — | Poisoned experience memory (security angle on harmful reuse) |
| **Experiential Reflective Learning** — ICLR 2026 MemAgents Workshop ([alphaXiv 2603.24639](https://www.alphaxiv.org/abs/2603.24639)) | to-read | — | — | — | — | Possibly close; check |

## Emerging synthesis (hypothesis, not conclusion)

1. Storing and retrieving lessons, including lessons from failures, is **solved enough**
   that "we add failure memory" is not a contribution on its own.
2. The literature is now turning to the **downsides of memory**: negative transfer,
   forgetting and error reproduction. That is where a focused question may still be open.
3. Most systems decide relevance by **embedding similarity only**. Few check whether a
   lesson's preconditions still hold before acting on it. This is a candidate gap and
   needs a targeted search before we claim it.

## Next reading (in order)

1. 2610.27406 in full: the closest to the "should I use this memory?" question.
2. ReasoningBank in full: the baseline we would most likely have to beat.
3. A targeted search on memory relevance gating, memory verification and stale memory in agents.
