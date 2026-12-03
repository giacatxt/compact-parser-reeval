"""Page-level scores, paired bootstrap, and per-attribute rankings from official OmniDocBench v1.6 outputs.

Per-page components follow the official aggregation (src/core/metrics.py, src/runtime/eval_report.py):
  text   : per page sum(Edit_num)/sum(upper_len) over text_block samples; mean over pages  -> 1 - edit
  table  : per page mean TEDS over table samples; GT table pages without samples score 0; mean over pages
  formula: per page mean CDM over display_formula samples; GT formula pages without samples score 0
  overall = (100*(1-text) + 100*TEDS + 100*CDM) / 3
Usage: python stats.py <results_dir> <model_key>...   (results_dir/<key>/ holds the eval's ./result files)
"""
import glob
import json
import os
import sys
from collections import defaultdict

import numpy as np

GT = os.path.expanduser("~/work/parsers/data/OmniDocBench.json")


def img_name(img_id):
    return img_id if img_id.endswith((".jpg", ".png")) else "_".join(img_id.split("_")[:-1])


def load_gt():
    gt = json.load(open(GT, encoding="utf-8"))
    pages, attrs, has = [], {}, defaultdict(set)
    for p in gt:
        name = os.path.basename(p["page_info"]["image_path"])
        pages.append(name)
        attrs[name] = p["page_info"].get("page_attribute", {})
        for d in p.get("layout_dets", []):
            if d.get("category_type") == "table" and not d.get("ignore"):
                has["table"].add(name)
            if d.get("category_type") == "equation_isolated" and not d.get("ignore"):
                has["display_formula"].add(name)
    return pages, attrs, has


def find(dirpath, element):
    f = glob.glob(os.path.join(dirpath, f"*_{element}_result.json"))
    return json.load(open(f[0], encoding="utf-8")) if f else []


def page_scores(dirpath, pages, has):
    idx = {p: i for i, p in enumerate(pages)}
    n = len(pages)
    out = {}
    # text
    num, den = np.zeros(n), np.zeros(n)
    for s in find(dirpath, "text_block"):
        if "Edit_num" in s and s.get("upper_len"):
            i = idx[img_name(s["img_id"])]
            num[i] += s["Edit_num"]
            den[i] += s["upper_len"]
    mask = den > 0
    out["text"] = (np.where(mask, 1 - num / np.maximum(den, 1), np.nan))
    for element, metric, key in [("table", "TEDS", "table"), ("display_formula", "CDM", "formula")]:
        sums, cnt = np.zeros(n), np.zeros(n)
        for s in find(dirpath, element):
            m = (s.get("metric") or {}).get(metric)
            if m is None:
                continue
            i = idx[img_name(s["img_id"])]
            sums[i] += m
            cnt[i] += 1
        v = np.full(n, np.nan)
        for p in has[element]:
            i = idx[p]
            v[i] = sums[i] / cnt[i] if cnt[i] else 0.0
        out[key] = v
    return out


def overall(sc, sel=None):
    def m(v):
        v = v if sel is None else v[sel]
        return np.nanmean(v)
    return 100 * (m(sc["text"]) + m(sc["table"]) + m(sc["formula"])) / 3


def main():
    rdir, keys = sys.argv[1], sys.argv[2:]
    pages, attrs, has = load_gt()
    scores = {k: page_scores(os.path.join(rdir, k), pages, has) for k in keys}
    official = {}
    for k in keys:
        f = glob.glob(os.path.join(rdir, k, "*run_report*.json")) + glob.glob(os.path.join(rdir, k, "*_metric_result.json"))
        official[k] = f[0] if f else None
    rng = np.random.default_rng(0)
    B = 2000
    n = len(pages)
    boots = rng.integers(0, n, size=(B, n))
    res = {"models": {}, "pairs": {}, "attributes": {}}
    for k in keys:
        sc = scores[k]
        bs = np.array([overall(sc, b) for b in boots])
        res["models"][k] = {"overall": overall(sc), "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                            "text_edit": float(1 - np.nanmean(sc["text"])), "table_teds": float(100 * np.nanmean(sc["table"])),
                            "formula_cdm": float(100 * np.nanmean(sc["formula"]))}
    order = sorted(keys, key=lambda k: -res["models"][k]["overall"])
    for a, b in zip(order, order[1:]):
        d = np.array([overall(scores[a], x) - overall(scores[b], x) for x in boots])
        res["pairs"][f"{a} - {b}"] = {"delta": overall(scores[a]) - overall(scores[b]),
                                       "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                                       "p_le_0": float((d <= 0).mean())}
    # per-attribute overall (page subsets) and ranks
    groups = defaultdict(list)
    for i, p in enumerate(pages):
        for kk, v in attrs[p].items():
            for x in (v if isinstance(v, list) else [v]):
                groups[f"{kk}={x}"].append(i)
    for g, ids in groups.items():
        if len(ids) < 30:
            continue
        sel = np.array(ids)
        # components present on >= 10 pages of this subset (e.g. newspapers have no display formulas);
        # the subset overall averages only those components, identically for every model
        k0 = keys[0]
        comps = [c for c in ("text", "table", "formula") if np.sum(~np.isnan(scores[k0][c][sel])) >= 10]
        vals, comp_vals = {}, {}
        for k in keys:
            cv = {c: float(100 * np.nanmean(scores[k][c][sel])) for c in comps}
            comp_vals[k] = cv
            vals[k] = float(np.mean(list(cv.values()))) if cv else None
        res["attributes"][g] = {"n": len(ids), "components": comps, "scores": vals, "component_scores": comp_vals,
                                "rank": [k for k in sorted(vals, key=lambda k: -(vals[k] if vals[k] is not None else -1e9))]}
    json.dump(res, open(os.path.join(rdir, "stats.json"), "w"), indent=1)
    for k in order:
        m = res["models"][k]
        print(f"{k:16s} overall {m['overall']:.2f} [{m['ci95'][0]:.2f}, {m['ci95'][1]:.2f}]  text_edit {m['text_edit']:.4f}  "
              f"TEDS {m['table_teds']:.2f}  CDM {m['formula_cdm']:.2f}")
    for p, v in res["pairs"].items():
        print(f"{p}: {v['delta']:+.2f} [{v['ci95'][0]:+.2f}, {v['ci95'][1]:+.2f}] p={v['p_le_0']:.3f}")


if __name__ == "__main__":
    main()
