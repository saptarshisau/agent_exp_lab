# Handoff

_Last updated: 2026-11-02_

## Where we are
**Task 1: smoke test (3/5) and run 2 (13/20) done; failures analysed.** The project follows the supervisor's
plan, **Environment-Aware Causal Debugging for LLM Agents**: a reasoning SLM runs
zero-shot on ALFWorld and we collect its thinking traces. Later, a separate small critic
is fine-tuned on its failures. See D-003 to D-006 in `DECISIONS.md` and `MEETINGS.md`.

## Must-read for a new session
1. `references/task1-prompt.md`: the task brief and its **strict approval rules** (§11).
2. `MEETINGS.md`: what the supervisor agreed and clarified.
3. `COMMANDS.md`: every command run so far, explained. **Keep appending to it.**

## Established (2026-11-01)
- **Model:** Qwen3-4B via Ollama (`qwen3:4b`, 2.5 GB), approved by the user (D-005).
  With `"think": true`, Ollama returns the reasoning in `message.thinking`, separate from
  the answer in `message.content`. In one test step it produced about 1,440 output tokens
  in 41 s (about 38 tok/s).
- **ALFWorld:** installed in `.venv` (Python 3.11, alfworld + textworld 1.7.0). The data is
  in `~/.cache/alfworld` (2.2 GB). Game counts: train 3553, valid_seen 140,
  **valid_unseen 134**.
- **Interface, verified:**
  - `textworld.gym.register_games([...], EnvInfos(won, admissible_commands, extras=[gamefile]), wrappers=[AlfredDemangler, AlfredInfos])`,
    then `env.reset()` and `env.step([action])`.
  - Each step returns the observation, score, done, and `info['won']` /
    `info['admissible_commands']`.
  - An invalid action returns `"Nothing happens."`.
  - The task text is in the first observation ("Your task is to: …").
- AgentDebug's ALFWorld prompt gives the model the admissible actions and a recent
  history window (paper Fig. 17).

## Smoke test 1 (2026-11-01, `runs/20261101-150036/`, git-ignored)
Settings: qwen3:4b, valid_unseen, 5 tasks, `--max-steps 30`, seed 0. **3/5 succeeded.**
Total run time was about 2 h 15 min. 110 steps in all, with **0 invalid actions**, **0 missing thinking
traces** and `done_reason=stop` at every step.

| Task | Result | Steps | Notes |
|---|---|---|---|
| pick_and_place (soapbottle) | ✅ | 4 | Matches the expert plan |
| look_at_obj_in_light (mug) | ❌ | 30 | Turned on the lamp **before** holding the mug. Saw mug 3 at step 13 but never took it. Then looped (`look` ×11, desk 1↔2 ×16). Thinking says the mug must be "under" the lamp, which is a misreading of the task |
| clean (bowl) | ✅ | 21 | Long search, with sinkbasin revisited 6 times |
| heat (apple) | ❌ | 30 | Never saw an apple. It was in the **garbagecan** (per the expert plan), which was never visited. Step 27 sent `help`. Probably an **exploration** failure, not a reasoning error |
| cool (potato) | ✅ | 25 | Systematic cabinet and drawer search |

Observations (from this run only, n=5, so these are not findings):
- The thinking often refers to "the user" and "the problem", as if solving a puzzle rather
  than acting as the agent.
- The two failures are different in kind: a **task-semantics misunderstanding with a loop**
  vs **a search that runs out of steps**. That's the distinction the task prompt says to keep.
- About 25–80k output tokens per task and about 35 min for a 30-step failure.

## Uncertain
- **Speed:** 65 s per step on average; a 20-task run takes about 9.5 h of model time.
- Whether the failure categories hold up under a written rubric and a second labeller.
- Variance: with one fixed seed the runs are nearly deterministic.

## Run 2 done (`runs/20tasks-50steps/`): **13/20 succeeded (65%)**
Full analysis: [`results/run2-20tasks-50steps.md`](results/run2-20tasks-50steps.md).
In brief: 9 invalid actions in 526 steps, all state hallucinations; 0 missing traces. 7 failures:
3 saw the target and didn't act on it (task-semantics), 2 never found it (exploration),
2 picked up the wrong object, and 6 of 7 ended in loops. Fixed seed → identical actions to the smoke
test, so 30→50 steps rescued nothing.

## Exact next step
1. Discuss the results with the user and the supervisor. Decide how to turn the failure
   patterns into a **labelling rubric** for the critic's training data.
2. Decide whether we need more data (more tasks or seeds) before Phase 2, and write
   `docs/EXPERIMENT_PLAN.md`.
3. Back up `runs/` (it's git-ignored and holds the only copy).
