# Experiment plan: critic training and test (draft, 2026-11-26)

Fixed **before** any critic is trained. Changes after this point get a dated note at the bottom; nothing
is re-chosen after looking at valid_unseen. Background: plan v2 (`../reports/02-phase2-critic-plan.pdf`),
D-007 to D-011. Status: **draft, pending supervisor sign-off** (items marked OPEN need a decision).

## 1. Data (all built, labeller v0.4.1)

| Use | Source | Games | Examples (pairs) |
|---|---|---|---|
| Train | `runs/pairs/train-300.jsonl` | 300 (167 success) | 9,837 (OK 6335, E1 2472, E2 336, E5 247, E4 231, E6 131, E3 85) |
| Checkpoint + τ selection | `runs/pairs/valid-seen-60.jsonl` | 60 (34 success) | 1,991 (OK 1292, E1 474, E2 107, E6 38, E5 33, E4 32, E3 15) |
| Final test | valid_unseen, 60 games = 20 pilot (`runs/20tasks-50steps`) + 40 new | 60 | built from the B0 run |

- R steps (72 train, 16 valid_seen) and NO_ACTION are left out and counted (D-011).
- Selection always uses the **uncapped** valid_seen file (the real step distribution).
- valid_seen shares rooms with train by design; 2 of its 60 games (016, 021) are other trials of the same
  task in the same room as a train game (238, 021). Kept; selection results are also reported without them.
- The 20 pilot games are reused as B0: same agent, prompt, model parameters and seeds as now (checked
  2026-11-26; only the runner's resume/seed plumbing changed). Their labels were reclassified to v0.4.1.

## 2. Critics

All critics are pre-action: input = task, initial observation, last 5 steps, admissible actions,
proposed action (+ the agent's truncated thinking for C1). Base model **Qwen3-0.6B**, its own thinking
mode off (the critic doesn't reason; supervisor clarification). LoRA via **mlx-lm** on the Mac.
Install and download need the user's approval (not done).

| ID | Trained on | Output | Alarm when |
|---|---|---|---|
| B0 | — | — | never |
| B1 | rules, agent-visible info only (repeat of action+response, action not admissible, wrong object type taken, target visible and agent leaves, goal action possible and agent leaves, put before transform) | typed warning | rule fires |
| B2 | Qwen3-0.6B prompted with the taxonomy, no training | same JSON as C1 | status = error |
| B4 | same train steps, target = game failed (yes/no) | P(fail) → generic warning | P(fail) > τ |
| C1 | train pairs, `input_c1` → typed target | JSON {status, error_type, feedback, suggested_action} | P(status=error) > τ |
| C2 | same, `input_c2` (no thinking) | same | same |

- B4 re-implements the Intervention Paradox (arXiv:2602.03338) setup on our data. Its exact labelling
  and warning text are *unverified*: check the paper before implementing.
- P(status=error) = the probability of the token `error` vs `ok` at the status position (one forward pass).
- **OPEN (D-011): long E1 loops.** Train file = all steps, or `train-300-e1cap3.jsonl` (8,121 ex., first
  3 loop steps kept), or class weights. Proposed: cap3 for C1/C2/B4 alike.

## 3. Training (starting values; not tuned on valid_unseen)

- LoRA rank 16 on all layers, lr 1e-4, batch 4, max length 2,560 tokens, loss on the target only,
  2 epochs, checkpoint every 250 updates. *Values are common LoRA defaults, unverified for this task.*
- 2 training seeds per critic. Report both; the live test uses seed 0's selected checkpoint.
- No hyperparameter search beyond checkpoint choice (compute); a run that diverges is reported and rerun
  once at lr 5e-5.

## 4. Selection on valid_seen (once per critic and seed)

- **Checkpoint:** highest macro-F1 over {OK, E1–E6} (C1, C2, B2); highest AUROC of P(fail) (B4).
- **τ (same rule for every critic, so the comparison is fair):** the lowest τ whose alarm rate on OK steps
  is ≤ 5%. B1 has no τ; its alarm rate is reported.
- Reported on valid_seen too: per-type precision/recall, first-error accuracy (exact, ±2 steps).

## 5. Final test on valid_unseen (once)

**Offline** (critics scored on the labelled B0 trajectories of the 60 games):
- Error detection precision/recall/F1; error-type macro-F1; first-error accuracy (exact, ±2);
  suggested_action = planner action (when not hidden-info); false-alarm rate in successful games;
  failure AUROC (comparable with B4 and the 0.936 reported by the Intervention Paradox, *unverified*).
- 95% CIs: bootstrap over **games** (steps in a game are correlated), 2,000 resamples.

**Live** (agent + critic on the same 60 games, same seeds): B0, B1, B4, C1 (C2 if compute allows).
- Loop: before each action the critic checks the proposed action. On an alarm the action is **not**
  executed; the feedback (B4: a generic warning) is added to the prompt and the agent proposes again, at
  most once per step; the second proposal is executed. Step budget stays 50 environment steps.
  **OPEN:** confirm this intercept-and-retry design with the supervisor (plan v2 says "feedback in the
  next prompt").
- Per condition: success rate, rescued (B0 fail → success), harmed (B0 success → fail), net gain,
  steps to success, loop rate, critic calls, alarms, latency.

## 6. Hypothesis tests (from plan v2; H2 is the trace ablation)

- **H1:** C1 net gain > B4 net gain, and C1 beats B0. Exact McNemar on paired game outcomes (C1 vs B0,
  B4 vs B0, C1 vs B4).
- **H2:** C1 vs C2 offline error F1 and macro-F1; paired bootstrap CI of the difference (by game).
- **H3:** C1 vs B1 and B2 on offline first-error accuracy and error F1.
- **Power warning:** with 60 games, McNemar needs a lopsided split of changed games (e.g. 8 rescued vs
  1 harmed, p ≈ 0.04). Small real effects may not be significant; all numbers are reported anyway,
  including null and negative results.

## 7. Gates before training

1. Hand check (`../results/label-check-50.md`): if any error type has < 70% of its items judged right, fix the rule,
   relabel and rebuild pairs first.
2. Decide the E1 handling (§2) and the live-loop design (§5).
3. Supervisor sign-off on plan v2, the oracle result and this plan.
4. User approval: install mlx-lm, download Qwen3-0.6B.

## Changes
- 2026-11-27 (before training, D-012): training = one pass (4,000 micro-batches of 2, accumulation 2,
  checkpoints every 1,000), not 2 epochs; E1 cap 3 chosen; B4 input = C1's input; LoRA rank 16, scale 2,
  dropout 0.05, max length 2,304 (`configs/lora-critics.yaml`). Macro-F1 for checkpoint choice is computed at
  each checkpoint's own τ. mlx-lm installed in `.venv-train`.
- 2026-11-27 (D-013): B1 nearly reproduces the labels on valid_seen (error F1 0.95). Live test on hold
  until the supervisor has seen it.
- 2026-11-28 (D-014): budget ~120 h. Live = B4, C1, B1 (in that order; C2 live and the 1.7B critic dropped).
  Prefix reuse: B0 steps are replayed until the critic's first alarm. On an alarm the agent sees "You proposed:
  '<action>'. A checker flagged it before it was executed: <feedback> [Suggested action: <x>.]" and chooses
  again; the retry is executed. C1 writes its own feedback (greedy, after the forced status/type prefix);
  B1 uses the training templates; B4 a fixed generic warning.
