"""Score a critic on a pairs file, and the metrics used to pick checkpoints (EXPERIMENT_PLAN §4).

No text generation: one forward pass per example reads
  p_err  = P("error") / (P("error") + P("ok"))      at the status token        (c1, c2, b2)
  p_type = softmax over the digits 1-6 after "E"   (given status = error)
  p_err  = P("failure") / (P("failure") + P("success")) at the outcome token  (b4)
The sequence is built exactly as in training (mlx-lm applies the chat template to user + assistant).

Per-example scores go to a .jsonl next to the metrics, so metrics (and bootstrap CIs) can be recomputed.

Usage:
  .venv-train/bin/python src/critic/score_critic.py c1 --adapters runs/critics/c1-s0     # every checkpoint there
  .venv-train/bin/python src/critic/score_critic.py b2                                   # base model, no adapter
"""

import argparse
import glob
import json
import os
import shutil
import sys
import tempfile
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/
from critic.make_sft_data import prompt  # noqa: E402

TYPES = ["E1", "E2", "E3", "E4", "E5", "E6"]
MAX_ALARM_OK = 0.05


# ---------- metrics (shared with the rule critic) ----------

def auroc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y]
    neg = [s for s, y in zip(scores, labels) if not y]
    if not pos or not neg:
        return None
    order = sorted([(s, 1) for s in pos] + [(s, 0) for s in neg])
    ranks, i = {}, 0                      # average ranks for ties (Mann-Whitney U)
    rank_sum = 0.0
    while i < len(order):
        j = i
        while j < len(order) and order[j][0] == order[i][0]:
            j += 1
        r = (i + j + 1) / 2
        rank_sum += r * sum(y for _, y in order[i:j])
        i = j
    return (rank_sum - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def pick_tau(rows, max_alarm=MAX_ALARM_OK):
    """Lowest threshold whose alarm rate on OK steps is <= max_alarm (alarm = p_err > tau)."""
    ok = sorted((r["p_err"] for r in rows if r["label"] == "OK"), reverse=True)
    k = int(max_alarm * len(ok))          # at most k OK steps may score above tau
    return ok[k] if k < len(ok) else 0.0


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def metrics(rows, tau=None, typed=True):
    """rows: dicts with label, p_err, (pred_type), game, step, first_error, outcome."""
    if tau is None:
        tau = pick_tau(rows)
    out = {"n": len(rows), "tau": tau}
    is_err = [r["label"] != "OK" for r in rows]
    alarm = [r["p_err"] > tau for r in rows]
    out["auroc_error"] = auroc([r["p_err"] for r in rows], is_err)
    out["auroc_fail"] = auroc([r["p_err"] for r in rows], [r["outcome"] == "failure" for r in rows])
    tp = sum(a and e for a, e in zip(alarm, is_err))
    fp = sum(a and not e for a, e in zip(alarm, is_err))
    fn = sum(e and not a for a, e in zip(alarm, is_err))
    out["err_precision"], out["err_recall"], out["err_f1"] = prf(tp, fp, fn)
    out["alarm_rate_ok"] = fp / max(1, sum(not e for e in is_err))
    ok_in_success = [a for a, r in zip(alarm, rows) if r["label"] == "OK" and r["outcome"] == "success"]
    out["false_alarm_success_games"] = sum(ok_in_success) / max(1, len(ok_in_success))
    if typed:
        pred = [r["pred_type"] if a else "OK" for a, r in zip(alarm, rows)]
        per = {}
        for c in ["OK"] + TYPES:
            tp = sum(p == c and r["label"] == c for p, r in zip(pred, rows))
            fp = sum(p == c and r["label"] != c for p, r in zip(pred, rows))
            fn = sum(p != c and r["label"] == c for p, r in zip(pred, rows))
            per[c] = dict(zip(("precision", "recall", "f1"), prf(tp, fp, fn)), support=tp + fn)
        out["per_type"] = per
        out["macro_f1"] = sum(v["f1"] for v in per.values()) / len(per)
    # first error: is the critic's first alarm in a game at the labelled first error?
    games = defaultdict(list)
    for a, r in zip(alarm, rows):
        games[r["game"]].append((r["step"], a, r["first_error"]))
    exact = within2 = n = 0
    for steps in games.values():
        fe = [s for s, _, f in steps if f]
        if not fe:
            continue
        n += 1
        first_alarm = min((s for s, a, _ in steps if a), default=None)
        exact += first_alarm == fe[0]
        within2 += first_alarm is not None and abs(first_alarm - fe[0]) <= 2
    out["first_error_games"] = n
    out["first_error_exact"] = exact / max(1, n)
    out["first_error_within2"] = within2 / max(1, n)
    return out


# ---------- model scoring ----------

def load_model(adapter_dir=None, checkpoint=None):
    from mlx_lm import load
    if adapter_dir is None:
        return load("Qwen/Qwen3-0.6B")
    tmp = tempfile.mkdtemp()               # mlx-lm loads adapters.safetensors from a folder
    shutil.copy(os.path.join(adapter_dir, "adapter_config.json"), tmp)
    shutil.copy(checkpoint, os.path.join(tmp, "adapters.safetensors"))
    return load("Qwen/Qwen3-0.6B", adapter_path=tmp)


def seq(tok, user, assistant):
    return tok.apply_chat_template([{"role": "user", "content": user},
                                    {"role": "assistant", "content": assistant}], return_dict=False)


def first_diff(a, b):
    return next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)


def score(model, tok, critic, x):
    import mlx.core as mx
    user = prompt("c1" if critic == "b2" else critic, x)
    if critic == "b4":
        a = seq(tok, user, json.dumps({"outcome": "failure"}))
        b = seq(tok, user, json.dumps({"outcome": "success"}))
        i = first_diff(a, b)
        logits = model(mx.array(a[:i])[None])[0, i - 1].astype(mx.float32)
        lp = logits - mx.logsumexp(logits)
        e, o = lp[a[i]].item(), lp[b[i]].item()
        mx.clear_cache()
        return {"p_err": 1 / (1 + pow(2.718281828, o - e))}
    versions = [seq(tok, user, f'{{"status": "error", "error_type": "{t}"') for t in TYPES]
    ok = seq(tok, user, '{"status": "ok", "error_type": null')
    i = first_diff(versions[0], ok)
    j = first_diff(versions[0], versions[1])
    a = versions[0]
    logits = model(mx.array(a[:j])[None])[0, mx.array([i - 1, j - 1])].astype(mx.float32)  # only 2 rows
    lp = logits - mx.logsumexp(logits, axis=-1, keepdims=True)
    mx.eval(lp)
    e, o = lp[0, a[i]].item(), lp[0, ok[i]].item()
    digits = [lp[1, v[j]].item() for v in versions]
    mx.clear_cache()                       # memory otherwise grows with every new sequence length
    return {"p_err": 1 / (1 + pow(2.718281828, o - e)), "pred_type": TYPES[digits.index(max(digits))],
            "type_logp": [round(d, 3) for d in digits]}


def run(critic, pairs, model, tok, out_path):
    rows = []
    with open(out_path, "w") as fh:
        for x in pairs:
            r = {k: x[k] for k in ("id", "game", "step", "label", "outcome", "first_error", "task_type")}
            r.update(score(model, tok, critic, x))
            rows.append(r)
            fh.write(json.dumps(r) + "\n")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("critic", choices=["c1", "c2", "b4", "b2"])
    p.add_argument("--adapters", help="training folder with *_adapters.safetensors (not for b2)")
    p.add_argument("--pairs", default="runs/pairs/valid-seen-60.jsonl")
    p.add_argument("--limit", type=int, default=None, help="score only the first N examples (testing)")
    args = p.parse_args()

    pairs = [json.loads(l) for l in open(args.pairs)][: args.limit]
    split = os.path.basename(args.pairs).replace(".jsonl", "")
    if args.critic == "b2":
        jobs = [("base", None)]
        out_dir = os.path.join("runs", "critics", "b2", "scores")
    else:
        cks = sorted(glob.glob(os.path.join(args.adapters, "0*_adapters.safetensors")))
        jobs = [(os.path.basename(c).split("_")[0], c) for c in cks]
        out_dir = os.path.join(args.adapters, "scores")
    os.makedirs(out_dir, exist_ok=True)
    summary_path = os.path.join(out_dir, f"{split}.summary.json")
    summary = json.load(open(summary_path)) if os.path.exists(summary_path) else {}
    for name, ck in jobs:
        if name in summary and args.limit is None:
            continue
        model, tok = load_model(args.adapters, ck) if ck else load_model()
        rows = run(args.critic, pairs, model, tok, os.path.join(out_dir, f"{split}.{name}.jsonl"))
        m = metrics(rows, typed=args.critic != "b4")
        summary[name] = m
        json.dump(summary, open(summary_path, "w"), indent=2)
        keys = ("auroc_fail",) if args.critic == "b4" else ("macro_f1", "err_f1", "auroc_error")
        print(name, {k: round(m[k], 3) for k in keys if m[k] is not None}, flush=True)
    key = "auroc_fail" if args.critic == "b4" else "macro_f1"
    best = max((k for k in summary if not k.startswith("_")), key=lambda k: summary[k][key] or 0)
    summary["_best"] = {"checkpoint": best, "by": key, "tau": summary[best]["tau"]}
    json.dump(summary, open(summary_path, "w"), indent=2)
    print("best:", summary["_best"])


if __name__ == "__main__":
    main()
