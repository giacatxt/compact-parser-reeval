"""Single-call full-page parser runner against a local vLLM OpenAI server.

Sends every OmniDocBench page image with the model's official prompt and sampling settings,
writes <stem>.md per page, and records per-page latency and token usage plus run-level throughput.

Example:
  python run_chat.py --name lightonocr2 --port 18001 --out preds/lightonocr2 --max-side 1540 \
      --temperature 0.2 --top-p 0.9 --max-tokens 4096
"""
import argparse
import base64
import importlib
import io
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from openai import OpenAI
from PIL import Image

ROOT = os.path.expanduser("~/work/parsers")


def encode(path, max_side=None, min_pixels=None, max_pixels=None):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    s = 1.0
    if max_side and max(w, h) != max_side:
        s = max_side / max(w, h)
    if max_pixels and w * h * s * s > max_pixels:
        s = (max_pixels / (w * h)) ** 0.5
    if min_pixels and w * h * s * s < min_pixels:
        s = (min_pixels / (w * h)) ** 0.5
    if s != 1.0:
        img = img.resize((max(1, round(w * s)), max(1, round(h * s))), Image.BICUBIC)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="served model name")
    ap.add_argument("--port", type=int, default=18001)
    ap.add_argument("--images", default=f"{ROOT}/data/images")
    ap.add_argument("--out", required=True)
    ap.add_argument("--prompt", default=None, help="text prompt placed after the image; omit for image-only")
    ap.add_argument("--prompt-file", default=None)
    ap.add_argument("--prompt-first", action="store_true", help="put the text before the image")
    ap.add_argument("--system", default=None)
    ap.add_argument("--max-side", type=int, default=None)
    ap.add_argument("--min-pixels", type=int, default=None)
    ap.add_argument("--max-pixels", type=int, default=None)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top-p", type=float, default=1.0)
    ap.add_argument("--top-k", type=int, default=None)
    ap.add_argument("--repetition-penalty", type=float, default=None)
    ap.add_argument("--presence-penalty", type=float, default=None)
    ap.add_argument("--extra-body", default=None, help="JSON merged into extra_body")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--postprocess", default=None, help="module:function applied to raw text")
    ap.add_argument("--concurrency", type=int, default=64)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    prompt = open(args.prompt_file, encoding="utf-8").read() if args.prompt_file else args.prompt
    post = None
    if args.postprocess:
        mod, fn = args.postprocess.split(":")
        post = getattr(importlib.import_module(mod), fn)
    os.makedirs(args.out, exist_ok=True)
    raw_dir = os.path.join(args.out, "_raw")
    os.makedirs(raw_dir, exist_ok=True)
    images = sorted(f for f in os.listdir(args.images) if f.lower().endswith((".jpg", ".jpeg", ".png")))
    if args.limit:
        images = images[: args.limit]
    client = OpenAI(api_key="EMPTY", base_url=f"http://127.0.0.1:{args.port}/v1", timeout=3600, max_retries=2)

    extra = {}
    if args.top_k is not None:
        extra["top_k"] = args.top_k
    if args.repetition_penalty is not None:
        extra["repetition_penalty"] = args.repetition_penalty
    if args.extra_body:
        extra.update(json.loads(args.extra_body))

    def one(fname):
        stem = os.path.splitext(fname)[0]
        content = [{"type": "image_url", "image_url": {"url": encode(os.path.join(args.images, fname), args.max_side,
                                                                       args.min_pixels, args.max_pixels)}}]
        if prompt:
            content = ([{"type": "text", "text": prompt}] + content) if args.prompt_first else (content + [{"type": "text", "text": prompt}])
        msgs = ([{"role": "system", "content": args.system}] if args.system is not None else []) + [{"role": "user", "content": content}]
        t = time.time()
        kw = dict(model=args.name, messages=msgs, max_tokens=args.max_tokens, temperature=args.temperature,
                  top_p=args.top_p, seed=args.seed, extra_body=extra or None)
        if args.presence_penalty is not None:
            kw["presence_penalty"] = args.presence_penalty
        r = client.chat.completions.create(**kw)
        dt = time.time() - t
        raw = r.choices[0].message.content or ""
        open(os.path.join(raw_dir, stem + ".txt"), "w", encoding="utf-8").write(raw)
        text = post(raw) if post else raw
        open(os.path.join(args.out, stem + ".md"), "w", encoding="utf-8").write(text)
        return {"image": fname, "latency": dt, "prompt_tokens": r.usage.prompt_tokens,
                "completion_tokens": r.usage.completion_tokens, "finish": r.choices[0].finish_reason}

    t0 = time.time()
    recs, errors = [], []
    with ThreadPoolExecutor(args.concurrency) as ex:
        futs = {ex.submit(one, f): f for f in images}
        for i, fut in enumerate(as_completed(futs), 1):
            try:
                recs.append(fut.result())
            except Exception as e:  # noqa: BLE001
                errors.append({"image": futs[fut], "error": f"{type(e).__name__}: {e}"})
            if i % 100 == 0:
                print(f"{i}/{len(images)} done, {time.time() - t0:.0f}s", flush=True)
    wall = time.time() - t0
    with open(os.path.join(args.out, "_timing.jsonl"), "w") as f:
        for r in recs + errors:
            f.write(json.dumps(r) + "\n")
    lat = sorted(r["latency"] for r in recs) or [0]
    summary = {"name": args.name, "pages": len(recs), "errors": len(errors), "wall_sec": wall,
               "pages_per_sec": len(recs) / wall if wall else 0, "concurrency": args.concurrency,
               "latency_p50": lat[len(lat) // 2], "latency_p95": lat[int(0.95 * (len(lat) - 1))],
               "prompt_tokens": sum(r["prompt_tokens"] for r in recs),
               "completion_tokens": sum(r["completion_tokens"] for r in recs),
               "finish_length": sum(r["finish"] == "length" for r in recs), "args": vars(args)}
    json.dump(summary, open(os.path.join(args.out, "_summary.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "args"}))


if __name__ == "__main__":
    main()
