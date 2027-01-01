# B1 rule critic on valid_seen (2026-11-27)

`src/critic/rule_critic.py`: agent-visible rules only, no model. Scored on all 1,991 valid_seen pairs
(`runs/critics/b1/scores/`). Finding (established, this session):

| | value |
|---|---|
| Error detection P / R / F1 | 0.94 / 0.97 / 0.95 |
| Macro-F1 (OK + E1–E6) | 0.92 |
| Alarm rate on OK steps | 3.3% |
| First error found exactly (43 games) | 95% |
| Failure AUROC (step score vs game outcome) | 0.66 |

Per type F1: OK 0.97, E1 0.95, E2 1.00, E3 1.00, E4 0.64, E5 0.95, E6 0.95.

Disagreements (71): OK→E1 40 (visible repeats the labeller doesn't count, because the plan got shorter
in between), E4→OK/E1 17 (mostly `close X` with the target inside, which B1 doesn't check), E1→OK 8, E5→OK 3.

**What it means.** The labels are almost fully predictable from agent-visible information. That's by
design: the labeller's rules mostly check visible facts, and the simulator state only confirms them.
So offline, a fine-tuned critic can gain at most ~5 F1 points over B1, and H3 ("fine-tuned beats rules")
is close to untestable on these labels. Live, B1 can give the same typed feedback as C1. Discuss with
the supervisor before the live test (see HANDOFF).
