# Commands log

## How to run (the only commands you need)

Run from the repo root. It runs in the background (survives closing the terminal or the
Claude app) and keeps the Mac awake; keep it plugged in. Running the same start command again
resumes where it stopped.

**Final experiment for the 0.6B player** (D-018; trains 2 players, then 120 games; also the restart command, finished parts are skipped,
an unfinished training starts again from zero; keep the charger in and the lid open):
```bash
( nohup caffeinate -ims src/final/run_final.sh >> runs/final/final.log 2>&1 < /dev/null & )
```
Progress:
```bash
grep "^==" runs/final/final.log | tail -2; tail -n 2 runs/players/p1ctrl-s0.train.log runs/players/p1fb-s1.train.log
```
Results table (works on partial results; the main tests appear once all unseen games are finished):
```bash
python3 src/final/final_report.py
```
It reads the saved games in `runs/` and rewrites `runs/final/report.json`. `runs/` is not in git, so this works only on the computer that
holds the runs, not in a fresh clone or a cloud session.

**Train + score all critics** (detached, ~22 h; rerun the same command after a stop: finished parts are skipped):
```bash
( nohup caffeinate -ims scripts/train_critics.sh >> runs/critics/train.log 2>&1 < /dev/null & )
```
Training progress:
```bash
grep "^==" runs/critics/train.log | tail -2; tail -c 300 runs/critics/train.log | tr '\r' '\n' | tail -2
```
Results so far (best checkpoint per critic):
```bash
grep -h -A3 _best runs/critics/*/scores/valid-seen-60.summary.json
```

**B0 + live test progress** (queued; they start by themselves after training):
```bash
grep "^\[" runs/valid-unseen-60.log | tail -1; tail -1 runs/valid-unseen-60.log
```
```bash
grep "^==\|^\[" runs/live.log | tail -2; tail -1 runs/live.log
```
Restart after a stop (B0 first, then the live chain; finished games are skipped):
```bash
( nohup caffeinate -ims .venv/bin/python -u src/agent/run_alfworld.py --split valid_unseen --n-tasks 60 --seed 0 --sample-seed 0 --out runs/valid-unseen-60 --resume >> runs/valid-unseen-60.log 2>&1 < /dev/null & )
```
```bash
( nohup caffeinate -ims scripts/live_chain.sh >> runs/live.log 2>&1 < /dev/null & )
```

**Rule critic B1 on valid_seen** (seconds, CPU):
```bash
.venv/bin/python src/critic/rule_critic.py
```

**Start / resume the valid_seen run (60 games, for picking the critic checkpoint):**
```bash
( nohup caffeinate -ims .venv/bin/python -u src/agent/run_alfworld.py --split valid_seen --n-tasks 60 --seed 0 --sample-seed 0 --out runs/valid-seen-60 --resume >> runs/valid-seen-60.log 2>&1 < /dev/null & )
```
Its current game and step:
```bash
grep "^\[" runs/valid-seen-60.log | tail -1; tail -1 runs/valid-seen-60.log
```
Label its games as they finish (stops by itself after game 60):
```bash
( nohup caffeinate -ims scripts/label_until.sh runs/valid-seen-60 060 >/dev/null 2>&1 < /dev/null & )
```

**Build the critic training pairs** (seconds; writes runs/pairs/<run>.jsonl + .stats.json):
```bash
.venv/bin/python src/critic/build_pairs.py runs/train-300
```

**Start / resume the train run (Phase 2, 300 games; DONE 2026-11-23):**
```bash
( nohup caffeinate -ims .venv/bin/python -u src/agent/run_alfworld.py --split train --n-tasks 300 --out runs/train-300 --resume >> runs/train-300.log 2>&1 < /dev/null & )
```

**Is it running?** (prints a line if yes)
```bash
pgrep -fl run_alfworld
```

**Current game and step:**
```bash
grep "^\[" runs/train-300.log | tail -1; tail -1 runs/train-300.log
```

**Pause / unpause in place** (freezes mid-step, loses nothing; does not survive a restart):
```bash
pkill -STOP -f run_alfworld
```
```bash
pkill -CONT -f run_alfworld
```

**Stop it:**
```bash
pkill -f run_alfworld
```

**Check progress** (current game, success count so far, last steps):
```bash
grep "^\[" runs/train-300.log | tail -1; grep "so far" runs/train-300.log | tail -1; tail -3 runs/train-300.log
```

**Label the finished games that have no labels yet** (background; CPU only, can run alongside the train run):
```bash
( nohup caffeinate -ims .venv/bin/python -u src/labelling/label_runs.py runs/train-300 --skip-existing --workers 4 >> runs/label.log 2>&1 < /dev/null & )
```

**Re-apply the fast rules (E6, E1) to existing labels** (seconds; used for the v0.4.1 E1 fix):
```bash
.venv/bin/python src/labelling/label_runs.py runs/train-300 --reclassify
```
Same for the 20 pilot games (done 2026-11-26): `.venv/bin/python src/labelling/label_runs.py runs/20tasks-50steps --reclassify`

**Oracle test** (stop the train run first: both need the GPU). Same command to restart after a stop or sleep: it resumes mid-game. ~35–40 h worst case:
```bash
( nohup caffeinate -ims .venv/bin/python -u src/labelling/oracle_critic.py >> runs/oracle.log 2>&1 < /dev/null & )
```
Oracle progress / results so far:
```bash
grep "^\[game" runs/oracle.log | tail -1; .venv/bin/python src/labelling/oracle_critic.py --summary
```

**Current game + step only** (step N of max 50):
```bash
grep "^\[" runs/train-300.log | tail -1; grep "step " runs/train-300.log | tail -1
```

---

_Older detailed log below (setup history)._


Every command run in this project, with what it does, so you can learn from and
reproduce them. Newest section last. Run them from the repo root unless stated.

---

## 2026-11-01 · Task 1 setup: model and ALFWorld

### Checking the machine (read-only)

```bash
sysctl -n machdep.cpu.brand_string hw.memsize
```
Prints the CPU name and the RAM in bytes. Here: Apple M3 Pro, 19327352832 bytes = 18 GB.
On Apple Silicon the GPU shares this memory, so it caps the model size.

```bash
which python3 uv conda ollama
python3 --version
```
`which` shows where a program is installed, or nothing if it isn't. This told us that
uv, conda and Ollama are already available, and that the system Python is 3.14.

```bash
ollama --version
ollama list
```
Shows the Ollama version (0.34.4) and the models downloaded locally (none, at first).

### Installing the PDF tools

```bash
brew install poppler
```
Homebrew is the macOS package manager. Poppler provides the `pdftotext`, `pdfinfo` and
`pdftoppm` command-line tools, which turn PDFs into text and images.

```bash
pdfinfo paper.pdf
pdftotext -layout paper.pdf out.txt
```
`pdfinfo` prints a PDF's metadata, such as its title and page count. `pdftotext`
extracts the text; `-layout` keeps columns and tables roughly in place.

### 1. Downloading the reasoning model

```bash
ollama pull qwen3:4b
```
Downloads Qwen3-4B (2.5 GB, 4-bit quantised) from the Ollama registry. Ollama runs a
local server on `http://localhost:11434` that other programs talk to over HTTP.
- `qwen3` is the model family; `4b` is the tag (size).
- If the server isn't running, start it with `ollama serve`. The desktop app also
  starts it.

### 2. Creating an isolated Python environment for ALFWorld

```bash
uv venv --python 3.11 .venv
```
Creates a virtual environment in `.venv/` with Python 3.11. uv downloads that Python
version if it isn't installed.
- Why not the system Python 3.14? ALFWorld and its dependencies are old and expect
  Python 3.9 or later; very new versions often break them. A virtual environment keeps
  this project's packages away from everything else on the machine.
- `.venv/` is in `.gitignore`, so it is never committed.

```bash
uv pip install --python .venv/bin/python alfworld
```
Installs ALFWorld and its dependencies (TextWorld 1.7.0, spaCy and others) into that
environment. `--python` says which environment to install into, so we don't need to
activate it first. This is the **text-only** install; `alfworld[full]` would add the
visual (THOR) simulator, which we don't need.

> Tip: to use the environment interactively, run `source .venv/bin/activate`. Your
> prompt then shows `(.venv)`, and `python` means `.venv/bin/python`. Run `deactivate`
> to leave it.

```bash
.venv/bin/python -c "import alfworld, textworld; print(textworld.__version__)"
```
`python -c` runs a one-line program. This is the quickest check that a package
installed correctly.

### 3. Downloading the ALFWorld game files

```bash
.venv/bin/alfworld-download --help
.venv/bin/alfworld-download
```
Downloads the task definitions (PDDL), game files and a pretrained MaskRCNN detector
into `~/.cache/alfworld/`, 2.2 GB in total. The detector is only for the visual version;
we don't use it.

```bash
du -sh ~/.cache/alfworld
find ~/.cache/alfworld/json_2.1.1/valid_unseen -name game.tw-pddl | wc -l
```
- `du -sh` gives a folder's total size in human-readable form.
- `find … -name` lists matching files; `| wc -l` counts the lines.

Result: **train 3553, valid_seen 140, valid_unseen 134** games. `valid_unseen` is the usual
evaluation split; its rooms were never seen in training.

### 4. Verifying the model's thinking output

```bash
curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b",
  "think": true,
  "stream": false,
  "messages": [{"role": "user", "content": "…task + admissible actions…"}]
}'
```
`curl` sends an HTTP request. Here it calls Ollama's chat API directly.
- `"think": true` makes Ollama return the model's reasoning in `message.thinking`,
  separate from the answer in `message.content`.
- `"stream": false` returns one complete JSON object instead of a token stream.

The response also reports `prompt_eval_count` (input tokens), `eval_count` (output
tokens) and durations in nanoseconds. Result: about 1,440 output tokens in 41 s, at about
38 tokens/s. Most of those tokens were thinking.

### 5. Verifying an ALFWorld game loads

```bash
.venv/bin/python <scratch>/load_one_game.py
```
A throwaway script that loads one `valid_unseen` game through TextWorld with ALFWorld's
own wrappers (`AlfredDemangler`, `AlfredInfos`). It resets the game, prints the first
observation and the admissible actions, and then tries one valid and one invalid action.
An invalid action returns `"Nothing happens."`.

---

## 2026-11-01 · Checking the run script (run by Claude, no model calls)

```bash
git check-ignore -v runs/20261101-000000/task_001.json .venv/bin/python
```
Asks git whether a path is ignored, and `-v` says which `.gitignore` rule ignores it.
Result: `runs/` is ignored by `.gitignore:18` and `.venv/` by `.gitignore:4`, so experiment
results and the environment never get committed. The file doesn't need to exist for this
check.

```bash
.venv/bin/python -m py_compile src/agent/run_alfworld.py
```
Compiles the file without running it. This is the fastest way to catch syntax errors.

```bash
.venv/bin/python src/agent/run_alfworld.py --list
```
Prints which games *would* run, then exits. Running it twice gave identical output, so
selection is deterministic (fixed `--seed`).

A stub test also ran the episode loop with a fake model in place of Ollama, to check the
logging of valid, invalid and empty answers. It's a throwaway script, not part of the repo.

---

## ▶ How to run the smoke test yourself (VS Code terminal)

Open a terminal in VS Code (**Terminal → New Terminal**, or Ctrl+\`). It opens in the repo
folder.

### Step 1: make sure Ollama is running
```bash
ollama list
```
If you see `qwen3:4b`, the server is running. If you get `could not connect`, start it in a
**separate** terminal tab and leave that tab open:
```bash
ollama serve
```

### Step 2: activate the project's Python environment
```bash
source .venv/bin/activate
```
Your prompt now starts with `(.venv)`, and `python` now means the project's Python 3.11.
Check it:
```bash
python --version
```
Expected: `Python 3.11.x`.

### Step 3: preview which 5 games will run (no model calls, instant)
```bash
python src/agent/run_alfworld.py --list
```
Expected: 5 games from `valid_unseen`, one per task type.

### Step 4: run the smoke test
```bash
python src/agent/run_alfworld.py --n-tasks 5
```
- It prints one line per step: step number, seconds, whether the action was valid, and
  the action.
- **Expect about 40 s per step**, so the whole run takes roughly 1–2 hours. Leave the terminal
  open; your Mac must stay awake.
- Each task's file is saved after every step, so you can open it while the run continues.
- To stop early, press **Ctrl+C**. Finished steps are already saved.

### Step 5: look at the results
```bash
ls runs/
```
Shows one folder per run, named by start time. Inside each:
- `run_config.json`: exactly what was run (model, prompt, settings, versions)
- `task_001.json` … `task_005.json`: full trajectories with thinking traces
- `summary.json`: success or failure per task (written at the very end)

Quick look at one trajectory's actions:
```bash
python -c "import json,sys; d=json.load(open(sys.argv[1])); print(d['task_description'], '->', d['final_status']); [print(s['step'], s['action_valid'], s['action']) for s in d['steps']]" runs/<folder>/task_001.json
```
Replace `<folder>` with the name from `ls runs/`.

### Useful options (for later)
| Option | Meaning | Default |
|---|---|---|
| `--n-tasks N` | how many games | 20 (was 5 until D-006) |
| `--max-steps N` | step limit per game | 50 |
| `--model NAME` | Ollama model, e.g. `qwen3:8b` | `qwen3:4b` |
| `--history-window N` | past steps shown to the model (0 = all) | 0 |
| `--seed N` | changes both which games are picked and the model's sampling | 0 |
| `--split NAME` | `valid_unseen`, `valid_seen` or `train` | `valid_unseen` |

When you're done: `deactivate` leaves the environment.

---

## 2026-11-01 · How many steps does an ALFWorld task need? (run by Claude)

```bash
cd ~/.cache/alfworld/json_2.1.1/valid_unseen && python3 -c "...count len(plan['high_pddl'])-1 per traj_data.json, grouped by task_type..."
```
Each game folder has a `traj_data.json` with the **expert's plan**. The expert knows where
every object is. We counted its high-level steps; the last entry is a `NoOp`, so it is
subtracted.
- Result: median **6** steps and maximum **14** (pick_two_obj); simple tasks take 4.
- Our agent has to *search* (open drawers, visit places) and the expert doesn't, so the agent
  needs more steps than this.

To view one step's reasoning trace after a run:
```bash
python -c "import json,sys; d=json.load(open(sys.argv[1])); s=d['steps'][0]; print('THINKING:\n', s['raw']['thinking']); print('ACTION:', s['action'])" runs/<folder>/task_001.json
```

---

## 2026-11-01 · Inspecting the first smoke test (run by Claude, read-only)

The user ran `python src/agent/run_alfworld.py --n-tasks 5 --max-steps 30`. Output went to
`runs/20261101-150036/`.

```bash
ls -la runs/ runs/*/
cat runs/*/summary.json
```
`ls -la` lists files with their sizes and times. The task files are 20 KB to 460 KB,
because every step stores the full thinking trace. `summary.json` gives the outcome of
each task.

```bash
python3 - <<'PY'
import json, glob
for f in sorted(glob.glob('runs/20261101-150036/task_*.json')):
    d = json.load(open(f))
    for s in d['steps']:
        print(s['step'], s['tokens']['output'], s['action'], (s['environment_response'] or '')[:70])
PY
```
`python3 - <<'PY' … PY` is a **heredoc**: the shell passes the lines between the two
`PY` markers to Python as a script, so you don't need a separate file. This prints one
line per step with its output tokens, action and environment response, which is the
quickest way to spot loops.

To read a trace, print `s['raw']['thinking']`. Traces are long (up to about 14,000
characters), so slice the end with `[-900:]` to see the conclusion the model reached.

To see where the expert found the object, read the `traj_data.json` file in the game's
folder:
```python
tj = json.load(open(os.path.join(os.path.dirname(d['game_file']), 'traj_data.json')))
[h['discrete_action'] for h in tj['plan']['high_pddl']]
```
This is used **only for analysis**; the agent never sees it.

---

## 2026-11-01 · Second run: 20 tasks, 50 steps (D-006)

Changed by Claude: the default `--n-tasks` is now 20 (one line in `src/agent/run_alfworld.py`),
checked with `py_compile` and `--list`.

```bash
sed -i '' 's/default=5)/default=20)/' src/agent/run_alfworld.py
```
`sed` (stream editor) edits text in place; `s/old/new/` replaces the first match on each
line. On macOS, `-i ''` means "edit the file in place without making a backup copy". On
Linux it's just `-i`.

### ▶ How to run it yourself
Plug in the charger and keep the lid open. The run takes about **12–15 hours**, so start
it in the evening.

```bash
source .venv/bin/activate
python src/agent/run_alfworld.py --list
caffeinate -i python -u src/agent/run_alfworld.py --out runs/20tasks-50steps 2>&1 | tee runs/20tasks-50steps/console.log
```
- `caffeinate -i` is a macOS tool that stops the Mac going to sleep while the command
  after it is running. It ends by itself when the run finishes.
- `2>&1` sends error messages (stream 2) to the same place as normal output (stream 1),
  so errors are captured too.
- `| tee file` shows the output on screen **and** saves a copy to a file, so if something
  crashes overnight you can read what happened. The file is in `runs/`, so git ignores it.

Check progress from a second terminal tab while it runs:
```bash
ls runs/
tail -n 5 runs/console-20tasks.log
```
`tail -n 5` shows the last 5 lines of a file. Add `-f` (`tail -f`) to keep following new
lines live; press Ctrl+C to stop following, which **doesn't** stop the run.

**Lesson learned (2026-11-01):** with `| tee`, the terminal stayed blank and `console.log`
stayed at 0 bytes, even though the run was working. Python **buffers** its output when it
goes into a pipe instead of a terminal: it saves up about 8 KB before writing anything.
`python -u` (*unbuffered*) prints each line immediately. To check progress without the
console, read the task files:
```bash
python -c "import json,glob; [print(f[-13:], (d:=json.load(open(f)))['task_type'], d['final_status'], d['total_steps']) for f in sorted(glob.glob('runs/20tasks-50steps/task_*.json'))]"
```

---

## 2026-11-02 · Checking the run after the lid was closed (run by Claude, read-only)

```bash
ps aux | grep -E "run_alfworld|caffeinate" | grep -v grep
```
`ps aux` lists every running process. `grep` keeps only the lines we care about, and
`grep -v grep` removes the grep command's own line. If the Python process is listed, the
run is still alive.

```bash
pmset -g log | grep -E " Sleep | Wake " | tail -6
```
`pmset` is macOS's power-management tool, and `-g log` prints its history. Result: the
lid close caused a **Clamshell Sleep at 02:09:01, and the Mac woke at 02:11:13**. The run
simply **paused for about 2 minutes and carried on**. Sleep freezes processes; it doesn't
kill them. The Ollama call that was in progress survived because our timeout is 900 s.

```bash
pmset -g assertions
```
Shows which programs are currently preventing sleep, for example `caffeinate`.

Effect on the data: task 15, step 20 has `duration_s` 249 s but `model_duration_s` 119 s.
The roughly 130 s gap is the sleep. **For speed analysis, use `model_duration_s`, not
wall time.**

---

## 2026-11-02 · Analysing run 2 (run by Claude, read-only)

Three throwaway `python3 - <<'EOF' … EOF` heredoc scripts read the JSON logs:
1. **Summary:** success per task type (`collections.defaultdict`), invalid-action and
   missing-thinking counts, `done_reason` counts, and mean `model_duration_s`.
2. **Failures:** for each failed task, the target object and receptacle from the game's
   `traj_data.json` (`pddl_params['object_target']`). It also reports the first step where
   the target appears in an observation (a regex like `soapbar \d`), whether it was ever
   taken, places visited vs places listed in the first observation, and distinct actions
   in the last 20 steps (a simple loop measure).
3. **Determinism:** compares run 2's first 5 tasks with the smoke test, action by action
   and thinking by thinking (`zip` over the two step lists).

The write-up is in `docs/results/run2-20tasks-50steps.md`. `traj_data.json` is read **only
for analysis**; the agent never sees it.
