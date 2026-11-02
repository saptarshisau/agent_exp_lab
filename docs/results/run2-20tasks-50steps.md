# Run 2: 20 tasks, 50 steps (2026-11-01 → 02)

Raw data: `runs/20tasks-50steps/` (git-ignored; back it up). Decision: D-006.
Settings: qwen3:4b (Ollama, 4-bit), `think: true`, zero-shot, valid_unseen, seed 0,
max 50 steps, full history, admissible actions listed.

All numbers below were computed from the JSON logs (no LLM judge). Failure categories are
**my reading of the traces** (a *hypothesis*, not yet a validated taxonomy).

## Headline
| Metric | Value |
|---|---|
| Success | **13/20 (65%)**; 95% CI roughly 43–82% (Wilson, *approximate*) |
| Steps, successes | median 11, mean 13.5 (expert plans: 4–8) |
| Steps, total | 526 |
| Invalid actions | 9/526 (1.7%), all well-formed but impossible in the current state (see below) |
| Format errors (raw content ≠ action) | 0 |
| Missing / truncated thinking | 0 / 0 (`done_reason = stop` at every step) |
| Output tokens | 1.34 M (about 2,540 per step) |
| Model time | 9.4 h, 64.6 s per step on average |

## By task type
| Type | Success |
|---|---|
| pick_and_place_simple | 4/4 |
| look_at_obj_in_light | 2/4 |
| pick_clean_then_place | 2/3 |
| pick_heat_then_place | 2/3 |
| pick_cool_then_place | 2/3 |
| pick_two_obj_and_place | 1/3 |

## The 7 failures (all hit the 50-step limit)
| # | Task | Target seen? | Picked up? | What went wrong (my reading) |
|---|---|---|---|---|
| 2 | look at mug under desklamp | yes, step 13 | no | Thought the mug was physically "under" the lamp; turned the lamp on without holding it; looped desk 1↔2 |
| 20 | examine book with desklamp | yes, step 27 | no | Same misunderstanding: tried to "examine" the book where it lay; `examine bed 1` ×12 |
| 15 | put clean soapbar on countertop | yes, step 4 | no | Saw the soapbar already on the countertop and reasoned "perhaps the task is done"; missed that it must be cleaned; looped countertop↔cabinet; one `move` without holding it |
| 18 | put two pillows on sofa | yes | 1st only | Carried pillow 1 to the sofa and didn't place it, then went sofa↔armchair ×8 while pillow 2 was visible |
| 4 | heat apple → garbagecan | step 46 | no | Picked up a **potato** instead and tried `heat … with stoveburner` ×3 (invalid: heating only works in the microwave); found the apple at the end but its hands were full |
| 17 | cool lettuce → countertop | never | — | Never visited countertops 2–3; switched to a **tomato** |
| 12 | put two soapbars in garbagecan | never | — | Never visited the toilet, where the soapbars were; `examine garbagecan 1` ×18 |

### Patterns (hypotheses, n=7)
1. **Saw the target but didn't act on it** (2, 15, 20, plus 18 for the 2nd object). This is a
   *task-semantics* error: the model doesn't know that ALFWorld's "look at X under lamp" =
   pick up X, go to the lamp, `use` it. Both look_at failures show this.
2. **Never found the target** (12, 17). This is *exploration*: under partial observability,
   it is not necessarily a reasoning mistake (task prompt rule).
3. **Object substitution** (4: potato for apple; 17: tomato for lettuce).
4. **Repetitive loops** at the end of 6 of 7 failures (≤ 4 distinct actions in the last 20 steps).
5. **Invalid actions are state hallucinations**, not format errors: heating on a stove,
   taking with full hands, moving an object it isn't holding, going to a cabinet that doesn't exist.
6. The thinking often speaks of "the user" and "the problem", as if solving a puzzle rather
   than acting as the agent.

## Smoke test vs run 2 (first 5 tasks)
The first 5 games were the same, with the same seed. **The actions were identical** for every
step the two runs share; the thinking was identical at 107 of 110 shared steps. So:
- Going from 30 to 50 steps **rescued neither failure**. Task 4 found the apple at step 46
  but was already holding the wrong object. Its failure is **not just the step limit**.
- Ollama with a fixed seed is (almost) deterministic. That's good for reproducibility, but it
  means **one seed gives no measure of variance**. Repeats need different seeds.

## Limitations
- n=20, one seed, one model. The CI is wide.
- valid_unseen draws on few rooms (308, 424, 10, 219). Near-duplicates exist: the two
  Mug–DeskLamp-308 games went 1 fail / 1 success.
- The failure categories are one reader's labels. They need a rubric and a second check
  before being used as critic labels.
