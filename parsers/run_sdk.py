"""SDK-based parsers (official pipelines) against a local vLLM server.

  mineru : mineru-vl-utils MinerUClient(http-client).two_step_extract + json2md (MinerU2.5-Pro card, defaults)
  paddle : paddleocr PaddleOCRVL(pipeline_version="v1.6", vl_rec_backend="vllm-server"); layout PP-DocLayoutV3 on CPU
Writes preds/<key>/<stem>.md and preds/<key>/_summary.json (wall time, pages/s).
"""
import argparse
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.expanduser("~/work/parsers")


def run_mineru(args, images, out):
    from mineru_vl_utils import MinerUClient
    from mineru_vl_utils.post_process import json2md
    from PIL import Image

    client = MinerUClient(backend="http-client", server_url=f"http://127.0.0.1:{args.port}", model_name=args.name,
                          max_concurrency=args.concurrency, use_tqdm=False)

    def one(f):
        blocks = client.two_step_extract(Image.open(os.path.join(args.images, f)).convert("RGB"))
        md = json2md(blocks)
        open(os.path.join(out, os.path.splitext(f)[0] + ".md"), "w", encoding="utf-8").write(md)
        json.dump(blocks, open(os.path.join(out, "_raw", os.path.splitext(f)[0] + ".json"), "w"), ensure_ascii=False)

    return pool(one, images, args.concurrency)


def run_paddle(args, images, out):
    from paddleocr import PaddleOCRVL

    pipe = PaddleOCRVL(pipeline_version="v1.6", vl_rec_backend="vllm-server",
                       vl_rec_server_url=f"http://127.0.0.1:{args.port}/v1", vl_rec_api_model_name=args.name,
                       vl_rec_max_concurrency=args.concurrency, layout_detection_model_name="PP-DocLayoutV3",
                       layout_detection_model_dir=os.path.join(ROOT, "models/PP-DocLayoutV3"), device="cpu")
    # Paddle predictors are not thread-safe: pass all pages to one predict() call and let the
    # pipeline's own queues (use_queues) overlap layout and VLM requests.
    errors = []
    paths = [os.path.join(args.images, f) for f in images]
    for i, res in enumerate(pipe.predict(paths, use_queues=True), 1):
        try:
            stem = os.path.splitext(os.path.basename(res["input_path"]))[0]
            md = res.markdown
            text = md.get("markdown_texts", "") if isinstance(md, dict) else str(md)
            open(os.path.join(out, stem + ".md"), "w", encoding="utf-8").write(text)
        except Exception as e:  # noqa: BLE001
            errors.append({"index": i, "error": f"{type(e).__name__}: {e}"})
        if i % 100 == 0:
            print(f"{i}/{len(images)}", flush=True)
    return errors


def pool(fn, images, n):
    errors = []
    with ThreadPoolExecutor(n) as ex:
        futs = {ex.submit(fn, f): f for f in images}
        for i, fut in enumerate(as_completed(futs), 1):
            try:
                fut.result()
            except Exception as e:  # noqa: BLE001
                errors.append({"image": futs[fut], "error": f"{type(e).__name__}: {e}"})
            if i % 100 == 0:
                print(f"{i}/{len(images)}", flush=True)
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["mineru", "paddle"])
    ap.add_argument("--name", required=True)
    ap.add_argument("--port", type=int, default=18001)
    ap.add_argument("--images", default=f"{ROOT}/data/images")
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=64)
    ap.add_argument("--workers", type=int, default=8, help="page-level threads (paddle)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--shard", default="0/1", help="i/N: process every N-th page starting at i (parallel CPU layout)")
    args = ap.parse_args()
    os.makedirs(os.path.join(args.out, "_raw"), exist_ok=True)
    images = sorted(f for f in os.listdir(args.images) if f.lower().endswith((".jpg", ".jpeg", ".png")))
    if args.limit:
        images = images[: args.limit]
    si, sn = map(int, args.shard.split("/"))
    images = images[si::sn]
    t0 = time.time()
    errors = {"mineru": run_mineru, "paddle": run_paddle}[args.kind](args, images, args.out)
    wall = time.time() - t0
    done = len([f for f in os.listdir(args.out) if f.endswith(".md")])
    s = {"name": args.name, "pages": done, "errors": len(errors), "wall_sec": wall, "pages_per_sec": done / wall,
         "concurrency": args.concurrency, "error_samples": errors[:5], "args": vars(args)}
    suffix = "" if sn == 1 else f"_shard{si}"
    json.dump(s, open(os.path.join(args.out, f"_summary{suffix}.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in s.items() if k != "args"}))


if __name__ == "__main__":
    main()
