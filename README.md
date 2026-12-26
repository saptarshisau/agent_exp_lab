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

## What we are doing now

We are testing whether a much smaller model, Qwen3-0.6B, can be the **main agent**. First 20 validation games in seen rooms:

| Player | Alone | With rules |
|---|---|---|
| Qwen3-4B, zero-shot | 11/20 | – |
| Qwen3-0.6B, untrained | 0/20 | – |
| Qwen3-0.6B, fine-tuned on the 4B's good moves (P1) | 10/20 | 9/20 |
| P1 retrained with correction examples | running | running |

P1 plays well for its size but repeated the rejected action after 93% of alarms, so we are teaching it to use feedback.

## Plan

1. Retrain P1 with corrections and replay the 20 games, alone and with rules. *(running)*
2. If it uses feedback, test reworded feedback, then the trained critic and the generic warning. If not, block rejected actions.
3. Test whether learning the 4B's reasoning helps a small agent.
4. Run the final comparison on the 60 unseen-room games.
5. Revisit critic against rules with more games, and add a second benchmark.

## Repository

| Path | Contents |
|---|---|
| [docs/PAPER.md](docs/PAPER.md) | Paper draft: data, taxonomy, experiments, results |
| [docs/HANDOFF.md](docs/HANDOFF.md) | Current state and exact next step |
| [docs/DECISIONS.md](docs/DECISIONS.md) | What we decided and why |
| [docs/EXPERIMENT_PLAN.md](docs/EXPERIMENT_PLAN.md) | Critic experiment plan, fixed before training |
| [docs/LITERATURE.md](docs/LITERATURE.md) | Related work |
| [docs/COMMANDS.md](docs/COMMANDS.md) | How to run things |
| `src/` | Agent runner, labeller, critics, players |
| `runs/` | Raw outputs and trained models (not in git) |
