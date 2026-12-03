# Survey search and provenance records (v3 IJCAI survey, revision of 2 Dec 2026)

- `arxiv_search.py`, `results3.json`: the five fixed arXiv advanced-search queries (run 2026-12-02 14:12 UTC from the B300 server; first-submission dates 2024-10-01..2026-11-30) and their raw results.
- `search_log.csv`: one row per record (225 unique + 5 snowballed) with screening decision and reason. Title/abstract reasons were assigned by keyword rules plus manual overrides; spot-check before quoting category counts.
- `lit_findings.md`: counts (332 retrieved, 225 unique, 73 screened in, 36 + 3 snowballed included = 39 reports / 38 systems), per-system facts, version pins, OvisOCR3 KIE and cross-page results.
- `table3_provenance.md`: cell-by-cell provenance of the cross-benchmark table (benchmark-maintainer leaderboards read 2026-12-02 vs developer reports vs the OvisOCR3 consolidation) and recomputed claims under three source policies.
- `taxonomy_attrs.md`: pipeline / label source / post-training / grounding attributes. Compiled from web-search summaries because arxiv.org was blocked from the local machine; the attributes used in the paper were re-checked against full texts where available.
