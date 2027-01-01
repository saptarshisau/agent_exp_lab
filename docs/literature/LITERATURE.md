# Literature

_Last updated: 2026-11-01._ Status key: **read** = abstract or paper checked this
project · **recalled** = from prior knowledge, not yet re-verified · **to-read**.

## Anchor paper: AgentDebug

**Where LLM Agents Fail and How They Can Learn From Failures**, by Zhu et al., Sep 2025
([arXiv:2509.25370](https://arxiv.org/abs/2509.25370)). Code:
github.com/ulab-uiuc/AgentDebug ("will be available" at publication; not checked). Local
copy: [`../references/agentdebug-2509.25370.pdf`](../references/agentdebug-2509.25370.pdf).
Slides: [`../references/agentdebug-presentation.pptx`](../references/agentdebug-presentation.pptx).
**Status: read in full (2026-11-01).**

**Contributions:**
- **AgentErrorTaxonomy:** 5 modules (memory, reflection, planning, action, system) and
  17 error types.
- **AgentErrorBench:** 200 failed trajectories (ALFWorld 100, WebShop 50, GAIA 50),
  labelled step by step by 10 annotators. Agreement is κ = 0.55; the paper calls it
  "substantial", but on the Landis–Koch scale it is moderate.
- **AgentDebug:** analyse each step against the taxonomy, find the critical (earliest
  root-cause) error, then give feedback and re-run from that step, up to 5 times.

**Results** (Table 1 and Figures 5–6): critical-error detection with GPT-4.1 reaches 45.0%
step accuracy vs 28.0% for direct prompting, and 24.3% vs 0.3% all-correct. On ALFWorld
task success, GPT-4o-mini goes from 21 to 55, **Qwen3-8B from 48 to 74**, and
Qwen3-Next-80B from 60 to 84.

**Weaknesses found in our reading:**
1. Stage 2 is described as counterfactual testing in §3.2, but Algorithm 1 and the
   prompt use a single LLM judgement. The counterfactual-style search is the Brute Force
   *baseline*, which scores worst at 12%.
2. Several "best" results are ties. ALFWorld/Qwen3-8B: 74 vs Self-Refine 74. Fig 6
   ALFWorld: 26 vs Self-Refine 26. Fig 6 GAIA: 14 vs Best-of-N 14.
3. Reported numbers conflict: Table 1 gives 45.0/24.3, the Findings box 50.0/42.5, and
   Fig 7b 42/32.
4. Results come from a single run, with no seeds or confidence intervals. With n = 50,
   one task changes the score by 2 points.
5. The debugger (GPT-4.1) is stronger than the agents it debugs, so the gain may be
   partly a stronger model's advice rather than self-debugging.
6. Retries use the environment's success signal, which works as an oracle stopping rule.
7. The root-cause-vs-fix-everything ablation claimed in the introduction isn't shown.

**Relevance to us:** this is the closest prior work to the critic. Our design differs:
a **small, fine-tuned** critic (not a prompted GPT-4.1) working on a **reasoning SLM's own
thinking traces** (AgentDebug's agents use a modular memory/reflection/plan/action
prompt). AgentDebug's taxonomy is a candidate starting point for labelling our
failures, but Task 1 asks for a taxonomy grounded in our own evidence first.

## Phase 2 related work: critics, step labels, small verifiers (checked 2026-11-08)

Sources: arXiv abstract pages and HTML full text, read this session. Values marked † came
from partly truncated full text, so re-check them against the PDF before quoting.
"Not stated" means we didn't find it in the text we read.

| Paper | Critic / labeller | Labels from | Reads agent's thinking? | ALFWorld | Key result |
|---|---|---|---|---|---|
| **The Intervention Paradox** ([2602.03338](https://arxiv.org/abs/2602.03338), Vasudev et al., Feb 2026) | **Qwen3-0.6B, LoRA r16**; outputs a failure probability; intervenes by ROLLBACK or a generic warning | **Trajectory outcome** (success/failure), trained on HotPotQA + GAIA | Not stated; no ablation | Zero-shot transfer; Qwen3-8B agent | AUROC 0.936, but interventions **barely help or hurt**: ALFWorld +2.8 pp; −26 pp on one model. Disruption rates 0.15–0.35† |
| **Steer, Don't Solve** ([2606.21811](https://arxiv.org/abs/2606.21811), Gandhi et al., CMU, Jun 2026) | Qwen3-4B / 8B critic, SFT (+DPO), every k steps; 12 error categories + high-level guidance | Claude-Opus teacher critiques (LLM) | Not stated | No (SWE-bench) | Frozen large coding agents +5.6–16.0 pp |
| **ACCORD** ([2606.16432](https://arxiv.org/abs/2606.16432), Jiang et al., Jun 2026) | Training-free prompted "grounding agent" | ALFWorld failure analysis: **rule-based string-matching decision tree**† over 30 failed runs | Not stated | Yes, 109 unseen tasks | Failure classes `target_never_seen`, `inventory_blocked`, `skipped_processing`, `put_phase_failed`†; counts *not exploring* as a failure. GPT-5-mini 70.6 → 78.0† |
| **Verifiable Process Rewards** ([2605.10325](https://arxiv.org/abs/2605.10325), Yuan et al., Tsinghua) | No critic: a **task oracle** scores each action (+1 in oracle set, 0 legal, −1 illegal); trains the policy with RL | Oracle (BFS, solver) | Explicitly not | Out-of-distribution evaluation only | Qwen3-4B; Sokoban SR 5.2 → 28.4 |
| **Agent Error Dataset** ([2609.40111](https://arxiv.org/abs/2609.40111), Zhu et al., Sep 2026) | Qwen3-8B SFT diagnoser (step + explanation + correction) | LLM-judge consensus (AgentDebug-style) + human audit | Not stated (input: action-observation trace†) | ALFWorld presence not confirmed | 50,228 pairs; exact-step agreement 47.2 → 63.6% |
| **AgentPRM** ([2502.10325](https://arxiv.org/abs/2502.10325), Choudhury, Feb 2025) | Llama-3.2-3B process reward model, Q(s,a) per step | Monte Carlo rollouts of the outcome | Scores the whole turn (reasoning + action) | Yes | Policy 64.9 → 88.1 (the policy is trained, not frozen) |
| **InferAct** ([2407.11843](https://arxiv.org/abs/2407.11843), Fang et al., EMNLP 2025) | Prompted detectors (incl. Qwen3-4B), no training | — | Not stated | Yes | ALFWorld Macro-F1 0.71–0.83 |
| **Retroformer** ([2308.02151](https://arxiv.org/abs/2308.02151), Yao et al., ICLR 2024) | 7B retrospective model, LoRA + PPO; writes a reflection **between trials** | Environment return | Not stated | Yes (frozen GPT actor) | Multi-trial gains† |
| **Shepherd** ([2308.04592](https://arxiv.org/abs/2308.04592), Wang et al., Meta, 2023) | 7B critic for model responses | Community + human feedback | — | No | General-text critic, not agents |
| **Prospector** ([EMNLP Findings 2024](https://aclanthology.org/2024.findings-emnlp.879/)) | LLM critic ranks whole trajectories by predicted reward | Not read | Not read | Yes | Method details unverified (PDF unreadable) |

### What this means for our three planned contributions (recommendation)
1. **A small critic (≤1.7B): already done.** The Intervention Paradox trains a Qwen3-0.6B
   LoRA critic and tests it on ALFWorld. *Not new on its own.*
2. **Environment-grounded step labels: partly done.** ACCORD already uses rule-based
   ALFWorld failure classes (for analysis only), and VPR uses oracle step labels (to train a
   policy, not on ALFWorld). Still open, among what we checked: simulator-state +
   `AlfredExpert` labels with error *types*, a critical step, and exploration labelled OK, used to
   train a critic. *An incremental contribution, not the headline.*
3. **Thinking-trace ablation: no paper we read tests it** for an agent critic. *The strongest
   open element.*

**Implication:** reframe the project around the Intervention Paradox's finding. Outcome-trained
critics predict failure well but don't prevent it. Our question becomes whether **typed,
step-level, environment-grounded feedback** (e.g. "mug 3 is visible; take it") plus **the agent's
thinking trace** turns prediction into prevention. Its outcome-trained, generic-warning critic is
the natural baseline to compare against.

## Background: experience and memory for agents (from the earlier direction, D-002, now set aside)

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
