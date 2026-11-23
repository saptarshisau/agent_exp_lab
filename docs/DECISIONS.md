# Decisions

Newest first. Never delete an entry. To change a decision, add a new entry that
supersedes the old one and explains why.

---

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
  following the supervisor's plan (see [`MEETINGS.md`](MEETINGS.md)). Phase 1 runs a
  pretrained reasoning SLM zero-shot on ALFWorld and collects reasoning traces and
  trajectories. A separate critic SLM is fine-tuned on failures later. AgentDebug
  (arXiv:2509.25370) is the anchor paper. The experience-replay and memory-gating
  questions (D-002, old RQ-1 to RQ-3) are **set aside**, not refuted. The memory
  literature stays in `LITERATURE.md` as background.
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
