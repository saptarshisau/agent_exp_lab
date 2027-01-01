# Architecture

_Last updated: 2026-11-02 · Covers **Phase 1 only** (main reasoning agent). The critic is
designed later, after we've looked at Phase 1 results._

## Phase 1: reasoning SLM on ALFWorld

**Goal:** run a pretrained reasoning SLM zero-shot on ALFWorld and record everything it
does (its thinking, its actions and what the environment says back), so that we can
study its failures later.

```
             ┌──────────────────────── one episode (= one game = one trajectory) ───────────────────────┐
             │                                                                                           │
 game file ─►│  ALFWorld (TextWorld)  ──obs, admissible actions, won──►  prompt builder                  │
             │        ▲                                                       │ task + initial obs +      │
             │        │ action (sent as-is)                                   │ history + current obs +   │
             │        │                                                       ▼ admissible list           │
             │  action parser  ◄──content──  Ollama: qwen3:4b, think=true  ──thinking──┐                  │
             │        │                                                               │                  │
             │        └──────────────► step record (raw kept separate from parsed) ◄──┘                  │
             │                         saved to runs/<time>/task_NNN.json after every step                │
             └───────────────────────────────────────────────────────────────────────────────────────────┘
               repeat until won, or the step limit (50) is reached
```

### Components

| Component | Input → output | Decisions it makes | What could go wrong |
|---|---|---|---|
| **Task selector** (`select_games`) | split, n, seed → list of game files | Cycles through the 6 task types so a small run sees a range; deterministic per seed | A small n under-represents types; with n=5, `pick_two_obj` is skipped |
| **Environment** (`make_env`) | game file → observations, `admissible_commands`, `won` | None. ALFWorld's own wrappers (`AlfredDemangler`, `AlfredInfos`), text-only | Invalid actions return "Nothing happens." with no further detail |
| **Prompt builder** | task, initial observation, history, current observation, admissible actions → user message | Shows **all** past steps by default (`--history-window 0`). Past *thinking* is **not** fed back, only actions and observations | Long histories in failed 50-step episodes grow the prompt |
| **Model call** (Ollama `/api/chat`) | system + user message → `thinking`, `content`, token counts | `think: true`; default sampling from the model's Ollama config; fixed `seed`; `num_ctx` 16384 | Slow (65 s per step on average in run 2); thinking could hit the context limit (`done_reason` is logged) |
| **Action parser** | `content` → action string | First non-empty line, minus quotes/backticks/full stop. **No fuzzy matching** to admissible actions | A model that wraps its answer in prose will look "invalid". That's intended; we study it |
| **Recorder** | everything above → JSON per task | Saves after each step, so a crash loses nothing | Files can be large: thinking traces are thousands of characters per step |

### Why it's built this way (and the alternatives)
- **Simple prompt, no CoT/ReAct template.** The supervisor said elaborate prompts can hurt
  SLMs, and that the reasoning we want is the model's own thinking. AgentDebug's ALFWorld
  prompt instead asks for `<memory>/<reflection>/<plan>/<action>` sections (paper Fig. 17).
  That would make the "reasoning" something we prompted for, not the model's own.
- **Admissible actions listed.** This is common practice in LLM ALFWorld setups (AgentDebug
  does it too) and it keeps invalid actions from swamping everything else. The
  alternative, no list, is harder for the model and closer to the original text game.
- **Full history, no past thinking.** The model can see everything it did. Not re-feeding
  thinking keeps prompts short. *Assumption:* Qwen guidance says earlier thinking
  shouldn't be put back into multi-turn history *(recalled, unverified)*.
- **Raw kept apart from parsed.** This was required by the task prompt, so that extraction
  errors can be told apart from model errors.
- **Ollama, not transformers/MLX.** It was already installed, it returns thinking in its
  own field, and it needs no extra Python packages (the script uses only the standard
  library plus ALFWorld).

### Trajectory file format (`runs/<time>/task_NNN.json`)
```
task_id, game_file, task_type, task_description, initial_observation,
final_status (success | failure | error), total_steps, n_invalid_actions,
n_missing_thinking, total_output_tokens, wall_time_s,
steps: [ { step, observation, admissible_actions, prompt,
           raw: { thinking, content, done_reason },      # exactly as Ollama returned
           action, action_valid,                          # parsed
           environment_response, won, done,
           tokens: { prompt, output }, model_duration_s, duration_s,
           error?, note? } ]
```
Also written: `run_config.json` (arguments, system prompt, model details and
parameters, game list, versions) and `summary.json` (per-task outcomes, success rate).

`runs/` is git-ignored (`.gitignore` line 18), so results stay local and never reach
GitHub.

### Tested so far
- Task selection is deterministic: two `--list` runs gave identical output.
- The episode loop works with a **stubbed model**: valid, invalid and empty answers are
  recorded correctly, and invalid actions get "Nothing happens.". This test caught a bug
  where the room layout dropped out of the prompt after step 1; it's fixed.
- **Real runs:** a smoke test (5 tasks) and run 2 (20 tasks, 526 steps). Successes (`won = True`),
  failures, invalid actions and the step limit all logged correctly. Thinking traces were
  present at every step. A 2-minute sleep (lid closed) only inflated `duration_s`; use
  `model_duration_s` for timing.
