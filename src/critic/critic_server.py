"""Serve one trained critic (C1, C2 or B4) over HTTP for the live runner (runs in .venv-train, mlx).

POST /check  {"input_c1": ..., "input_c2": ...}   (built by build_pairs.render_input)
  -> {"p_err", "alarm", "error_type", "feedback", "suggested_action", "raw"}
The checkpoint and τ are the ones chosen on valid_seen (scores/valid-seen-60.summary.json, "_best").
p_err is computed exactly as in score_critic.py. Only on an alarm, a typed critic also writes its
feedback: greedy decoding after the forced prefix '{"status": "error", "error_type": "E<k>", "feedback": "'.
B4 gives a fixed generic warning (Intervention Paradox style; its exact wording there is unverified).

Usage:  .venv-train/bin/python src/critic/critic_server.py c1 --adapters runs/critics/c1-s0 [--port 8765]
"""

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/
from critic.make_sft_data import prompt  # noqa: E402
from critic.score_critic import load_model, score  # noqa: E402

GENERIC = ("Warning: a checker predicts that this action may lead to failing the task. "
           "Reconsider before acting.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("critic", choices=["c1", "c2", "b4"])
    p.add_argument("--adapters", required=True)
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()

    summary = json.load(open(os.path.join(args.adapters, "scores", "valid-seen-60.summary.json")))
    best = summary["_best"]
    ck = os.path.join(args.adapters, f"{best['checkpoint']}_adapters.safetensors")
    tau = best["tau"]
    model, tok = load_model(args.adapters, ck)
    print(f"{args.critic}: checkpoint {best['checkpoint']}, tau {tau:.4f}", flush=True)

    from mlx_lm import generate

    def check(x):
        s = score(model, tok, args.critic, x)
        out = {"p_err": s["p_err"], "alarm": s["p_err"] > tau, "error_type": None,
               "feedback": None, "suggested_action": None, "raw": None}
        if not out["alarm"]:
            return out
        if args.critic == "b4":
            out["feedback"] = GENERIC
            return out
        t = s["pred_type"]
        head = tok.apply_chat_template([{"role": "user", "content": prompt(args.critic, x)}],
                                       add_generation_prompt=True, enable_thinking=False, tokenize=False)
        prefix = f'{{"status": "error", "error_type": "{t}", "feedback": "'
        text = generate(model, tok, prompt=head + prefix, max_tokens=120, verbose=False)
        out.update(error_type=t, raw=prefix + text)
        try:
            j = json.loads((prefix + text).split("<|im_end|>")[0])
            out.update(feedback=j.get("feedback"), suggested_action=j.get("suggested_action"))
        except json.JSONDecodeError:            # keep the raw text; use what we can
            out["feedback"] = text.split('"')[0] or None
        return out

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            x = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            body = json.dumps(check(x)).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    HTTPServer(("127.0.0.1", args.port), H).serve_forever()


if __name__ == "__main__":
    main()
