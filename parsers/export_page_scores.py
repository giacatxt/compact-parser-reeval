"""Export the per-page scores behind the re-evaluation (Section 4.3, Table 3) to one CSV.

Each row is one OmniDocBench v1.6 page under one configuration. The three per-page components
come from stats.page_scores, so they are exactly the values that stats.py and stats2.py use:
  text     1 - normalized edit distance over the page's text blocks
           (empty when the page has no scored text block)
  table    mean TEDS over the page's tables; a ground-truth table page without a matched
           sample scores 0 (empty when the page has no ground-truth table)
  formula  mean CDM over the page's display formulas, with the same rule
           (empty when the page has no ground-truth display formula)
A configuration's official overall is 100 * (mean(text) + mean(table) + mean(formula)) / 3, each
mean taken over the non-empty cells of that configuration's rows. Failed pages per configuration
are listed in results/stats2.json (failures.<config>.pages).

After writing the CSV, the script reads it back and checks, for every configuration, that the three
means equal the official evaluation output (<results_dir>/<config>/*_metric_result.json). It exits
with status 1 if any check fails.

Usage: python export_page_scores.py <results_dir> <out_csv> [--gt OmniDocBench.json] [config ...]
  <results_dir>/<config>/ holds the evaluation's per-sample *_result.json files, as for stats.py.
  The default configurations are the twelve in results/ of this repository.
"""
import argparse
import csv
import glob
import json
import math
import os
import sys

import stats

CONFIGS = ["ovisocr3", "ovisocr2", "paddleocrvl16", "mineru25pro", "glmocr", "wevisdoc",
           "xiaomi_e2e", "lightonocr2", "ovisocr3_r2", "glmocr_r2", "xiaomi_2stage", "hunyuanocr15"]
COMPONENTS = ["text", "table", "formula"]
TOL = 1e-9


def cell(v):
    v = float(v)
    return "" if math.isnan(v) else repr(v)


def official(dirpath):
    """Official page-averaged components, as the evaluation reports them."""
    f = glob.glob(os.path.join(dirpath, "*_metric_result.json"))
    if not f:
        return None
    m = json.load(open(f[0], encoding="utf-8"))
    return {"text": 1 - m["text_block"]["page"]["Edit_dist"]["ALL"],
            "table": m["table"]["page"]["TEDS"]["ALL"],
            "formula": m["display_formula"]["page"]["CDM"]["ALL"]}


def official_counts(dirpath):
    """Official page denominators, when the run summary records them."""
    f = glob.glob(os.path.join(dirpath, "*_run_summary.json"))
    try:
        d = json.load(open(f[0], encoding="utf-8"))["page_denominators"]
        return {"text": d["text_block"]["Edit_dist"]["ALL"], "table": d["table"]["TEDS"]["ALL"],
                "formula": d["display_formula"]["CDM"]["ALL"]}
    except (IndexError, KeyError, TypeError):
        return None


def main():
    ap = argparse.ArgumentParser(description="Export per-page scores to CSV and check them.")
    ap.add_argument("results_dir")
    ap.add_argument("out_csv")
    ap.add_argument("configs", nargs="*", default=CONFIGS)
    ap.add_argument("--gt", help="path to OmniDocBench.json (default: stats.GT)")
    a = ap.parse_args()
    if a.gt:
        stats.GT = a.gt
    missing = [c for c in a.configs if not os.path.isdir(os.path.join(a.results_dir, c))]
    if missing:
        sys.exit(f"missing configuration directories in {a.results_dir}: {', '.join(missing)}")

    pages, _, has = stats.load_gt()
    with open(a.out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["config", "page"] + COMPONENTS)
        for c in a.configs:
            sc = stats.page_scores(os.path.join(a.results_dir, c), pages, has)
            for i, p in enumerate(pages):
                w.writerow([c, p] + [cell(sc[k][i]) for k in COMPONENTS])

    # Read the file back, so the check covers what was written.
    vals = {c: {k: [] for k in COMPONENTS} for c in a.configs}
    with open(a.out_csv, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for k in COMPONENTS:
                if r[k] != "":
                    vals[r["config"]][k].append(float(r[k]))
    ok = True
    for c in a.configs:
        mean = {k: math.fsum(v) / len(v) if v else float("nan") for k, v in vals[c].items()}
        n = "/".join(str(len(vals[c][k])) for k in COMPONENTS)
        line = f"{c:14s} overall {100 * sum(mean.values()) / 3:.4f}  pages text/table/formula {n}"
        ref = official(os.path.join(a.results_dir, c))
        if ref is None:
            ok = False
            line += "  NO OFFICIAL OUTPUT"
        else:
            diff = max(abs(mean[k] - ref[k]) for k in COMPONENTS)
            line += f"  official {100 * sum(ref.values()) / 3:.4f}  max diff {diff:.1e}"
            if not diff < TOL:
                ok = False
                line += "  MISMATCH"
        cnt = official_counts(os.path.join(a.results_dir, c))
        if cnt is not None and any(len(vals[c][k]) != cnt[k] for k in COMPONENTS):
            line += "  (official pages " + "/".join(str(cnt[k]) for k in COMPONENTS) + ")"
        print(line)
    print(f"{'OK' if ok else 'CHECK FAILED'}: wrote {len(pages)} pages x {len(a.configs)} configurations to {a.out_csv}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
