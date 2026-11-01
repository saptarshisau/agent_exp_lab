# Handoff

_Last updated: 2026-11-01_

## Where we are
**Task 1: first smoke test done (3/5 succeeded); traces inspected.** The project follows the supervisor's
plan, **Environment-Aware Causal Debugging for LLM Agents**: a reasoning SLM runs
zero-shot on ALFWorld and we collect its thinking traces. Later, a separate small critic
is fine-tuned on its failures. See D-003 to D-005 in `DECISIONS.md` and `MEETINGS.md`.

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
- **Speed.** At about 40 s per step, a 50-step failed task takes about 30 minutes, so a 5-task smoke
  test could take 1–2 hours.
- Whether Qwen3-4B's thinking stays sensible as the history grows.

## Exact next step
1. Decide the next run with the user: the step limit (30 vs 50; the heat failure may just be
   the cap), the number of tasks (about 20, all 6 types) and whether to commit first.
2. Write `docs/EXPERIMENT_PLAN.md` before that larger run.
