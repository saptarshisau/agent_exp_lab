# Project Brief

_Last updated: 2026-11-01 · Task 1, Phase 1 (choose a reasoning SLM)_

## Working title

**Environment-Aware Causal Debugging for LLM Agents**. First environment: **ALFWorld**.

Sources: [Task 1 prompt](references/task1-prompt.md) ·
[meeting minutes](references/meeting-minutes-slm-critic.md) ·
[clarifications meeting](references/clarifications-meeting-t1.md). Summary in
[`MEETINGS.md`](MEETINGS.md).

## The idea

There are **two separate models**. The supervisor stressed that these must not be
treated as the same model:

| | Main agent | Critic agent |
|---|---|---|
| What it is | Pretrained **reasoning-capable** SLM | A different, possibly smaller, SLM |
| Training | None: **zero-shot** | **Fine-tuned** on the main agent's failures |
| Job | Do ALFWorld tasks; produce reasoning traces | Read trajectories; find the wrong step; explain why; give corrective feedback |
| Must reason? | **Yes**, with accessible traces | Not necessarily |
| When | **Now** | Later, after we've seen the main agent's results |

**What "reasoning trace" means here** (supervisor clarification): it is the model's own
thinking output produced while it generates its answer, such as a `<think>` block. It is
*not* a rationale we ask for in the prompt. If a model hides its reasoning, we record
that, and we never fabricate a trace.

Later, possibly: another component that uses the critic's feedback to improve the main
agent. That isn't in scope yet.

## Phases

| # | Phase | Status |
|---|---|---|
| 1 | Select a reasoning SLM (**approval needed**) | **In progress** |
| 2 | Prepare ALFWorld: understand its interface and reuse the existing code | Not started |
| 3 | Run the SLM zero-shot in a plain loop: observe → think → act. No ToT/GoT/reflection | Not started |
| 4 | Collect traces and trajectories: raw outputs kept separate from parsed fields; log invalid actions, errors, time, tokens | Not started |
| 5 | Evaluate: success rate, steps, invalid actions, time, tokens; plus trace quality (present at every step? consistent with the action? loops?) | Not started |
| 6 | Failure analysis: build a taxonomy from real evidence and separate exploration from mistakes | Not started |
| — | Critic SLM fine-tuning | **Not now** |

## Today's goal (2026-11-01)

Choose the SLM quickly, without spending hours on selection. Run it on a **small number of
ALFWorld tasks**, then look at the reasoning traces we get.

## Constraints

- **Hardware (checked 2026-11-01):** Apple **M3 Pro, 18 GB unified memory**, no NVIDIA GPU,
  194 GB free disk. Ollama 0.34.4 is already installed. The system Python is 3.14, which
  is likely too new for ALFWorld, so we'll need a separate environment.
- Limited compute and money: use small open-weight models, quantisation, few
  dependencies, and small runs before scaling.
- Every install, download, command or experiment needs approval first (Task 1 prompt §11).

## Relation to AgentDebug

AgentDebug ([arXiv:2509.25370](https://arxiv.org/abs/2509.25370)) uses a large prompted
LLM (GPT-4.1) as the debugger. Our plan differs: a **small, fine-tuned critic** working on a
reasoning SLM's own traces. AgentDebug's ALFWorld results with Qwen3-8B give a rough
reference point. They aren't a like-for-like comparison: different prompts, agent
structure and task split. See [`LITERATURE.md`](LITERATURE.md).

## Open questions

1. Which ALFWorld split do we use: `valid_unseen` (134 games, the usual test split) or
   `valid_seen`? How many tasks go in the first run? Proposal: 5 tasks for the smoke test,
   then about 20.
2. What step limit per task? ALFWorld work commonly uses about 50 steps *(unverified;
   check)*.
3. Is the critic's eventual training data allowed to come from the same split we report
   the main agent on? Probably not, if we later test the critic. Decide before the larger
   runs.
