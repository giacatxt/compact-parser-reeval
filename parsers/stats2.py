"""Revision analyses on top of stats.py (same page-level scores, same 2000 page resamples, seed 0).

  1. failure accounting per system: missing/empty prediction files and generations stopped at the token limit
  2. all pairwise differences among the six default-mode systems: percentile CIs, Holm-adjusted bootstrap p-values,
     and max-T simultaneous 95% intervals
  3. common failure policy: rescore every system on the pages where none of the compared systems failed
  4. subset rankings with uncertainty: page bootstrap within each attribute subset (shared page indices across
     systems), 95% interval of Kendall's tau against the full-set order, and P(rank 1) per system
Usage: python stats2.py <results_dir> <preds_dir> <out_json> [repeat pairs "a:b,..."]
"""
import json
import os
import sys
from collections import defaultdict
from itertools import combinations

import numpy as np

import stats

SIX = ["ovisocr3", "ovisocr2", "paddleocrvl16", "mineru25pro", "glmocr", "wevisdoc"]
ALL = SIX + ["xiaomi_e2e", "lightonocr2"]  # subset analysis uses these eight (first round)
EXTRA = ["xiaomi_2stage", "hunyuanocr15"]  # revision runs: failures and overall only
B = 2000


def failures(pdir, key, pages):
    d = os.path.join(pdir, key)
    stem = {os.path.splitext(p)[0]: p for p in pages}
    empty = set()
    for s, p in stem.items():
        f = os.path.join(d, s + ".md")
        if not os.path.isfile(f) or os.path.getsize(f) < 2:
            empty.add(p)
    trunc = set()
    t = os.path.join(d, "_timing.jsonl")
    if os.path.isfile(t):
        for line in open(t, encoding="utf-8"):
            r = json.loads(line)
            if r.get("finish") == "length":
                trunc.add(r["image"])
    r = os.path.join(d, "repetition_retry_report.json")
    if os.path.isfile(r):
        for im in json.load(open(r, encoding="utf-8")).get("images", []):
            chosen = im.get("retry") if im.get("adopted") is False and im.get("retry") else im.get("primary")
            if (chosen or {}).get("metadata", {}).get("finish_reason") == "length":
                trunc.add(os.path.basename(im["image_path"]))
    return empty, trunc


def kendall(a, b):
    """tau-a between two rankings given as lists of the same keys."""
    pa = {k: i for i, k in enumerate(a)}
    pb = {k: i for i, k in enumerate(b)}
    c = d = 0
    for x, y in combinations(a, 2):
        s = (pa[x] - pa[y]) * (pb[x] - pb[y])
        c += s > 0
        d += s < 0
    n = len(a)
    return (c - d) / (n * (n - 1) / 2)


def holm(p):
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(order):
        run = max(run, (m - i) * p[j])
        adj[j] = min(1.0, run)
    return adj


def pair_analysis(sc, keys, boots, sel=None):
    """sel: optional boolean page mask applied before resampling (common failure policy)."""
    n = len(next(iter(sc.values()))["text"])
    idx = np.arange(n) if sel is None else np.flatnonzero(sel)
    bidx = boots if sel is None else idx[np.random.default_rng(0).integers(0, len(idx), size=(B, len(idx)))]
    point = {k: stats.overall(sc[k], idx) for k in keys}
    per = {k: np.array([stats.overall(sc[k], b) for b in bidx]) for k in keys}
    pairs = list(combinations(sorted(keys, key=lambda k: -point[k]), 2))
    d_hat = np.array([point[a] - point[b] for a, b in pairs])
    d_b = np.array([per[a] - per[b] for a, b in pairs])  # pairs x B
    lo, hi = np.percentile(d_b, [2.5, 97.5], axis=1)
    p = np.array([min(1.0, 2 * min((x <= 0).mean(), (x >= 0).mean())) for x in d_b])
    se = d_b.std(axis=1, ddof=1)
    tmax = np.max(np.abs((d_b - d_hat[:, None]) / se[:, None]), axis=0)
    c = float(np.percentile(tmax, 95))
    p_holm = holm(p)
    out = []
    for i, (a, b) in enumerate(pairs):
        out.append({"pair": f"{a} - {b}", "delta": float(d_hat[i]), "ci95": [float(lo[i]), float(hi[i])],
                    "p_boot": float(p[i]), "p_holm": float(p_holm[i]),
                    "simul95": [float(d_hat[i] - c * se[i]), float(d_hat[i] + c * se[i])]})
    summ = {"n_pages": int(len(idx)), "maxT_crit": c,
            "unresolved_uncorrected": int(sum(1 for o in out if o["ci95"][0] <= 0 <= o["ci95"][1])),
            "unresolved_holm": int(sum(1 for o in out if o["p_holm"] >= 0.05)),
            "unresolved_maxT": int(sum(1 for o in out if o["simul95"][0] <= 0 <= o["simul95"][1])),
            "overall": {k: float(point[k]) for k in keys},
            "ci95": {k: [float(np.percentile(per[k], 2.5)), float(np.percentile(per[k], 97.5))] for k in keys}}
    return summ, out


def main():
    rdir, pdir, out_json = sys.argv[1:4]
    repeat_arg = sys.argv[4] if len(sys.argv) > 4 else ""
    pages, attrs, has = stats.load_gt()
    keys = [k for k in ALL if os.path.isdir(os.path.join(rdir, k))]
    extra = [k for k in EXTRA if os.path.isfile(os.path.join(rdir, k, "predictions_quick_match_metric_result.json"))]
    sc = {k: stats.page_scores(os.path.join(rdir, k), pages, has) for k in keys + extra}
    boots = np.random.default_rng(0).integers(0, len(pages), size=(B, len(pages)))
    res = {"failures": {}, "pairs_full": {}, "pairs_common": {}, "subsets": {}, "repeats": {}}

    # 1. failures
    fail_any6, fail_any8 = set(), set()
    for k in keys + extra:
        e, t = failures(pdir, k, pages)
        res["failures"][k] = {"empty_or_missing": len(e), "token_limit": len(t), "pages": sorted(e | t)}
        if k in SIX:
            fail_any6 |= e | t
        fail_any8 |= e | t

    # 2. pairs on all pages, 3. pairs on the common non-failed page set
    six = [k for k in SIX if k in sc]
    res["pairs_full"]["summary"], res["pairs_full"]["pairs"] = pair_analysis(sc, six, boots)
    mask = np.array([p not in fail_any6 for p in pages])
    res["pairs_common"]["summary"], res["pairs_common"]["pairs"] = pair_analysis(sc, six, boots, mask)
    res["pairs_common"]["summary"]["excluded_pages"] = int((~mask).sum())
    mask8 = np.array([p not in fail_any8 for p in pages])
    res["extra"] = {}
    for k in extra:
        bs = np.array([stats.overall(sc[k], b) for b in boots])
        res["extra"][k] = {"overall": float(stats.overall(sc[k])), "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                           "text_edit": float(1 - np.nanmean(sc[k]["text"])), "table_teds": float(100 * np.nanmean(sc[k]["table"])),
                           "formula_cdm": float(100 * np.nanmean(sc[k]["formula"]))}
    res["common8"] = {"excluded_pages": int((~mask8).sum()),
                      "overall": {k: float(stats.overall(sc[k], np.flatnonzero(mask8))) for k in keys}}

    # 4. subsets
    full_order = sorted(keys, key=lambda k: -stats.overall(sc[k]))
    groups = defaultdict(list)
    for i, p in enumerate(pages):
        for kk, v in attrs[p].items():
            for x in (v if isinstance(v, list) else [v]):
                groups[f"{kk}={x}"].append(i)
    rng = np.random.default_rng(0)
    for g, ids in groups.items():
        if len(ids) < 30:
            continue
        ids = np.array(ids)
        comps = [c for c in ("text", "table", "formula") if np.sum(~np.isnan(sc[keys[0]][c][ids])) >= 10]

        def sub_overall(k, sel):
            return float(np.mean([100 * np.nanmean(sc[k][c][sel]) for c in comps]))

        point = {k: sub_overall(k, ids) for k in keys}
        order = sorted(keys, key=lambda k: -point[k])
        bs = rng.integers(0, len(ids), size=(B, len(ids)))
        taus, top = [], defaultdict(int)
        for b in bs:
            sel = ids[b]
            v = {k: sub_overall(k, sel) for k in keys}
            o = sorted(keys, key=lambda k: -v[k])
            taus.append(kendall(full_order, o))
            top[o[0]] += 1
        res["subsets"][g] = {"n": int(len(ids)), "components": comps, "order": order,
                             "tau": kendall(full_order, order),
                             "tau_ci95": [float(np.percentile(taus, 2.5)), float(np.percentile(taus, 97.5))],
                             "p_top1": {k: top[k] / B for k in keys if top[k]}}

    # 5. repeat runs (run-to-run differences on identical inputs)
    for pr in filter(None, repeat_arg.split(",")):
        a, b = pr.split(":")
        sa = sc[a] if a in sc else stats.page_scores(os.path.join(rdir, a), pages, has)
        sb = stats.page_scores(os.path.join(rdir, b), pages, has)
        d = np.array([stats.overall(sa, x) - stats.overall(sb, x) for x in boots])
        res["repeats"][pr] = {"overall_a": float(stats.overall(sa)), "overall_b": float(stats.overall(sb)),
                              "delta": float(stats.overall(sa) - stats.overall(sb)),
                              "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]}

    json.dump(res, open(out_json, "w"), indent=1)
    print("failures:", {k: (v["empty_or_missing"], v["token_limit"]) for k, v in res["failures"].items()})
    for name in ("pairs_full", "pairs_common"):
        s = res[name]["summary"]
        print(name, {x: s[x] for x in s if x.startswith(("n_", "unres", "maxT", "excl"))})
        print("  overall", {k: round(v, 2) for k, v in s["overall"].items()})
    print("common8", res["common8"])
    big = {g: v for g, v in res["subsets"].items()}
    for g, v in sorted(big.items(), key=lambda x: -x[1]["n"]):
        lead = max(v["p_top1"], key=v["p_top1"].get)
        print(f"{g:34s} n={v['n']:4d} tau={v['tau']:+.2f} [{v['tau_ci95'][0]:+.2f},{v['tau_ci95'][1]:+.2f}] "
              f"top={v['order'][0]} P(top1 max)={lead}:{v['p_top1'][lead]:.2f}")
    print("extra", res["extra"])
    print("repeats", res["repeats"])


if __name__ == "__main__":
    main()
