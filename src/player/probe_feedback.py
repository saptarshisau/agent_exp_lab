"""Does the player find the right action from feedback, in training words and in new words? (D-017)

One-step test, no game is played. Situations: valid_seen games 21-60 (the player's 20 test games are left out)
where the B1 rules flag a wrong action and one correct action is known (built like the training corrections,
without the arbitrary "explore" targets). Each is asked four ways: no note, and a note in each wording.
The player server must be running at ALFWORLD_MODEL_URL.

Usage:  .venv-train/bin/python src/player/probe_feedback.py p1fb-s0      # -> runs/players/probe-p1fb-s0.jsonl
"""

import json
import os
import random
import sys
import urllib.request
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/
from critic import reworded
from player.make_agent_sft import SYSTEM_PROMPT
from player.make_correction_sft import candidates, note
from critic.rule_critic import check

URL, name = os.environ["ALFWORLD_MODEL_URL"], sys.argv[1]


def ask(prompt):
    body = {"messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
            "options": {"seed": 0}}
    req = urllib.request.Request(URL + "/api/chat", data=json.dumps(body).encode())
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())["message"]["content"].strip()


rng = random.Random(0)
pool = [x for x in candidates("valid-seen-60", rng) if int(x["game"]) > 20 and x["how"] not in ("unusable", "explore")]
rng.shuffle(pool)
per, rows = Counter(), []
for x in pool:
    if per[x["type"]] == 25:
        continue
    per[x["type"]] += 1
    lab = json.load(open(f"runs/labels/valid-seen-60/task_{x['game']}.json"))
    rec = json.load(open(f"runs/valid-seen-60/task_{x['game']}.json"))
    i = next(n for n, s in enumerate(rec["steps"]) if s["step"] == x["step"])
    hist = [(s.get("action") or "", s.get("environment_response") or "") for s in rec["steps"][:i]]
    e, hint = check(lab["task_type"], lab["targets"], hist, rec["steps"][i]["admissible_actions"], x["wrong"])
    assert e == x["type"]
    new = reworded.message(e, lab["targets"], lab["task_type"], hint)
    prompts = {"no note": x["prompt"], "original": note(x["prompt"], x["wrong"], x["fb"], x["sug"]),
               "messages": note(x["prompt"], x["wrong"], new, x["sug"]),
               "all": reworded.wrap(x["prompt"], x["wrong"], new, x["sug"])}
    rows.append({k: x[k] for k in ("game", "step", "type", "source", "wrong", "good", "sug")}
                | {"answers": {k: ask(p) for k, p in prompts.items()}})
with open(f"runs/players/probe-{name}.jsonl", "w") as fh:
    fh.writelines(json.dumps(r) + "\n" for r in rows)
out = defaultdict(Counter)
for r in rows:
    for k, a in r["answers"].items():
        for t in (r["type"], "total", "no suggestion" if not r["sug"] else "with suggestion"):
            out[t][k + " right"] += a == r["good"]
            out[t][k + " repeats wrong"] += a == r["wrong"]
            out[t]["n"] += k == "original"
for t in sorted(out):
    print(t, dict(out[t]))
