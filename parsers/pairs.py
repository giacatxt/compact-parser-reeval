"""All-pairs paired bootstrap (2000 page resamples, seed 0) on top of stats.py's page-level scores.
Usage: python pairs.py <results_dir> <model_key>...   -> prints delta [95% CI] for every pair (row minus column)."""
import os
import sys
from itertools import combinations

import numpy as np

import stats

rdir, keys = sys.argv[1], sys.argv[2:]
pages, attrs, has = stats.load_gt()
sc = {k: stats.page_scores(os.path.join(rdir, k), pages, has) for k in keys}
boots = np.random.default_rng(0).integers(0, len(pages), size=(2000, len(pages)))
per = {k: np.array([stats.overall(sc[k], b) for b in boots]) for k in keys}
for a, b in combinations(keys, 2):
    d = per[a] - per[b]
    lo, hi = np.percentile(d, [2.5, 97.5])
    print(f"{a:14s} - {b:14s} {stats.overall(sc[a]) - stats.overall(sc[b]):+.2f} [{lo:+.2f}, {hi:+.2f}]{'' if lo > 0 or hi < 0 else '  n.s.'}")
