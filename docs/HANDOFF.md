# Handoff

_Last updated: 2027-01-01_

## CURRENT STATE (read this first; older sections below are history)
- **FINAL EXPERIMENT DONE (2027-01-01, D-018):** all 22 setups 60/60, no errors or replay mismatches; first 20 seen games equal the earlier runs.
  Unseen wins: P1 29 alone / 28 rules; P1-FB 53 / 56 (no-reason 55, B4 52, C2 55); P1-FB seed 1 46 / 53; control 48 / 49.
  **Claim:** feedback notes teach the 0.6B to respond to a checker (repeats 0.5-3% vs control 90%). Not shown: better solo play, or that the reason
  matters. Most of the solo gain over P1 also appears in the control. Full write-up: PAPER §9.7. Table: `python3 src/final/final_report.py`.
- **How to state the Phase 3 result (clarified 2027-01-01, no new runs):** don't credit 56 vs 28 to the feedback notes, since P1-FB also had more
  data. The fair test is the control: with rules 56 vs 49 (p=0.039, uncorrected), seed 1 53 vs 49 (p=0.29), so suggestive only. Without the
  reason, repeats rise from 0.5% to 24% but wins don't clearly change. "Copy 1 / copy 2" in chats = training seeds 0 / 1, not checkpoints.
- **NEXT: decide the second benchmark with the user** (ScienceWorld or ProcWorld). Then the "later" list: P2 / P1-matched (reasoning), more seeds.
  Still open: the user's hand check of labels, telling the supervisor. Older "Next" notes below are superseded.
- **`docs/PAPER.md` = full paper draft (2026-12-27), README updated.** Both include the final experiment (updated 2027-01-01).
- **Live test DONE (2026-12-01), 60 valid_unseen games:** B0 40, B4 40, B1 rules 55, C1 57. Exact McNemar: C1 vs B0
  p=0.0002, C1 vs B4 p=0.0002, C1 vs B1 p=0.69.
- **New direction (D-015):** Qwen3-0.6B fine-tuned as the player. Plan came from the session "0.6B MAIN AGENT tuning idea".
- **Data built:** `src/player/make_agent_sft.py` -> `runs/sft-agent/{p1,p2,p1-matched}` (2,758 / 1,403 / 1,403 train examples,
  limit 2,304 tokens). Checked: trained text is exactly thinking+action, every action was in the allowed list.
- **P2 data is skewed:** the limit drops long traces, so it keeps only 36 of 197 lamp steps and 512 of 1,494 steps
  after step 10. `p1-matched` = P1 on P2's steps, for a fair P1-vs-P2 comparison.
- **P1 TRAINED AND PLAYED (2026-12-25), first 20 valid_seen games:** 4B 11, **P1 10**, untrained 0.6B 0 (no thinking) and
  0 (with thinking). P1 vs 4B: 2 games only P1 won, 3 only the 4B won. P1 0.6 s/step vs 60.5 for the 4B. Checkpoint 2760 (last, lowest val loss
  0.045, still falling). Runs: `runs/player-{p1-s0,base-nothink,base-think}-vs20/`; adapters `runs/players/p1-s0/`; chain `scripts/train_p1.sh`.
- P1 by type: pick 4/4, heat 3/3, two 2/3, cool 1/3, clean 0/3, lamp 0/4. First rule alarm in its 10 losses: E1 loop 7
  (repeating `examine X`), E6 1, E2 2 (games 15 and 17: really ran out of search steps). 3 of the 10 wins were in rooms with no won train game.
- **P1 + B1 RULES DONE (2026-12-27), same 20 games: 9 wins (P1 alone 10): 0 rescued, 1 harmed (game 12).** P1 ignores feedback: on 306
  alarms it repeated the rejected action 285 times (E1 266/269). The 4B did so 3 of 293 times (its 60 valid_unseen games, other games).
  Likely cause (hypothesis): P1 never saw feedback in training. Run: `runs/live-b1-player-p1-s0-vs20/`, script `scripts/play_p1_b1.sh`.
- So don't run P1 + critic / B4 as is: they use the same feedback channel. **P1-FB DONE (2026-12-27, D-016), same 20 games: 16 alone, 18 with B1**
  (4B 11; P1 10 / 9). Repeats 1 of 47 alarms (P1 285/306). With rules: 2 rescued (2, 9), 0 harmed. Lost: 15, 17 (target never seen).
  Data `runs/sft-agent/p1-fb/`; adapters `runs/players/p1fb-s0/` (checkpoint 3582, lowest val loss); `scripts/train_p1fb.sh`; runs
  `player-p1fb-s0-vs20`, `live-b1-player-p1fb-s0-vs20`. No test game or prompt in training; games 14, 16, 20 share task+room with one.
  Confound: more data and planner targets, so the cause of 10 -> 16 is open. **Reworded test DONE (2027-01-01, D-017):**
  18/20 with both new wordings, same games won, 1 repeat of 31 alarms each. One-step probe on 147 situations (valid_seen 21-60): correct
  82% without a note, 84-88% with; repeats 8 -> 0. So wording doesn't matter, but use of the REASON is unproven. `scripts/reworded_test.sh`,
  `run_live.py --wording`, `src/critic/reworded.py`, `src/player/probe_feedback.py`. Next: same alarms with a no-reason note; then C2/B4 on P1-FB; a control
  trained without feedback notes; then valid_unseen. Next benchmark ideas: ProcWorld (no code link found), ScienceWorld.
- Players run through `src/agent/player_server.py` (mlx, imitates Ollama; same sampling as the 4B); `ALFWORLD_MODEL_URL` points the runner at it.
- The untrained 0.6B often copies the list bullet ("- move ..."), which the frozen parser counts as invalid. Count these
  separately before blaming its choices.
- Still open: user's hand check (label-check-50.md), supervisor on B1 finding, offline test on valid_unseen,
  labelling the live runs.

## Where we are
**Task 1: smoke test (3/5) and run 2 (13/20) done; failures analysed.** The project follows the supervisor's
plan, **Environment-Aware Causal Debugging for LLM Agents**: a reasoning SLM runs
zero-shot on ALFWorld and we collect its thinking traces. Later, a separate small critic
is fine-tuned on its failures. See D-003 to D-006 in `DECISIONS.md` and `planning/MEETINGS.md`.

## Must-read for a new session
1. `references/task1-prompt.md`: the task brief and its **strict approval rules** (§11).
2. `planning/MEETINGS.md`: what the supervisor agreed and clarified.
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

## Phase 2 plan (2026-11-08)
- Plan PDFs: `reports/01-alfworld-splits-and-labelling.pdf` and `reports/02-phase2-critic-plan.pdf` (v2).
- Literature check done (see `literature/LITERATURE.md`, "Phase 2 related work"). **The Intervention Paradox
  (arXiv:2602.03338) already has a 0.6B outcome-trained critic on ALFWorld that predicts failure
  well but barely helps.** The plan is reframed: our typed, step-level, environment-grounded critic
  (with traces) vs their style of critic (baseline B4).

## Phase 2 train collection: STOPPED after game 76 (2026-11-16 night) for the oracle test (D-007)
- Detached handover `scripts/handover_to_oracle.sh` (log `runs/handover.log`) stops the train run once game 76
  finishes, then starts `src/labelling/oracle_critic.py` (log `runs/oracle.log`). Resume train later with the COMMANDS.md
  command (game 77 reruns from scratch). 39/75 succeeded before the stop.
- Plan v2 handed over from another session; it is the current plan (RQ, H1–H3, B0–B4, C1/C2,
  splits, ~230 h of compute in chunks of up to ~60 h). The details are in `reports/02-phase2-critic-plan.pdf`.
- Command: `docs/COMMANDS.md` (top). Output: `runs/train-300/` (task_NNN.json), log: `runs/train-300.log`.
  Runs detached (nohup + caffeinate, see COMMANDS.md). The first launch, in the app's terminal tab, died at 05:17 when the app restarted; it was relaunched detached at 10:40. Game 5 restarts from step 1 (partial file overwritten). ~28 min/game → 300 games ≈ 140 h. The user stops and resumes it in stretches of up to ~60 h.
- Pilot runs backed up: `~/Documents/agent-experience-lab-backups/runs-20261114.tar.gz`.
- Runner changes: `--resume` (skips finished games, refuses if settings or games differ) and `--sample-seed`.
  Tested on 2 train games × 1 step. The valid_unseen pilot game list is unchanged.
- Not yet: supervisor sign-off on v2, the parallel-throughput test, the 40 valid_seen runs, the 40 new test games, the labeller (check replay determinism first).

## Labeller (2026-11-14): `src/labelling/label_runs.py`, v0.3
- Replays each saved run in ALFWorld (no model), reads the hidden facts, and asks the PDDL planner
  (policy_commands) for the remaining plan at every step. Labels: NO_ACTION, E1 loop, E2 state
  hallucination, E3 wrong object, E4 ignored target, E5 missed goal action, R unexplained regress, OK.
  It never reads the thinking traces. Output: `runs/labels/<run>/task_NNN.json`.
- **Replay is deterministic:** 0 mismatches on all 25 pilot runs + 4 train runs checked.
- The planner knows hidden object locations, so it is used only for progress and the suggested action.
  `planner_next_uses_hidden_info` flags suggestions that leak. Live feedback must not leak (open question).
- v0.1 on the 20 pilot runs: E2 = 9, matching the 9 invalid actions in the write-up. False alarms were fixed
  in v0.2: E4/E5 now need the agent to walk away or regress, and E5 only counts actions on the target.
- E1–E5 come from only 7 failures, so they are a starting set. The `R` bucket exists to find missing
  types (wrong placement, skipped cleaning/heating, task misreading). Freeze the taxonomy after
  ~50–100 train games, before training any critic.
- The planner is slow on some games (pilot task 18: ~7 min).
- **v0.3 checked on the 7 pilot failures: it matches the hand analysis** (002 E4 after the mug is seen at step 13; 004 E3 potato +
  E2 stove; 012 E1 examine-loop; 017 E3; 018 E5 pillow not placed). It also found what the hand analysis missed: 015 first took a
  **soapbottle** (E3) and so couldn't take the soapbar it then saw; 020 took a **cd** (E3) before the book.
  All 7 R steps (015, 020) are one pattern, **walking around holding the wrong object while the planner says put it down**:
  It is NOT a type of its own: E3 always fires first, and the wandering is its consequence.
  Pilot labels: `runs/labels/20tasks-50steps/`.
- **v0.4 (2026-11-15), after the batch-1 R review (train games 1–25 + 26, 27):** added **E6 skipped transformation**
  (clean/heat/cool task, target put into the goal receptacle before transforming it; plan grows). 5 of 6 train R steps
  (games 15, 21×2, 22, 27); 3 of those games still won. 0 hits in the pilot. The other R (game 12 step 12) is a
  one-step detour. Game 23's R is a consequence of E3. E6 is a no-replay rule (`finish()`), so
  `--reclassify` updates old label files in seconds.
- Speed: plan cache keyed on the fact set (exact: pilot relabel identical) + `--workers 4`. Some maps still need
  ~65 s per planner call (train game 4: 5.3 h to label; add a per-game time limit before batch 2). Labelling uses CPU only and runs fine beside the train run.
- "Usable failure" for the oracle = feedback on the first error could plausibly change the outcome. Exploration
  failures don't count (e.g. game 23: apple in the garbage can, never searched; first error a harmless E2 no-op).

## Batch-2 R review + oracle candidates (2026-11-15, games 1–50)
- Batch 2 (26–50): 5 R steps (game 28 ×4, game 42 ×1), all consequences of an earlier E3/E6 or one-step detours.
  **No new type.** E6 now 9 hits (incl. game 51 ×3), all checked correct. One more clean batch → freeze taxonomy.
- Game 34 hit the 30-min label limit (complete=false, 33 steps); its first error E3@2 is still known.
- 26 failures in 1–50. Usable for the oracle (feedback on the first real error could change the outcome):
  - target visible, actionable: 2 E4@5, 14 E1@7, 21 E6@9, 28 E4@7, 48 E4@10, 50 E4@5, 12 E1@14 (R@12 is a detour)
  - early wrong object (E3): 17 @25, 25 @7, 29 @2, 34 @2, 42 @2
  - marginal (late): 36 E5@40, 18 E1@41/E5@48, 44 E1@21 (target unseen)
  - not usable, exploration (target never found, first error a harmless E2 'go to' no-op on a co-located
    receptacle): 4, 5, 9, 11, 23, 33, 38, 40, 41, 45; 39 (E3 at step 47, too late)
  → **12 usable (+3 marginal) ≥ 8: enough to start the oracle.** ~11/26 failures (42%) are exploration
  failures that error feedback can't fix: an upper bound on what any critic can rescue (matters for H1).
- Oracle design consequence: trigger on the first *consequential* error; skip E2 'go to' no-ops.
  E3 feedback ("a pan is not a pot") uses only visible info, so it doesn't leak.

## Oracle test: DONE (2026-11-18, 36/36 game-arms, runs/oracle/, log runs/oracle.log)
- Rescued: A specific feedback 10/12, B generic warning 8/12, C re-ask 1/12.
  Exact McNemar: A>C 9-0 p=0.004, B>C 7-0 p=0.016 (both pass Bonferroni 0.017), A vs B 3-1 p=0.625.
- Reading: in-episode feedback at the error step rescues most usable failures; resampling doesn't. Timing
  (detection) seems to matter more than the message content (hypothesis; 12 games can't settle A vs B).
- A failed on 34 and 42 (both E3@2): rules fired correctly; the agent lacked direction ("don't take it" gives no
  next step) and it became an exploration failure. 42 failed in all arms (towel/handtowel loop, never searched).
- Report: docs/reports/04-oracle-test-results.pdf = Claude Doc https://claude.ai/artifact/Myot9MTreLCm4iqeARuCr9
  (doc name still says "Interim"; rename on claude.ai). Design doc PDF: docs/reports/03b-oracle-critic-why-and-when.pdf.
- Proposals for the supervisor: add a "detect-only" baseline (trained detector + generic message) to plan v2;
  report detection precision/recall as a primary metric; decide whether feedback may suggest a next step.

## Batch-3 labelling + R review (2026-11-18, games 51-76): no new error type -> taxonomy v0.4 FROZEN (D-009)
- Labelled 59-76 (51-58 were done earlier). 3 R steps in 2 games, both downstream of an earlier error:
  58 (E3@2, carries a mug for a "cup" task to the cabinet) and 51 (E6 x3: put 3 uncleaned soapbars in the
  cabinet, closed it, then walked away; E4 can't fire because the target sits in a closed receptacle).
- Game 72 INCOMPLETE (30-min time limit hit at 6 steps; slow planner, like game 4). Relabel it alone later
  without a limit if its labels are needed.
- Train run RESUMED 2026-11-18 11:12 at game 77 (detached). ~0.54 h/game -> games 77-300 ~120 h.

## Batch-4 labelling + R review (2026-11-19, games 77-101): no new error type, taxonomy stays frozen
- 25 games: 16 success, 9 failure, none incomplete. Log: runs/label-batch4.log (games 102-112 also labelled).
- 15 R steps in 5 games (81, 82, 94, 96, 99). All are aftermath of an earlier E3/E6: the agent carries the
  wrong object and walks between the goal spot and another place; the planner wants it to drop the object.
  E1 catches the oscillation only once a pair repeats 3x (82, 94, 99), and never in 96, where the agent
  alternates countertop 2 with *different* places. Possible E1 blind spot; noted, not fixed (taxonomy frozen).

## Batch-5 labelling + R review (2026-11-20, games 102-126; 127-146 also labelled): no new type, but an E1 bug
- 25 games: 14 success, 11 failure, none incomplete. Log: runs/label-batch5.log.
- 12 R in 7 games: 108/118/120/124 carry a wrong object (E3 aftermath); 123 after E6/E4; 110 puts the bowl
  back after an E1 loop; 126 R@5 is the first step of a loop that E1 only flags from the 3rd repeat.
- E1 BUG (not a new type): `first_len` = plan length at the pair's *first* occurrence. If the plan shrank
  once after that, a later loop is never flagged. Across games 1-146: 127 steps in 11 games are repeat>=3
  pairs labelled OK (146: all 50 steps OK, look/examine loop at plan len 1 next to the book; 116: 37; 108: 14).
  Proposed fix: compare with the plan length at the pair's *previous* occurrence, then relabel. FIXED 2026-11-21 (D-010).

## Labelling games 147-207 + R review (2026-11-21, old E1 rule): no new type confirmed
- 61 games: 38 success, 23 failure, none incomplete. Log: runs/label-batch6.log. Train run at game 208.
- 14 R in 10 games. Most are aftermath again: carrying a wrong object (153, 155, 173, 184, 196) or a loop/E2 run (195, 204).
- Candidate pattern (watch, not added): "puts the target down at a non-goal place". 6 R steps across all games
  (110, 158, 166, 170, 204 + one more); 3 are look-at-under-lamp tasks where the agent sets the object down
  instead of using the lamp. Same move in heat tasks is already caught as E5 (11 steps). Too few to unfreeze.
- E1 bug also here: 29 looping steps labelled OK in 158, 194, 206 (FIXED, D-010).

## E1 fix applied (2026-11-21, labeller v0.4.1, D-010)
- All 207 label files reclassified (no replay). 501 OK -> E1, 2 E1 -> OK, nothing else changed.
  Totals now: OK 4278, E1 1710, E2 210, E4 166, E5 126, E6 106, R 59, E3 54. v0.4 backup kept.
- New games: label with the usual `--skip-existing` command (v0.4.1 applies E1 in finish()).

## Labelling games 208-263 + R review (2026-11-22, v0.4.1): no new type
- 208-239: 16 success, 16 failure; 240-263: 16 success, 8 failure. Game 234 INCOMPLETE (8/50 steps, slow
  planner; a success). Labelled by the watcher scripts/label_until.sh (stopped after 260). Train run at game 266.
- 10 R steps in 9 games: carrying a wrong object after E3 (208, 216, 237, 257), closing a receptacle on a wrong
  object (233, 261, like 173), and the "puts the target down at a non-goal place" candidate (239 after E6; 260,
  a look-at-under-lamp task). Candidate now 8 R steps, 4 of them look-at tasks. Still watch-only.

## TRAIN SPLIT DONE (2026-11-23 ~20:40): 300/300 games, all labelled (v0.4.1)
- Success 167/300 (55.7%). 9,909 labelled steps: OK 6335, E1 2472, E2 336, E5 247, E4 231, E6 131, E3 85, R 72.
- First error in the 133 failures: E3 38, E2 36, E1 24, E6 12, E5 10, E4 9, R 2, none 2.
- Incomplete labels (30-min limit): 34 (33/50), 72 (6/50), 234 (8/50, success), 270 (4/50), 276 (21/50).
  Games 1-27 have no `complete` field (labelled before the limit existed; they are complete).
- R review 264-300: 4 R in 3 games. 288 = wrong-object aftermath (E3). 278 = target put down in a look-at task
  (candidate pattern: now 9 R, 5 in look-at tasks). 292 step 25 = walked away from an unopened fridge that hid
  the potato: exploration, not an error (R flags it only because the planner sees hidden state).
- Next per plan v2: valid_seen (~40 games, agent only) -> dataset pairs from train labels -> critic.
  valid_unseen (60 = 20 pilot + 40 new) only at the very end.

## valid_seen run + pair builder (started 2026-11-24 00:43)
- valid_seen run: 60 games (10 per type; user chose 60 over plan v2's 40, D-011), same agent settings as train.
  Detached: runs/valid-seen-60/, log runs/valid-seen-60.log, ~30 h. Labelling watcher
  `scripts/label_until.sh runs/valid-seen-60 060` labels games as they finish (log runs/label-valid-seen-60.log).
- `src/critic/build_pairs.py` (new): one pre-action example per labelled step. input_c1 (with truncated thinking,
  start+end 2000 chars) / input_c2 (no thinking); k=5 past steps; target {status, error_type, feedback
  (visible-only templates), suggested_action (planner next, only if no hidden info)}; outcome for B4.
  R and NO_ACTION left out (counted). `--e1-max-per-loop N` caps long loops (decision still open).
- train-300 -> runs/pairs/train-300.jsonl: 9,837 examples (+72 R left out = 9,909). Input median 3.7k chars
  (~1k tokens), max 7.8k. E1 streak position 10+: 1,110 of 2,472 E1. Cap 3 -> 756 E1 (file -e1cap3).
  Checked: no step's own result leaks into its input (109 apparent hits are repeats of earlier text).
- Still to do before training: the user's hand check; decide the E1 cap / class weights; supervisor
  sign-off; approval to install mlx-lm + download Qwen3-0.6B.

## VALID_SEEN DONE (2026-11-25 ~16:06): 60/60 games, all labelled (v0.4.1)
- Success 34/60 (57%). 2,007 steps: OK 1292, E1 474, E2 107, E6 38, E5 33, E4 32, E3 15, R 16.
- Power cut 2026-11-24: Mac slept on 1% battery 08:52-10:19; game 14 ended "error" (not a real result),
  rerun from step 0 on resume. Incomplete labels (30-min limit): 012 (27/47), 042 (7/50).
- R review (16 R, 9 games): all aftermath or harmless, no new type (D-009 holds).
  - Target put down at a non-goal place: 002, 032 (look-at), 018 -> watched candidate now 12 R.
  - New candidate (watch only): goes to the goal receptacle holding the target, leaves without placing it
    (closed receptacle): 018 @7/9, 036 @8/11, both pick_two.
  - Closing a receptacle after a wrong-object put / open-close dithering: 022, 040, 059 (after E3).
  - 030 (after E3), 051 (inside an E1 oscillation).
- Pairs: runs/pairs/valid-seen-60.jsonl = 1,991 (+16 R left out); cap3 file 1,663. Input max 5.4k chars.
- 2 valid games are other trials of the same task + room as a train game (016~train 238, 021~train 021).
- Pilot labels (runs/labels/20tasks-50steps) reclassified to v0.4.1: 46 OK->E1, no first error changed
  (backup -v0.4-backup). Pilot config = current agent (prompt, model params, seeds), so it is reusable as B0.
- docs/planning/EXPERIMENT_PLAN.md written (draft): data, critics, training, selection rule (τ at <=5% alarm on OK),
  test, hypothesis tests, gates. OPEN: E1 cap, intercept-and-retry live loop.

## Critic training (started 2026-11-27 ~00:25, detached)
- User approved mlx-lm + Qwen3-0.6B + GPU jobs (D-012). `.venv-train` (mlx-lm 0.32.2). `src/critic/make_sft_data.py`
  -> runs/sft/{c1,c2,b4}; `src/critic/score_critic.py` (one forward pass per example: P(error) vs P(ok), type digit;
  metrics + τ rule); `configs/lora-critics.yaml`; chain `scripts/train_critics.sh` (B2 score, then c1/c2/b4 x seeds
  0,1: train ~2.5 h + score 4 checkpoints ~1 h each; ~22 h total). Log runs/critics/train.log. Rerunnable.
- 2026-11-27: training OOM-crashed at ~iter 100 (batch of long examples) and sat idle a day. Fixed with
  grad_checkpoint: true (worst-case 40 longest examples tested OK); restarted 2026-11-28 00:30. ~3.5 h/run.
- B2 (untrained 0.6B, prompted) on valid_seen: error F1 0.01, macro-F1 0.12, AUROC 0.24 (worse than chance).
- Seed 0 results on valid_seen (best ckpt = 4000, the last, both still improving): C1 macro-F1 0.76, error F1 0.91;
  C2 0.75 / 0.91 (no trace effect yet); B4 failure AUROC 0.75 at 2k (scoring). All below B1 (0.92 / 0.95) on
  every type, incl. E4 (B1 0.64, C1 0.53). Seed 1 runs next (~12 h).
- Scorer memory leak fixed (full-vocab logits per position; killed at ~156 examples). Now flat ~1.5 GB.
- **B1 rule critic** (`src/critic/rule_critic.py`, CPU): error F1 0.95, macro-F1 0.92 on valid_seen (D-013,
  docs/results/b1-rule-critic-valid-seen.md). The labels are almost fully visible-rule-predictable, which
  threatens H3 and the point of a learned critic. Must go to the supervisor before the live test.

## Budget plan + live test pipeline (2026-11-28, D-014)
- User budget ~120 h (max 140). Plan ~118 h: seed-1 training, B0 on 40 new valid_unseen games, live B4 -> C1 -> B1
  on 60 games with prefix reuse. Dropped: live C2, 1.7B critic.
- Queued, all detached, each waits for the previous:
  1. scripts/train_critics.sh (seed 1 of c1/c2/b4; ends ~02:00 2026-11-29)
  2. scripts/after_training.sh -> B0: run_alfworld valid_unseen 60 into runs/valid-unseen-60 (games 1-20 = pilot,
     copied in with their v0.4.1 labels; checked the 60-game list starts with the pilot 20) + label watcher.
  3. scripts/live_chain.sh -> live b4, c1 (critic_server.py on seed-0 best ckpt + τ), then b1. Log runs/live.log.
     Stops if B0 is incomplete (e.g. after a sleep): then restart B0, then the chain.
- New code: src/agent/run_live.py (agent + critic loop, prefix reuse with prompt/response checks, rejected proposal
  kept, one retry with feedback + suggested action), src/critic/critic_server.py (HTTP, mlx). rule_critic.check now
  returns (type, hint). Tested: stub agent with b1 and c1 on valid_seen (full replays reproduce B0; feedback
  reaches the prompt; C1 generates its own feedback JSON). Not yet tested with the real agent.

## Exact next step
1. ~02:00 2026-11-29: check seed-1 results; B0 should have started. Check B0's first new game (021) looks normal.
2. When B0 finishes (~23 h): it labels itself; live chain starts. Check the first live game with the real agent.
3. Supervisor: the B1 finding (D-013). User: label-check-50.md.
4. After live: label live runs, compare rescued/harmed per critic (EXPERIMENT_PLAN §5-6).

## User working preferences (2026-11-14)
- Docs are for Claude's context only: keep the markdown minimal, and no README polishing until the project ends.
- COMMANDS.md: only the simple commands needed to run things, not internal ones.
- The user gave broad go-ahead to change files and run scripts. Long runs are launched DETACHED (nohup + caffeinate,
  parent PID 1), never in the app's terminal tab. The oracle needs the GPU, so it waits for a pause of the train run.
