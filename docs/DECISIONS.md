# Decisions

Newest first. Never delete an entry. To change a decision, add a new entry that
supersedes the old one and explains why.

---

### D-019 · 2027-01-01 · Folders by research stage
- **Decision (user):** `src/` split into `agent`, `labelling`, `critic`, `player`, `final`; `docs/` into `planning`, `literature`, `results`, `reports`,
  `references`, with PAPER, HANDOFF, DECISIONS and COMMANDS at the top. No behaviour change; older entries had their paths updated too.
- **Also:** LoRA settings and launch scripts moved from `runs/` (ignored by git) to `configs/` and `scripts/`, so the training can be repeated.
  `runs/critics/lora.yaml` -> `configs/lora-critics.yaml`, `runs/players/lora.yaml` -> `lora-p1.yaml`, `runs/players/lora-fb.yaml` -> `lora-p1fb.yaml`.
- **Imports:** scripts add `src/` to the path and import by folder, e.g. `from critic.rule_critic import check`. Run them from the repo root as before.

### D-018 · 2027-01-01 · One fixed final experiment for the 0.6B player
- **Decision (user approved the plan):** stop adding side checks on 20 games. Train two more players, then play 60 valid_seen + 60 valid_unseen
  games with fixed setups, then write up. New ideas wait on a "later" list.
- **Players:** P1, P1-FB, P1-FB seed 1, and a control (P1-FB's 4,775 examples and answers without the feedback notes). Each plays alone and
  with B1. P1-FB also plays with a no-reason note (B1's alarms), B4 and C2 (C1 needs reasoning, which these players don't write).
- **Main comparisons, fixed before any of these games ran** (valid_unseen, exact McNemar, Holm-corrected): (1) P1-FB+B1 vs P1+B1;
  (2) P1-FB alone vs control alone; (3) P1-FB+B1 vs P1-FB+no-reason. Everything else is descriptive.
- **Working claim (recommendation, not confirmed by the user):** a small agent must be taught to use feedback; correction examples do that.
- **Risks:** 60 games may miss small effects, and we won't add games afterwards. valid_seen helped pick checkpoints, so valid_unseen carries the conclusions.
- **Outcome (2027-01-01, valid_unseen):** (1) 56 vs 28, Holm p < 0.0001; (2) 53 vs 48, p = 0.45, not shown; (3) 56 vs 55, p = 1.0, not shown.
  Repeats with rules: P1 78%, control 90%, P1-FB 0.5% / 3%. P1-FB seed 1: 46 alone, 53 with rules.
- **Claim narrowed:** feedback notes teach the small agent to *respond to a checker*. Not shown that they improve solo play; (1) also includes
  the effect of more data (control alone 48 vs P1 29). B4 barely alarmed (3 unseen games), so that row says little.
- **Later:** reasoning players (P2, P1-matched), more unseen games, second benchmark (ScienceWorld or ProcWorld).

### D-017 · 2027-01-01 · Reworded-feedback test for P1-FB
- **Decision (user):** Same 20 games and B1 rules, new wording, no training. Two levels (feedback sentence only; all text around it too),
  plus a one-step probe on valid_seen games 21-60, because the 20 games raise few alarms.
- **Outcome:** 18/20 in every wording, 1 repeat each. The probe shows feedback removes repeats (8 -> 0) but adds little accuracy (82 -> 84-88%).
- **Still open:** whether the reason matters, or only that a note appears. Test with a no-reason note. (Done in D-018: no difference in wins shown.)

### D-016 · 2026-12-27 · Teach P1 to use feedback: good moves + correction examples
- **Decision (user):** Train a fresh 0.6B on P1's 2,758 good moves + 2,017 corrections (`src/player/make_correction_sft.py` ->
  `runs/sft-agent/p1-fb/`), then replay the same 20 valid_seen games alone and with B1. Then test with reworded feedback.
- **Corrections:** prompt + the live runner's feedback note -> a different, correct action. 1,098 from the 4B's real mistakes, 919 made at
  good steps from other actions the rules would flag. E1-E3, E5 400 each, E4 302, E6 115. The player never sees E-tags.
- **Targets never use hidden facts:** rule suggestion, planner action if nothing hidden, else an unvisited place (393 examples).
- **Why:** P1 repeated the rejected action on 285 of 306 alarms (4B: 3 of 293), and its training had no feedback notes.
- **Success:** few repeats AND more wins with rules than alone. **Risk:** learns our template wording, not feedback in general.
- **Fallback:** block the rejected action instead of explaining.
- **Outcome (2026-12-27):** repeats 1 of 47 alarms; wins 16 alone, 18 with rules (P1: 10 / 9). Both criteria met, but +2 with rules
  is not significant (p=0.5) and the wording was the training wording.

### D-015 · 2026-12-24 · Next direction: fine-tune Qwen3-0.6B as the main agent (player)
- **Decision (user):** Keep the trained critics; also LoRA-tune a fresh Qwen3-0.6B to PLAY by copying the 4B's
  OK-labelled steps from its 167 won train games. P1 = action only, P2 = thinking + action. Pick the better player
  on 20 valid_seen games, then test on the 60 valid_unseen games: untrained 0.6B, tuned alone, + rules (B1),
  + critic (C2 for P1, C1 for P2), + generic warning (B4). Compare with the 4B: 40 / B1 55 / C1 57 / B4 40.
- **Why:** Rules (55) nearly match C1 (57, p=0.69), so critic-vs-rules is a weak story. This uses the traces.
- **Hypotheses:** traces help a small player (P2 > P1); tuned 0.6B + feedback can match the 4B alone (40/60).
- **Risks:** copies style without learning to search; critics only know the 4B's mistakes; rules may win again;
  the player never saw a feedback message in training, so it may ignore critics (check before the 60-game runs).
- **Order (user, 2026-12-24):** P1 first, with the untrained 0.6B, on 20 valid_seen games; P2 and p1-matched only if P1 plays reasonably.
- **Not settled:** supervisor sign-off (user will tell them).
- **Revisit if:** the tuned player wins almost nothing on the 20 valid_seen games.

### D-014 · 2026-11-28 · Fit the rest into ~120 h: prefix reuse in live runs; drop live C2 and 1.7B
- **Decision:** The user's compute budget is ~120 h (max 140). Plan: finish seed-1 training (12 h), B0 on the
  40 new valid_unseen games (23 h), live B1 + C1 + B4 on all 60 (~76 h), runner + tests + scoring (~7 h).
  Live C2 and the 1.7B critic are dropped (H2 stays offline; 1.7B only if hours are left).
- **Prefix reuse:** a live run replays the game's B0 steps (no agent call) until the critic's first alarm,
  then runs the agent live. Valid because the critic is pre-action: before its first alarm the agent sees
  exactly the B0 inputs, and the agent is near-deterministic with fixed seeds (pilot). Replayed responses
  are checked against B0's; any mismatch is logged. Measured on valid_seen: B1 needs 69% of steps live
  (+717 retry calls), C1 64% (+695), B4 14% (+146).
- **Why:** The plan's 160 h (4 full live runs) is over budget; this keeps H1 (C1 vs B4) and B1 live.
- **Revisit if:** valid_unseen alarm rates make a run >20% over estimate (cut B1 or C1 live, never B4).

### D-013 · 2026-11-27 · B1 (visible rules) nearly reproduces the labels: flag before the live test
- **Finding:** B1 scores error F1 0.95, macro-F1 0.92 on valid_seen (docs/results/b1-rule-critic-valid-seen.md).
- **Decision:** Keep training (cheap, results needed either way), but don't start the ~100 h live test until
  the supervisor has seen this. H3 as worded can gain at most ~5 F1 points; live, B1 can give the same feedback.
- **Options to discuss:** (a) make B1 the main method and the paper about typed feedback vs B4's generic
  warning (H1 still stands); (b) target errors visible rules can't see (e.g. predict the first error before
  it happens, k steps ahead); (c) keep plan v2 and report the null result honestly.
- **Revisit if:** C1 clearly beats B1 on valid_seen (e.g. on E4) or the supervisor picks an option.

### D-012 · 2026-11-27 · Critic training started before the hand check (user approval)
- **Decision:** The user approved installing mlx-lm and downloading Qwen3-0.6B, and running GPU jobs without
  waiting for the hand check or sign-off. mlx-lm 0.32.2 in a separate `.venv-train` (keeps the frozen
  agent's `.venv` untouched). Train on the E1-capped file (cap 3, closes D-011's open point for now).
  B4 gets the same input as C1 (with thinking), so only the label differs. One pass (4,000 micro-batches
  of 2, accumulation 2), not 2 epochs: the loss is near 0.13 after 20 steps and one pass is ~2.5 h.
  Batch 4 runs out of GPU memory, so batch 2 x 2, with gradient checkpointing (2026-11-28: without it
  training crashed at ~iter 100). Checkpoints at 1k/2k/3k/4k.
- **Why:** The user wants progress while the hand check and supervisor wait. Retraining costs hours, not days.
- **Revisit if:** The hand check changes labels (rebuild pairs, retrain), or the supervisor wants 2 epochs.

### D-011 · 2026-11-24 · valid_seen = 60 games; pair-builder design
- **Decision:** (a) Run 60 valid_seen games (10 per type) instead of plan v2's ~40. (b) Critic examples are
  pre-action (task, initial obs, last 5 steps, admissible list, thinking for C1, proposed action -> typed
  target); feedback from visible-only templates; R and NO_ACTION left out of training (counted, not hidden).
- **Why:** (a) 40 games give ~18 failures, too few rare-error examples to pick a checkpoint reliably; 60 give
  ~26 for ~10 h more compute. (b) Pre-action matches the oracle test and the live loop (prevent, not
  diagnose afterwards). R is not a validated error type; many R steps are exploration or aftermath.
- **Open:** how to handle long E1 loops (cap per loop vs class weights); decide with the supervisor.
- **Revisit if:** the supervisor wants plan v2's 40, or a post-action critic.

### D-010 · 2026-11-21 · Fix the E1 loop rule (labeller v0.4.1); taxonomy unchanged
- **Decision:** E1 = the same (action, response) pair for the 3rd+ time *in a row with no progress between
  occurrences* (the streak resets when the plan is shorter than after the previous occurrence). It moved
  from the replay loop to `finish()`, so `--reclassify` applies it without replay. All 207 games relabelled.
- **Why:** v0.4 compared with the plan length at the pair's *first* occurrence; after any progress a later
  loop was never flagged (game 146: 50 looping steps, all OK). Found in the batch-5 R review.
- **Effect:** 501 OK -> E1, 2 E1 -> OK (game 153: a real step of progress resets the streak); no E2-E6/R
  change. First error moved in 3 games (044, 076 two steps earlier; 146 None -> E1@9). Label-check-50 items
  unchanged. Backup of v0.4 labels: runs/labels/train-300-v0.4-backup/. The oracle test (done) used v0.4 E1.
- **Revisit if:** the hand check shows E1 false positives (e.g. legitimate re-checks counted as loops).

### D-009 · 2026-11-18 · Freeze the error taxonomy at labeller v0.4
- **Decision:** No new label types after batch 3. E1-E6 + E2/NO_ACTION/R/OK stay as in v0.4.
- **Why:** Two batches in a row (26-50, 51-76) with no new repeating R pattern. The batch-3 R steps (games
  51, 58) are consequences of an earlier E6/E3, which is already the first error.
- **Revisit if:** A later batch shows a new pattern in several games that is not downstream of an earlier error.

### D-008 · 2026-11-15 · Add E6 "skipped transformation" to the labeller (v0.4)
- **Decision:** New label E6: in a clean/heat/cool task, the agent puts the target in the goal
  receptacle before transforming it. The pilot's "carrying the wrong object" pattern is not
  given its own type.
- **Why:** The batch-1 R review (train games 1–27) found 5 of 6 R steps follow this pattern,
  in 4 games. The wrong-object pattern always follows an E3, which is already the first error.
- **Alternatives considered:** Wait for more data (rejected: the pattern is clear and the
  rule is exact). Merge into E5 (rejected: E5 is a missed goal action; this is the opposite,
  a goal action taken too early).
- **Revisit if:** The batch-2 R review finds another repeating pattern (add E7, agreed with
  the user), or E6 fires where the transformation was actually done.

### D-007 · 2026-11-14 · Phase 2 train-run collection started (plan v2)
- **Decision:** Run the frozen agent on 300 train games (`runs/train-300/`): 50 per task type,
  `--seed 0` picks the games, `--sample-seed 0`. The agent setup is frozen: qwen3:4b, the
  system prompt in the script, 50 steps, full history, num_ctx 16384, think=true.
  The runner now has `--resume` and a separate `--sample-seed`.
- **Why:** The user approved starting the collection before the supervisor signs off on v2.
  Train runs are needed for every v2 critic (C1, C2, B4), whatever the final framing.
  300 unique games give more rooms than 150 games × 2 seeds.
- **Revisit if:** The supervisor changes plan v2, or the critic needs repeated runs per game
  (then add `--sample-seed 1`).

### D-006 · 2026-11-01 · Second run: 20 tasks, 50 steps
- **Decision:** The script's default is now `--n-tasks 20`. `--max-steps` stays at 50. The
  smoke test used 30.
- **Why:** The smoke test (3/5) showed the pipeline works. 5 tasks is too few to say
  anything, and `pick_two_obj` hadn't run yet. A 50-step limit gives exploration failures
  (like the heat/apple task, which hit 30 steps without visiting the garbagecan) room to
  finish. It's also the limit commonly used in LLM ALFWorld work (*unverified*).
- **Notes:** With seed 0, the first 5 games are the smoke-test games, so we also get a
  30 vs 50 comparison on them. The split comes out as 4 pick_and_place, 4 look_at and 3
  each of clean/heat/cool/pick_two. valid_unseen draws on only a few rooms (308, 424, 10,
  219), and some games are near-duplicates (e.g. two pick_two SoapBar→GarbageCan-424 trials).
- **Revisit if:** The run takes too long to repeat. The estimate is about 12–15 h at about
  70–80 s per step.

### D-005 · 2026-11-01 · Main agent: Qwen3-4B via Ollama; ALFWorld text-only in a Python 3.11 venv
- **Decision:** Use `qwen3:4b` (4-bit, 2.5 GB) served by Ollama with `think: true`. Install
  ALFWorld text-only (`pip install alfworld`, not `[full]`) in `.venv` with Python 3.11.
- **Why:** It's small and fits the M3 Pro's 18 GB. Native thinking mode, and Ollama
  returns the thinking in its own field, so we don't have to parse or reconstruct it.
  Ollama was already installed. It's the same family as AgentDebug's Qwen3-8B, which
  gives a rough reference point. Text-only ALFWorld is all the task needs.
- **Alternatives considered:** Qwen3-8B (about twice as slow), DeepSeek-R1 distills (maths-tuned and
  weak at following formats; *unverified*), Qwen3.5-2B/4B (newer, less evidence), and
  MLX or HF transformers instead of Ollama (more setup, and we'd have to parse thinking ourselves).
- **Revisit if:** Qwen3-4B's success is near zero or its traces are unusable (then try
  Qwen3-8B), or speed makes runs impractical.

### D-004 · 2026-11-01 · Process: the Task 1 prompt's approval rules govern implementation
- **Decision:** Follow the strict rules in [`references/task1-prompt.md`](references/task1-prompt.md)
  §11: get explicit approval before any model choice, download, install, environment
  change, experiment, framework choice or architecture change. Work in its 12-step order.
- **Why:** The user wants to stay involved in every implementation decision, and the
  supervisor's plan is deliberately incremental.
- **Revisit if:** The user grants standing approval for a class of actions, for example
  re-running an approved experiment script.

### D-003 · 2026-11-01 · New direction: reasoning SLM on ALFWorld, then a fine-tuned critic (supersedes D-002)
- **Decision:** The project is now **Environment-Aware Causal Debugging for LLM Agents**,
  following the supervisor's plan (see [`planning/MEETINGS.md`](planning/MEETINGS.md)). Phase 1 runs a
  pretrained reasoning SLM zero-shot on ALFWorld and collects reasoning traces and
  trajectories. A separate critic SLM is fine-tuned on failures later. AgentDebug
  (arXiv:2509.25370) is the anchor paper. The experience-replay and memory-gating
  questions (D-002, old RQ-1 to RQ-3) are **set aside**, not refuted. The memory
  literature stays in `literature/LITERATURE.md` as background.
- **Why:** This is the direction agreed with the supervisor. It is still about agents
  learning from failures, so the repo, its neutral name and its history carry over
  (D-001).
- **Alternatives considered:** Starting a new repo. Rejected: the topic family is the
  same, and the decision log is useful evidence of the research process.
- **Revisit if:** Phase 1 shows that small reasoning models can't produce usable ALFWorld
  trajectories, for example a near-zero success rate or unusable traces.

### D-002 · 2026-10-28 · Don't treat "failure memory" as the contribution
- _Superseded by D-003 (2026-11-01)._
- **Decision:** Reframe the starting idea from *storing failure lessons* towards
  *deciding when a stored lesson should influence action* (trust / adapt / reject) and
  *measuring harmful reuse*. This is provisional until the next reading pass.
- **Why:** ExpeL and ReasoningBank already store and reuse lessons from failures. Recent
  2026 work (2604.27003, 2610.27406) points to negative transfer and error reproduction
  as the open problem.
- **Alternatives considered:** Keep the original framing and win on engineering (rejected:
  that would be an engineering project, not research). Drop memory entirely (premature).
- **Revisit if:** A full read of 2610.27406 or a targeted search shows that applicability
  gating is already well studied.

### D-001 · 2026-10-28 · Project setup
- **Decision:** Repository `agent-experience-lab` in `~/Documents/Projects_Dev`.
  Research docs live in `docs/`. Original material is in `docs/references/`. No code
  and no tech stack yet.
- **Why:** The name is neutral, so it survives a change of topic ("failure-aware" may not
  be the final framing). The brief says architecture comes before code.
- **Revisit if:** The topic settles and a more specific name fits.
