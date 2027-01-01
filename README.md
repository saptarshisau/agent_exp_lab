# agent-experience-lab

Research project: **Environment-Aware Causal Debugging for LLM Agents**.

When a language model agent works over many steps, one early mistake can lose the whole task. We find the step where it goes wrong, name the mistake, and test whether feedback at that moment helps the agent recover. The environment is ALFWorld, a text-based household benchmark.

**Read the full story in [docs/PAPER.md](docs/PAPER.md).**

## Results so far

60 games in unseen rooms, played by Qwen3-4B:

| Setup | Won |
|---|---|
| Agent alone | 40/60 |
| Generic warning (critic trained on game outcome) | 40/60 |
| Hand-written if-else rules | 55/60 |
| Our fine-tuned Qwen3-0.6B critic | 57/60 |

Typed, step-level feedback clearly helps. The trained critic has **not** been shown to beat the rules (p = 0.69).

## Can a much smaller model be the agent?

We fine-tuned Qwen3-0.6B to play. Final test, 60 games in unseen rooms:

| Player | Alone | With rules | Repeats a rejected action |
|---|---|---|---|
| Qwen3-4B, zero-shot | 40 | 55 | 1% |
| P1: trained on the 4B's good moves | 29 | 28 | 78% |
| **P1-FB: good moves + corrections with feedback notes** | **53** | **56** | **0.5%** |
| P1-FB, second training seed | 46 | 53 | 3% |
| Control: same data as P1-FB, without the notes | 48 | 49 | 90% |

A *training seed* is a separate training run on the same data with a different random start. It is not a checkpoint, which is a save made during one run.

- **Shown:** P1-FB with the rules beats P1 with the rules (corrected p < 0.0001), though P1-FB also had more training data. Training with feedback notes teaches the small agent to respond to a checker.
- **Suggestive only:** the fairer test of the notes is against the control, which had the same data. With the rules, P1-FB won 56 against 49 (uncorrected p = 0.039), but the second seed won 53 against 49 (p = 0.29).
- **Not shown:** that the notes improve play without a checker (53 against 48, corrected p = 0.45), or that the *reason* in a note matters for winning (56 against 55). Without the reason, P1-FB did repeat more rejected actions (24% against 0.5%).
- The 4B was not fine-tuned, so this does not show that the 0.6B is the better model.

## Plan

1. Decide on a second benchmark (ScienceWorld or ProcWorld).
2. Test whether learning the 4B's reasoning helps a small agent.
3. Train more seeds, because results vary from one training run to the next.

## Repository

| Path | Contents |
|---|---|
| [docs/PAPER.md](docs/PAPER.md) | Paper draft: data, taxonomy, experiments, results |
| [docs/HANDOFF.md](docs/HANDOFF.md) | Current state and exact next step |
| [docs/DECISIONS.md](docs/DECISIONS.md) | What we decided and why |
| [docs/planning/EXPERIMENT_PLAN.md](docs/planning/EXPERIMENT_PLAN.md) | Critic experiment plan, fixed before training |
| [docs/literature/LITERATURE.md](docs/literature/LITERATURE.md) | Related work |
| [docs/COMMANDS.md](docs/COMMANDS.md) | How to run things |
| `src/agent/` | Play the games: alone, with a checker, and the 0.6B player server |
| `src/labelling/` | Label every step; the oracle test |
| `src/critic/` | The checkers: rules (B1) and trained critics (C1, C2, B4) |
| `src/player/` | Build the 0.6B player's training data |
| `src/final/` | The 120-game experiment and its report |
| `configs/` | LoRA training settings |
| `scripts/` | Launch scripts for the longer runs |
| `runs/` | Raw outputs and trained models (not in git) |
