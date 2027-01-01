"""Serve Qwen3-0.6B (plain or LoRA-tuned) as a PLAYER, answering like Ollama's /api/chat (D-015).

run_alfworld.py and run_live.py then work unchanged: point them here with the ALFWORLD_MODEL_URL variable.
Sampling is the same as the 4B agent's Ollama defaults (temperature 0.6, top_p 0.95, top_k 20) and is
reseeded with the request's seed on every call. Raw text is returned as generated; nothing is corrected.

Usage (in .venv-train):
  python src/agent/player_server.py --adapters runs/players/p1-s0 --no-think     # P1
  python src/agent/player_server.py --no-think                                  # untrained, action only
  python src/agent/player_server.py                                             # untrained, with its own thinking
"""

import argparse
import json
import os
import shutil
import tempfile
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import mlx.core as mx
from mlx_lm import load, stream_generate
from mlx_lm.sample_utils import make_sampler

BASE = "Qwen/Qwen3-0.6B"


def best_checkpoint(folder):
    """The one chosen by lowest validation loss (written by pick_checkpoint.py), else the last."""
    f = os.path.join(folder, "best.json")
    return json.load(open(f))["file"] if os.path.exists(f) else "adapters.safetensors"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--adapters", default=None)
    p.add_argument("--no-think", action="store_true")
    p.add_argument("--max-tokens", type=int, default=4096, help="per reply; hitting it gives done_reason=length")
    p.add_argument("--port", type=int, default=8766)
    args = p.parse_args()

    ckpt = None
    if args.adapters:
        ckpt = best_checkpoint(args.adapters)
        tmp = tempfile.mkdtemp()                       # mlx-lm loads a folder with one adapters.safetensors
        shutil.copy(os.path.join(args.adapters, "adapter_config.json"), tmp)
        shutil.copy(os.path.join(args.adapters, ckpt), os.path.join(tmp, "adapters.safetensors"))
        model, tok = load(BASE, adapter_path=tmp)
        shutil.rmtree(tmp)
    else:
        model, tok = load(BASE)
    sampler = make_sampler(temp=0.6, top_p=0.95, top_k=20)
    about = {"base": BASE, "adapters": args.adapters, "checkpoint": ckpt, "thinking": not args.no_think,
             "temperature": 0.6, "top_p": 0.95, "top_k": 20, "max_tokens": args.max_tokens}
    print("serving", about, flush=True)

    def chat(req):
        t0 = time.time()
        mx.random.seed(int((req.get("options") or {}).get("seed") or 0))
        ids = tok.apply_chat_template(req["messages"], add_generation_prompt=True,
                                      enable_thinking=not args.no_think, tokenize=True, return_dict=False)
        text, last = "", None
        for last in stream_generate(model, tok, prompt=ids, max_tokens=args.max_tokens, sampler=sampler):
            text += last.text
        if args.no_think:
            thinking, content = "", text
        elif "</think>" in text:
            thinking, content = text.split("</think>", 1)
        else:
            thinking, content = text, ""               # never finished thinking: no action
        return {"message": {"role": "assistant", "thinking": thinking.replace("<think>", "", 1).strip(),
                            "content": content.strip()},
                "done_reason": last.finish_reason, "prompt_eval_count": len(ids),
                "eval_count": last.generation_tokens, "total_duration": int((time.time() - t0) * 1e9)}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            out = chat(req) if self.path == "/api/chat" else {"details": about, "parameters": json.dumps(about)}
            body = json.dumps(out).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(about).encode())

        def log_message(self, *a):
            pass

    HTTPServer(("127.0.0.1", args.port), H).serve_forever()


if __name__ == "__main__":
    main()
