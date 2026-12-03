# Re-evaluation artifacts: compact document parsers on OmniDocBench v1.6

These are the artifacts for the IJCAI-27 survey submission *Beyond Leaderboard Scores: A Survey of Compact Vision-Language Document Parsers, Their Evaluation, and Implications for Structured Extraction*:
- the common-protocol re-evaluation (Section 4.3, Table 3);
- the structured literature search (Section 1, Tables 1–2).

## Contents

### `parsers/`: re-evaluation

**Inference.** One recipe per parser: `run_models.sh`, `serve.sh`, `run_chat.py`, `run_sdk.py`, `run_lighton.sh`, `postproc.py`, `prompt_ovisocr2.txt`, `prompt_ovisocr3.txt`. Each recipe sets the prompt, image preprocessing, decoding parameters, post-processing and layout model. Parsers are served with vLLM 0.27.1, at 64 concurrent requests, on one GPU.

**Evaluation.** `eval.sh` runs the official OmniDocBench v1.6 evaluation inside the container `ghcr.io/zeng-weijun/omnidocbench-eval:repro-ubuntu2204`.

**Retries.**
- `retry.sh` re-runs GLM-OCR's failed pages, and WeVisDoc's token-limit pages at the doubled limit its documentation advises.
- `retry_glm_r2.sh` does the same for the GLM-OCR repeat run.

**Analysis.**
- `stats.py` computes page-level scores exactly as the official aggregate does, plus paired page-bootstrap intervals (B = 2,000, seed 0) and per-attribute subsets. Output: `results/stats.json`.
- `stats2.py` runs the revision analyses. Output: `results/stats2.json`. It covers:
  - failure accounting;
  - all pairwise differences among the six first-round default-mode systems, with Holm-adjusted p-values and max-T simultaneous intervals;
  - the common failure policy;
  - within-subset bootstrap;
  - repeat runs.
- `pairs.py` prints all-pairs paired bootstrap differences.
- `export_page_scores.py` writes the per-page scores of all twelve configurations to one CSV, using the same function as `stats.py`. It then reads the file back and checks it against the official outputs.

**Per-configuration outputs.** `results/<system>/` holds the official metric output (`predictions_quick_match_metric_result.json`), the run summary, and wall-clock time. The configurations are:
- first round: `ovisocr3`, `ovisocr2`, `paddleocrvl16`, `mineru25pro`, `glmocr`, `wevisdoc`, `xiaomi_e2e`, `lightonocr2`;
- repeats: `ovisocr3_r2`, `glmocr_r2`;
- revision runs: `xiaomi_2stage`, `hunyuanocr15`.

**Operational scripts.** `queue*.sh`, `swap.sh`, `setup_env.sh`, `gpu_monitor.sh`, `wait_eval_mineru.sh`, `debug_mineru*.sh`. The `debug_mineru*.sh` scripts document how the MinerU2.5-Pro fix below was found.

### `survey_search/`: structured search

This folder holds the arXiv queries, raw results, screening log, the provenance of the cross-benchmark table, and the taxonomy attributes. See its README. `table3_provenance.md` covers the table that is **Table 2** in the submitted paper.

## Where each reported number comes from

| Paper | File |
|---|---|
| Table 3: Ours, 95% CI, TEDS, CDM | `results/stats.json` (`models`); `results/<system>/predictions_quick_match_metric_result.json` |
| Table 3: Xiaomi-OCR-0 two-stage and HunyuanOCR-1.5 rows | `results/xiaomi_2stage/`, `results/hunyuanocr15/`; `results/stats2.json` (`extra`) |
| Table 3: Fail column | `results/stats2.json` (`failures`) |
| §4.3: paired differences, Holm, max-T | `results/stats2.json` (`pairs_full`) |
| §4.3: common failure policy | `results/stats2.json` (`pairs_common`) |
| §4.3: repeat runs | `results/stats2.json` (`repeats`); `results/ovisocr3_r2/`, `results/glmocr_r2/` |
| §4.3: subset rankings | `results/stats2.json` (`subsets`) |
| §1 Search and selection; Table 1 | `survey_search/` |
| Table 2 provenance | `survey_search/table3_provenance.md` |

## Configuration fixes (weights and decoding settings unchanged)

- **MinerU2.5-Pro.** The released configuration declares tied input and output embeddings only in its text sub-configuration. Under vLLM 0.27.1 the output layer is therefore left uninitialized, and the official client returns empty pages without reporting an error. Fix: add a top-level `"tie_word_embeddings": true` to `config.json`.
- **Xiaomi-OCR-0.** The documented context length equals the maximum output length, so every request is rejected. Fix: serve with a context length of 32,768 and keep the output cap at 16,384.

## Reproducing

- Scripts assume a working directory `~/work`; machine-specific paths were replaced with it.
- Place OmniDocBench v1.6 (1,651 pages) under `~/work/parsers/data/`, then run the recipes in `run_models.sh` and the evaluation in `eval.sh`.
- Then run:
  - `python stats.py <results_dir> <system> ...`
  - `python stats2.py <results_dir> <preds_dir> <out_json> [repeat pairs]`

## Not included in this archive

The archive does not include:
- the per-page predictions (Markdown output for every page and system);
- the per-sample evaluation files (`*_result.json`), which `stats.py` and `stats2.py` read.

To re-run the analysis scripts, regenerate both with the recipes and evaluation above. The files in `results/` hold the outputs behind the paper's re-evaluation numbers (see the table above).

## License

The code and result files in this repository are released under the MIT License (see `LICENSE`). OmniDocBench and the evaluated parsers keep their own licenses.
