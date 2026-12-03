# Literature findings for the v3 IJCAI survey revision (compiled 2026-12-02)

Sources: every arXiv fact below comes from the arXiv abstract page and the arXiv HTML full text
(or the PDF text where no HTML exists), downloaded on 2026-12-02 from the lab server. The local
machine and the web-fetch tool could not reach arxiv.org (firewall page / HTTP 503). Publisher BibTeX
came from aclanthology.org, openaccess.thecvf.com, proceedings.neurips.cc and doi.org (ACM).
Raw files: `scratchpad/litsearch/raw/` (abs and full-text HTML), converted text in `scratchpad/litsearch/txt/`.
"Self-reported" means the number appears in the system's own report. "Consolidation" means another
report, a benchmark paper or a leaderboard quoted by one, gives the number.
**UNVERIFIED** marks anything I could not confirm in a primary source.

---------------------------------------------------------------------------------------------------

## Task 1. Structured search

### 1.1 What was run (record this as the search procedure)

* **Endpoint.** The arXiv API (`export.arxiv.org/api/query`) returned **HTTP 403** from the lab server and
  was blocked from the local machine. So the same queries went to the arXiv advanced-search interface
  (`https://arxiv.org/search/advanced`), which searches the same arXiv metadata index. Field codes map
  as follows: `abs:` = field *abstract*, `ti:` = *title*, `all:` = *all fields*.
* **Date filter:** `date-filter_by=date_range`, 2024-10-01 to 2026-11-30, `date_type=submitted_date_first`
  (date of the original v1 submission). Cross-lists are included, all archives are searched, and results come 200 per page.
* **Run date:** 2026-12-02, 14:12 UTC (final run; a pilot run at 14:08 UTC gave identical counts).
* **Script:** `scratchpad/litsearch/arxiv_search.py`; raw results are in `results3.json`.

| ID | Query (arXiv advanced-search terms, ANDed) | Equivalent API syntax | Hits |
|----|--------------------------------------------|------------------------|-----:|
| Q1 | abstract=`"document parsing"` AND abstract=`OCR OR "vision-language"` | `abs:"document parsing" AND (abs:OCR OR abs:"vision-language")` | 61 |
| Q2 | title=`OCR` AND abstract=`document*` | `ti:OCR AND abs:document*` | 132 |
| Q3 | abstract=`OmniDocBench*` | `abs:OmniDocBench*` | 52 |
| Q4 | all=`Real5-OmniDocBench OR PureDocBench OR MDPBench` | `all:(Real5-OmniDocBench OR PureDocBench OR MDPBench)` | 14 |
| Q5 | abstract=`"document parsing"` AND abstract=`VLM OR "vision language" OR multimodal OR MLLM` | `abs:"document parsing" AND (abs:VLM OR ...)` | 73 |

Q2 uses `document*` (trailing wildcard) because `ti:OCR AND abs:"document"` behaves the same on
this index: both return 132. Q3 uses `OmniDocBench*` so that it also matches "OmniDocBench-v1.6" tokens.

### 1.2 Counts

| Stage | n |
|-------|--:|
| Records retrieved (sum over Q1-Q5) | **332** |
| Unique records after de-duplication by arXiv id | **225** |
| Excluded on title/abstract | 152 |
| Screened in on title/abstract (page-level parser model proposed) | **73** |
| Excluded after full-text check | 37 |
| **Included from database search** | **36** reports |
| Additional records from backward snowballing (comparison tables of included reports; the reviewer's list) | 5 |
| ...of which included | 3 (HunyuanOCR, DeepSeek-OCR 2, MonkeyOCR) |
| **Total included** | **39 reports** (38 distinct systems: 2603.24326 is a second PaddleOCR-VL report) |

Breakdown of the 152 title/abstract exclusions, computed from the CSV: benchmarks, datasets, metrics or evaluation studies 56;
language-, script- or historical-text OCR 18; information-extraction, domain or translation applications 14;
retrieval/QA/RAG applications 13; post-OCR correction, post-processing or restoration 11; layout or reading-order
components 7; security/attack studies 6; table-only components 5; surveys 4; acceleration or compression
methods 3; others 15 (general VLMs, OCR-free VQA models, line-level or crop-level recognizers, and miscellaneous).
The CSV gives the exact reason for each record. The title/abstract reasons were assigned by title keyword rules
plus manual overrides (`litsearch/build_csv.py`). Spot-check them before quoting category counts in the paper.

Full-text exclusions, by criterion: (ii) more than 4B parameters or count not stated: Infinity-Parser 7B, Logics-Parsing 7B,
olmOCR 2 7B, Youtu-Parsing-Omni 5B, Stockmark JapanDocReader 30B-A3B; **count not stated:
MonkeyOCR v1.5, GravityOCR, FD-RL, LingDT-VL-OCR**. (iii) no overall score on the required
benchmarks: Ocean-OCR, PILOT, DianJin-OCR-R1, Baseer, GutenOCR, Typhoon OCR v1, MeDocVL, DODO,
dots.mocr, MinerU-Diffusion, DharmaOCR, TexOCR, CADP, OCRia-1, OCRia-nano-1, TongGuOCR,
Chitrapathak. (i) not a single released parser or detector-plus-recognizer system: NovaLAD, PaddleOCR 3.0, PTP, P-MTP,
LayoutLite, DocPO, GAD-RL, SAVIOR, Read-Parse-Describe, a comparative study (2610.11818).
One record is a duplicate: 2510.15349, which its authors say was uploaded by mistake in place of a new version of 2506.03197.

CSV: `scratchpad/search_log.csv`, with columns arxiv_id, title, query, decision, reason. It has 230 rows:
225 from the database search and 5 from snowballing (query = "snowball").

### 1.3 Included systems (params as stated in each report; score = first overall the report gives)

| arXiv | System | Params | Design | Overall reported in own report |
|---|---|---|---|---|
| 2506.05218 (snowball) | MonkeyOCR | 3B LMM + DETR detector + relation model | 2-stage (3 modules) | ODB v1.5 91.02 (MonkeyOCR-3B, arXiv v2 Table 12) |
| 2509.22186 | MinerU2.5 | 1.2B | 2-stage in one model | ODB v1.5 90.67 |
| 2510.14528 | PaddleOCR-VL | 0.9B + PP-DocLayoutV2 | 2-stage | ODB v1.5 92.86 |
| 2510.18234 | DeepSeek-OCR | 3B MoE (A570M) + 380M encoder | E2E | ODB (v1.0) overall **edit distance** only (borderline for iii) |
| 2511.19575 (snowball) | HunyuanOCR | 1B | E2E | ODB 94.10 (Table 4; v1.5 numbers) |
| 2511.20478 | Nemotron Parse 1.1 | 885M | E2E | ODB (v1.0) edit (borderline for iii) |
| 2512.02498 | dots.ocr | 1.2B ViT + 1.7B LLM | E2E | ODB (v1.0) OverallEdit 0.125 EN / 0.160 ZH |
| 2601.14251 | LightOnOCR-2 | 1B | E2E | ODB v1.0 (Table 6), olmOCR-Bench |
| 2601.20430 | Youtu-Parsing | 2.5B | 2-stage in one model | ODB v1.5 (Table 3) |
| 2601.20552 (snowball) | DeepSeek-OCR 2 | 3B-A0.5B | E2E | ODB v1.5 91.09 |
| 2601.21639 | OCRVerse | 4B | E2E | ODB v1.5 89.23 |
| 2601.21957 | PaddleOCR-VL-1.5 | 0.9B | 2-stage | ODB v1.5, Real5 |
| 2602.05384 | Dolphin-v2 | 3B | 2-stage in one model | ODB v1.5 89.78 (Table IV) |
| 2603.01840 | FireRed-OCR | 2B | E2E | ODB v1.5 92.94 |
| 2603.10910 | GLM-OCR | 0.9B + PP-DocLayoutV3 | 2-stage | ODB v1.5 |
| 2603.13398 | Qianfan-OCR | "4B" (Qwen3-4B LLM; HunyuanOCR-1.5 lists 4.7B) | E2E | ODB v1.5 93.12 |
| 2603.23885 | DocHumming | 1B | E2E | ODB 93.75, Wild-OmniDocBench 87.03 |
| 2603.24326 | PaddleOCR-VL (coarse-to-fine report) | 0.9B | 2-stage | ODB v1.5 |
| 2603.27365 | Falcon OCR (in Falcon Perception) | 300M | E2E | ODB 88.64 |
| 2604.04771 | MinerU2.5-Pro | 1.2B | 2-stage in one model | ODB v1.6 95.69 |
| 2605.27978 | ABot-OCR | 2B | E2E | ODB v1.5 92.81, v1.6 93.30 |
| 2606.03264 | PaddleOCR-VL-1.6 | 0.9B | 2-stage | ODB v1.6 96.33 |
| 2606.23050 | Unlimited-OCR | 3B-A0.5B | E2E, multi-page | ODB v1.5 93.23, v1.6 93.92 |
| 2607.04884 | HunyuanOCR-1.5 | 1B | E2E | ODB v1.6 94.74 |
| 2607.07836 | Infinity-Parser2-Flash | 2B | E2E | ODB v1.6 91.98 (the Pro variant is 35B-A3B, excluded) |
| 2607.11562 | MonkeyOCRv2-Parsing | 0.6-0.7B | 2-stage in one model | MDPBench 83.3, ODB v1.6 91.57 |
| 2607.13639 | OvisOCR2 | 0.8B | E2E | ODB v1.6 |
| 2607.18839 | HPD-Parsing | 1B | E2E (parallel) | ODB v1.6 94.91 |
| 2608.06146 | PaDoc | 2.1B | E2E (parallel) | ODB v1.6 94.24 |
| 2608.12898 | TeleOCR | 1.2B | 2-stage | ODB v1.6 96.87 |
| 2608.22842 | FinixDoc-VL | 4B | core parser of an agentic system (borderline for i) | ODB v1.5 87.40 |
| 2609.03181 | Jina-OCR-v1 | 3B/570M | E2E | ODB v1.6 91.14 |
| 2609.20423 | WeVisDoc | 2B/4B | E2E | ODB v1.6, PureDocBench |
| 2609.36136 | Xiaomi-OCR-0 | 0.8B (+ PP-DocLayoutV3) | 2-stage | ODB v1.6 96.83 |
| 2609.37712 | PolyOCR-Venus | PolyOCR-2B (2.7B in the MDPBench table) | E2E | ODB v1.6 88.12; MDPBench 87.0 |
| 2610.33066 | OvisOCR3 | 0.8B | E2E | ODB v1.6 96.74 |
| 2610.39308 | Unlimited-OCR 2 | 3B-A0.5B | E2E | ODB v1.6 94.02 |
| 2611.27494 | Typhoon OCR 2 | 2B / 0.8B | E2E | ODB v1.6 90.97 (2B); Thai MDPBench |
| 2611.32617 | VenusOCR2.0 | 1B + PP-DocLayoutV3 | 2-stage | ODB v1.6 96.45 |

**Implications for the paper.**
1. The criteria as written in Sec. 1 admit 38 distinct systems, against 13 in the current core set. The core set
   is therefore a **selection** from the criteria-eligible set. The paper should state the extra selection
   rule, for example "the highest reported v1.6 score per developer", "reports from mid-2025 onward", or "systems with
   robustness-benchmark scores", or else say that Table 1 is representative rather than complete. Recent
   high scorers missing from the core set include VenusOCR2.0 (v1.6 96.45), HPD-Parsing
   (94.91), HunyuanOCR-1.5 (94.74), PaDoc (94.24), Unlimited-OCR 2 (94.02), Qianfan-OCR,
   ABot-OCR, FireRed-OCR and MonkeyOCRv2. MonkeyOCRv2 posts strong robustness scores (MDPBench 83.3, Real5 89.22).
2. **Search-recall caveat (report it honestly).** arXiv tokenizes "HunyuanOCR", "MonkeyOCR" and
   "olmOCR" as single tokens, so `ti:OCR` does not match them. Leading wildcards (`*OCR`) return 0 results.
   This is why HunyuanOCR, MonkeyOCR and DeepSeek-OCR 2 were found only by snowballing. A suggested
   sentence: "Five further reports were identified by backward snowballing from the comparison tables
   of included reports; three met the criteria."
3. **RankShift (arXiv:2611.10679v1, 7 Nov 2026)**, retrieved by Q1/Q2/Q4/Q5, is a controlled study of
   OmniDocBench **ranking instability** (16 models, 3 dataset configurations, 6 matching strategies,
   3 metrics; mean Kendall's tau of about 0.33 between JSON-scored and Markdown-scored rankings under one
   setting). It overlaps the "rankings invert" claim in Sec. 5 and should be cited and positioned. BibTeX is in new_refs.bib.
   Other recent evaluation work found by the search: ParseBench-2 (2611.17400), MORE (2607.02956;
   149 languages; used by HunyuanOCR-1.5 Table 10), Dr. DocBench (2606.01393), DOCR-Inspector (2512.10619).

---------------------------------------------------------------------------------------------------

## Task 2. Systems the reviewer said are missing, plus precursors

Notation: ODB = OmniDocBench. "Own" = self-reported. "Leaderboard via X" = a number from the official
OmniDocBench/benchmark leaderboard, as quoted in report X.

### HunyuanOCR, arXiv:2511.19575 **v2** (v1 24 Nov 2025; v2 11 Dec 2025). https://arxiv.org/abs/2511.19575
* Params: **1B** in total: a 0.4B native-resolution ViT (Hunyuan-ViT, built on SigLIP-v2-400M) plus a 0.5B Hunyuan LLM with an MLP adapter (Sec. 3).
* Design: **end-to-end** single VLM. Tasks: spotting, parsing, IE, VQA, translation.
* Post-training: four-stage pre-training (about 200M samples), then **online RL with GRPO** using task-specific rewards (Sec. 5.2, App. C). RL raised its OmniDocBench score from 92.5 to 94.1 (App. C).
* Labels: open-source data, large-scale **synthetic** data (SynthDog extension, 130+ languages) and **human-annotated real data** in the annealing stage; LLM-based judging filters RL data.
* Grounded output: **yes for text spotting** (coordinates via a fixed prompt); the parsing output is Markdown.
* Multi-page: **no**. Multi-page documents are listed as future work (Conclusion).
* Scores:
  * ODB (v1.5 numbers, Table 4): **94.10** overall, own. Table 4 does not name the version, but its baselines (MinerU2.5 90.67, PaddleOCR-VL 92.86) equal their v1.5 values, and App. Table 10 uses "OmniDocBench1.5".
  * Wild-OmniDocBench (own "Wild" variant, Table 4): **85.21**, own.
  * ODB v1.6: **89.95**, leaderboard via Unlimited-OCR Table 1 and MonkeyOCRv2 Table 7, versus **92.03**, HunyuanOCR-1.5 Table 12 (same team). **The two differ by 2.1 points.**
  * MDPBench: **68.3**, MDPBench paper Table 2; also MonkeyOCRv2 Table 6.
  * PureDocBench: **60.56** (Clean 65.61 / Digital 61.49 / Real 54.58), PureDocBench v2 Table 2.
  * Real5: not listed in the Real5 paper's Table 1 (**not found**).
* Successor: **HunyuanOCR-1.5**, arXiv:2607.04884 **v3** (17 Sep 2026), 1B: ODB v1.6 **94.74** (own Table 12), MDPBench 76.8 (leaderboard via OvisOCR3 Table 6), PureDocBench 67.58 (PureDocBench v2 Table 2), Real5 88.53 (own measurement marked † in OvisOCR3 Table 5).

### DeepSeek-OCR, arXiv:2510.18234 **v1** (21 Oct 2025). https://arxiv.org/abs/2510.18234
* Params: DeepEncoder of about **380M** (80M SAM-base + 300M CLIP-large) plus a **DeepSeek3B-MoE** decoder with about 570M active parameters (Sec. 3). Total about 3.4B; MonkeyOCRv2 Table 6 lists it as 3.4B.
* Design: **end-to-end**, with optical context compression (64 to 1,853 vision tokens per page depending on mode).
* Post-training: two-stage training (DeepEncoder first, then the full model); a Gundam-master variant is continued for 6M samples. **No RL reported.**
* Labels: 30M PDF pages. "Coarse" labels come from fitz text extraction; "fine" labels (2M pages each for zh/en) come from **model pseudo-labels** of PP-DocLayout + MinerU + GOT-OCR2.0. Scene text is labelled with PaddleOCR (Sec. 3.4).
* Grounded output: **yes, optional**. The fine annotations interleave coordinates and labels with text, and boxes are toggled by prompt.
* Multi-page: no.
* Scores:
  * Own report: ODB (v1.0) **edit distances only** (Table 3; Gundam: overall edit 0.127 EN / 0.269 ZH). **No v1.5/v1.6 overall in its own report.**
  * ODB v1.5: **87.01**, leaderboard via MonkeyOCR v2 Table 12, HunyuanOCR Table 4 and Unlimited-OCR Table 1; **87.36** for "9-crops", DeepSeek's own re-run in the DeepSeek-OCR 2 report, Table 1.
  * ODB v1.6: **not found** in any consolidation; DeepSeek-OCR 2 is 90.25.
  * Real5: **73.99**, Real5 paper Table 1.
  * PureDocBench: **46.98**, PureDocBench v2 Table 2.
  * MDPBench: **51.8**, MDPBench Table 2.
* Note: Unlimited-OCR and Jina-OCR-v1 both start from DeepSeek-OCR.

### ABot-OCR, arXiv:2605.27978 **v1** (27 May 2026). https://arxiv.org/abs/2605.27978
* Params: **2B**; backbone **Qwen3-VL-2B-Instruct** (Sec. 3).
* Design: **end-to-end** page-to-Markdown model. Stage 1 trains modular sub-tasks (spotting, formula, table, layout analysis); Stage 2 unifies them end-to-end.
* Post-training: SFT (Stages 1-2), then **structure-constrained RL with GDPO** (decoupled group-normalised policy optimisation, a GRPO variant; Sec. 3.3).
* Labels: data engine with "Hierarchical-Consistency Annotation Verification" (a hybrid pipeline + VLM verifier with six-dimensional scoring) and **web-scale pseudo-labeling** by modular expert pipelines, gated by the same score (Sec. 2). This is consensus/verification-filtered pseudo-labeling.
* Grounded output: the layout-analysis and spotting sub-tasks output boxes. Whether the end-to-end Markdown output carries boxes is **not stated (UNVERIFIED)**.
* Multi-page: not reported.
* Scores:
  * ODB v1.5: **92.81**, own Table 2.
  * ODB v1.6: **93.30**, own Table 3; also 93.30 in HunyuanOCR-1.5 Table 12, with TEDS 88.69 against 88.83 in its own table.
  * PureDocBench: **70.37** (76.92 / 72.43 / 61.77), PureDocBench v2 Table 2.
  * Real5 / MDPBench: **not found**.

### dots.ocr, arXiv:2512.02498 **v4** (v1 2 Dec 2025; v4 17 Dec 2025). https://arxiv.org/abs/2512.02498
(The model itself was released in July 2025; PureDocBench lists it as "2025-07".)
* Params: **1.2B vision encoder trained from scratch + 1.7B decoder** (from Qwen2.5-1.5B with tied embeddings), about 3B in total (Sec. 3, 4.1).
* Design: **end-to-end** single VLM that jointly emits layout boxes, categories, text and reading order.
* Post-training: **SFT** on about 300k samples after pre-training. **No RL.**
* Labels: **teacher-student distillation**. Qwen2.5-VL-72B generates multilingual seed data and Qwen2.5-VL-7B is distilled as the scalable synthesizer; a human-in-the-loop correction stage uses a Qwen2.5-VL-7B "oracle" audit plus human annotators (about 15k samples) (Sec. 3.2).
* Grounded output: **yes** (boxes + categories).
* Multi-page: no.
* Scores:
  * Own: ODB (v1.0) OverallEdit **0.125 EN / 0.160 ZH** (Table 1). The abstract quotes 87.5 (EN) / 84.0 (CH).
  * ODB v1.5: **88.41**, leaderboard via MonkeyOCR v2 Table 12, HunyuanOCR Table 4 and Unlimited-OCR Table 1.
  * ODB v1.6: **90.77**, leaderboard via OvisOCR3 Table 3, HunyuanOCR-1.5 Table 12 and MonkeyOCRv2 Table 7.
  * Real5: **86.38**, Real5 paper Table 1 and OvisOCR3 Table 5.
  * PureDocBench: **64.55** (72.01 / 65.95 / 55.68), PureDocBench v2 Table 2.
  * MDPBench: **76.5**, MDPBench Table 2.
  * XDocParse: own benchmark.
* Successor: **dots.mocr** ("Multimodal OCR", 2603.13032 v2, 3B): no ODB overall in its own report; MDPBench 80.5 and PureDocBench 70.39 via the leaderboards (OvisOCR3 Tables 4 and 6).

### MonkeyOCR family
* **MonkeyOCR**, arXiv:2506.05218 **v2** (v1 5 Jun 2025; v2 7 Feb 2026). https://arxiv.org/abs/2506.05218
  * Design: **SRR 3-module pipeline**: a DETR-based structure detector, a **3B LMM recognizer** initialised from Qwen2.5-VL-3B, and a block-level relation-prediction transformer.
  * Params: 3B recognizer. A contiguous-parameter-degradation (CPD) pruning produces 0.6-1.2B variants. **Detector and relation-model sizes are not stated (UNVERIFIED).** MonkeyOCRv2 Table 6 gives MonkeyOCR-pro-3B as 3.7B (0.7B ViT + 3B LLM).
  * Post-training: SFT only.
  * Labels: MonkeyDoc, 4.5M instances. Layout labels come from open human-annotated datasets plus tool pre-annotation with rule correction. Recognition labels are **distilled** from Qwen2.5-VL-72B and Gemini 2.5 Pro, with manual checks (App. A.4).
  * Grounded: yes (detector boxes). Multi-page: no.
  * Scores: ODB v1.5 **91.02** for "MonkeyOCR-3B", own arXiv v2 App. C Table 12. The OmniDocBench repo values quoted elsewhere are **87.13** (MonkeyOCR-3B), **88.85** (pro-3B) and **86.96** (pro-1.2B), in the MonkeyOCR v1.5 report Table 2, DeepSeek-OCR 2 Table 1 and Dolphin-v2 Table IV. **The 91.02 and 87.13 for "MonkeyOCR-3B" disagree; the v2 revision probably evaluates a newer checkpoint (UNVERIFIED).** ODB v1.6 pro-3B **88.57**, leaderboard via MonkeyOCRv2 Table 7. Real5 pro-3B **79.49**, Real5 paper Table 1. PureDocBench pro-3B **55.37**, pro-1.2B **53.54**, PureDocBench Table 2. MDPBench pro-3B **52.2**, MDPBench Table 2.
* **MonkeyOCR v1.5**, arXiv:2511.10390 **v2** (16 Nov 2025). https://arxiv.org/abs/2511.10390
  * Design: **2-stage**. A VLM jointly predicts layout and reading order, then VLM recognition runs on crops in parallel.
  * Params: **not stated in the report** (UNVERIFIED).
  * Post-training: SFT, then **GRPO** with a learned visual-consistency reward model (render-and-compare) on unlabeled tables.
  * Cross-page / cross-column table merging: rule-based header matching plus a BERT classifier, so the **multi-page capability is post-hoc**.
  * Grounded: yes (layout boxes).
  * Scores: ODB v1.5 **93.01**, own Table 2. MDPBench **65.0**, MDPBench Table 2.
* **MonkeyOCRv2**, arXiv:2607.11562 **v1** (13 Jul 2026). https://arxiv.org/abs/2607.11562
  * Design: a visual-text foundation **encoder** (28M-0.1B) used frozen with Qwen3-0.6B as **MonkeyOCRv2-S/B-Parsing (0.6/0.7B)**. One model first predicts boxes and reading order, then recognizes crops: 2-stage within one model.
  * Post-training: SFT only, with the encoder frozen.
  * Labels: MonkeyDoc v2, 8M pages / 105M elements; 46% synthetic; the rest auto-labelled by an expert toolchain.
  * Scores: MDPBench **83.3** (own Table 6). ODB v1.6 **91.57** (own Table 7). Real5 **89.22** and PureDocBench **64.91** (leaderboard via OvisOCR3 Tables 4-5).
* "MonkeyOCR-pro": GitHub/HF checkpoints (pro-1.2B, pro-3B). There is no separate arXiv report; the HF card says pro-1.2B is "about 36% faster with about 1.6% drop" versus pro-3B (web search summary of the HF card; **UNVERIFIED** at source).

### Dolphin family
* **Dolphin**, arXiv:2505.14059 **v1** (20 May 2025); ACL 2025 Findings (already in references.bib as `feng-etal-2025-dolphin`).
  * Params: **322M** (Swin encoder + mBART decoder).
  * Design: "analyze-then-parse". One model first produces layout in reading order, then parses elements in parallel using heterogeneous anchor prompts: **2-stage in a single model**.
  * Post-training: SFT. Labels: 30M+ samples, mostly **synthetic/rendered** (HTML, LaTeX, Markdown) plus annotated mixed documents.
  * Grounded: yes (layout boxes). Multi-page: no.
  * Scores: its own report has **no OmniDocBench** results (Fox-Page, Dolphin-Page). ODB v1.5 **74.67**, leaderboard via Dolphin-v2 Table IV and DeepSeek-OCR 2 Table 1. Dolphin-1.5 (0.3B) scores **85.06** (Dolphin-v2 Table IV) or 83.21 (DeepSeek-OCR 2 Table 1); **the two values disagree**.
* **Dolphin-v2**, arXiv:2602.05384 **v1** (5 Feb 2026). https://arxiv.org/abs/2602.05384
  * Params: **3B**; Qwen2.5-VL-3B with a frozen NaViT encoder.
  * Design: 2-stage in one model. Stage 1 does document-type classification (photographed vs digital) plus layout with 21 categories and absolute-pixel boxes. Stage 2 parses digital pages element-wise and photographed pages **holistically**.
  * Post-training: SFT. **No RL stage described.**
  * Labels: original Dolphin data plus synthetic photographed (200K, Blender), code and catalog images.
  * Grounded: yes (layout). Multi-page: no.
  * Scores: ODB v1.5 **89.78** (own Table IV). **The text and abstract say 89.45 / "+14.78"; internal inconsistency.** ODB v1.6 **89.50**, leaderboard via OvisOCR3 Table 3. PureDocBench **57.02** (65.90 / 60.24 / 44.92), PureDocBench Table 2. Real5 / MDPBench: not found. RealDoc-160 and DocPTBench: own.

### Summary table (overall scores; source in parentheses)

| System | arXiv (latest v) | Params | Design | Post-train | ODB v1.5 | ODB v1.6 | Real5 | PureDoc | MDPBench |
|---|---|---|---|---|---|---|---|---|---|
| HunyuanOCR | 2511.19575v2 | 1B | E2E | GRPO | 94.10 (own T4) | 89.95 (LB via UOCR T1) / 92.03 (HY-1.5 T12) | - | 60.56 (PDB T2) | 68.3 (MDP T2) |
| DeepSeek-OCR | 2510.18234v1 | 3B-MoE + 0.38B | E2E | none | 87.01 (LB) / 87.36 (DSO2 T1) | - | 73.99 (R5 T1) | 46.98 (PDB T2) | 51.8 (MDP T2) |
| ABot-OCR | 2605.27978v1 | 2B | E2E | SFT + GDPO | 92.81 (own T2) | 93.30 (own T3) | - | 70.37 (PDB T2) | - |
| dots.ocr | 2512.02498v4 | ~2.9B | E2E | SFT | 88.41 (LB) | 90.77 (LB via OvisOCR3 T3) | 86.38 (R5 T1) | 64.55 (PDB T2) | 76.5 (MDP T2) |
| MonkeyOCR-pro-3B | 2506.05218v2 | 3.7B | 2-stage+relation | SFT | 88.85 (LB) | 88.57 (LB via MOv2 T7) | 79.49 (R5 T1) | 55.37 (PDB T2) | 52.2 (MDP T2) |
| MonkeyOCR v1.5 | 2511.10390v2 | n/s | 2-stage | SFT + GRPO | 93.01 (own T2) | - | - | - | 65.0 (MDP T2) |
| MonkeyOCRv2-B-Parsing | 2607.11562v1 | 0.7B | 2-stage (1 model) | SFT | - | 91.57 (own T7) | 89.22 (LB via OvisOCR3 T5) | 64.91 (PDB T2) | 83.3 (own T6) |
| Dolphin | 2505.14059v1 | 0.32B | 2-stage (1 model) | SFT | 74.67 (LB) | - | - | - | - |
| Dolphin-v2 | 2602.05384v1 | 3B | 2-stage (1 model) | SFT | 89.78 (own T-IV; text 89.45) | 89.50 (LB via OvisOCR3 T3) | - | 57.02 (PDB T2) | - |

LB = official leaderboard number as quoted. PDB = PureDocBench arXiv:2605.07492v2. R5 = Real5-OmniDocBench
arXiv:2603.04205v2. MDP = MDPBench arXiv:2603.28130v1. UOCR = Unlimited-OCR. DSO2 = DeepSeek-OCR 2. HY-1.5 = HunyuanOCR-1.5.

### Discrepancies between sources that affect numbers already in main.tex (please check)
* **PaddleOCR-VL-1.6 on PureDocBench.** main.tex uses 65.44, which OvisOCR3 Table 4 marks with † (measured by the OvisOCR3 authors). The PureDocBench paper v2 Table 2 gives **59.33** (64.46 / 59.29 / 54.24). The 4.6-point "PaddleOCR-VL-1.6 behind MinerU2.5-Pro" claim in Sec. 5 grows to 10.7 points if the benchmark authors' own value is used.
* **PaddleOCR-VL-1.6 on MDPBench.** main.tex and OvisOCR3 Table 6 (leaderboard) give **78.9**. MonkeyOCRv2 Table 6 gives **75.0** for PaddleOCR-VL-1.6 and 78.3 for PaddleOCR-VL-1.5. One of the two tables likely swaps or mislabels versions (UNVERIFIED which).
* **TeleOCR Real5.** main.tex shows "---", but survey 2611.04874 Table VII (leaderboard, Oct 2026) lists TeleOCR at **90.72**. TeleOCR's own report does not mention Real5. TeleOCR's Wild-OmniDocBench is 88.53, per the Xiaomi-OCR-0 report Sec. 4.2.2.
* Survey 2611.04874 Table VI gives leaderboard v1.6 values that differ slightly from self-reports: OvisOCR2 96.47 (vs 96.58), TeleOCR 96.91 (vs 96.87), Unlimited-OCR 94.00 (vs 93.92), MinerU2.5-Pro-2605 95.72.
* Qianfan-OCR is "4B" in its own report but **4.7B** in HunyuanOCR-1.5 Table 12. This matters for the ≤4B criterion.

---------------------------------------------------------------------------------------------------

## Task 3. Requested references (BibTeX in `scratchpad/new_refs.bib`)

| Item | Verified ID / venue | Latest arXiv version |
|---|---|---|
| OCR survey (Li et al.) | arXiv:2611.04874, cs.CV | **v1, 3 Nov 2026** |
| LMDX (Perot et al.) | Findings of ACL 2024, pp. 15140-15168, doi 10.18653/v1/2024.findings-acl.899 | arXiv:2309.10952 v2 (21 Jun 2024) |
| VRDU (Wang et al.) | KDD '23, pp. 5184-5193, doi 10.1145/3580305.3599929 | arXiv:2211.15421 v3 (16 Sep 2023) |
| ExStrucTiny (Sibue et al.) | EACL 2026 (long), pp. 5669-5688, doi 10.18653/v1/2026.eacl-long.265 | arXiv:2602.12203 v1 (12 Feb 2026) |
| CDM (Wang et al.) | CVPR 2025, pp. 19681-19690 | arXiv:2409.03643 v2 (24 Mar 2025). The CVF author list includes **Botian Shi**, who is absent from the arXiv list. |
| PaddleOCR-VL (Cui et al.) | arXiv only | arXiv:2510.14528 **v4** (25 Nov 2025; v1 16 Oct 2025) |
| OCRBench v2 (Fu et al.) | NeurIPS 2025 Datasets & Benchmarks, doi 10.52202/085713-3253 | arXiv:2501.00321 v2 (5 Jun 2025) |
| Wild-OmniDocBench | introduced in Li et al., "Towards Real-World Document Parsing via Realistic Scene Synthesis and Document-Aware Training", arXiv:2603.23885 | **v3** (18 Apr 2026) |
| CrossTabBench | no standalone paper; in-house benchmark in the OvisOCR3 report (arXiv:2610.33066 v1), Sec. 4.5 | cite `ovisocr3` |

**Survey arXiv:2611.04874 (positioning).** Li et al. survey OCR across eras, from scene-text detection and recognition
to full-page document transcription. They define OCR as faithful, visually verifiable transcription and organise current
systems into five families: modular toolkits, specialized document VLMs, hybrid workflows, general-purpose VLMs and
commercial services. The survey also compiles leaderboard snapshots (OmniDocBench v1.6 in Table VI and
Real5-OmniDocBench in Table VII, as of Oct 2026) and discusses hallucination, grounding and inference cost. It does not
re-evaluate models under a common protocol, report confidence intervals, analyse cross-benchmark rank changes,
or follow parsing into record-level extraction or calibration: "re-evaluat" has 0 hits and "calibrat" has 0 hits. Those are
our differentiators. Because it overlaps our Tables 2-3 in using the leaderboard numbers, it should be cited in "Relation to earlier surveys".

**One-line descriptions and which core-set reports use them.**
* **OCRBench v2.** A bilingual text-centric LMM benchmark: 10,000 human-verified QA pairs over 31 scenarios (8 English and 5 Chinese task categories), including text localization, key information extraction and reasoning. Used by **OvisOCR3** (full benchmark, Tables 7 and 9, plus the KIE subset in Table 10) and **MinerU2.5** (a document/table-filtered subset for table recognition, Table 10). No other core-set report mentions it.
* **Wild-OmniDocBench.** The full OmniDocBench re-captured physically: printed, folded or deformed, photographed under varied lighting, and re-shot from screens to induce moiré. It is scored with the OmniDocBench protocol. Introduced in arXiv:2603.23885 (DocHumming paper, Sec. 5); HunyuanOCR (2511.19575, Table 4) reports an earlier in-house "Wild" variant from the same team. Used by **TeleOCR** (88.53, per Xiaomi-OCR-0) and **Xiaomi-OCR-0** (87.94, Sec. 4.2.2).
* **CrossTabBench.** An in-house OvisOCR3 benchmark of **890 consecutive-page pairs** (1,780 images; 491 requiring table reconstruction, 399 requiring no merge) from multilingual documents, covering vertical continuations and horizontal stitching. Metrics are **Relation F1** (continuation detection at the page-pair level) and **Reconstruction TEDS** (normalised over all 491 reference tables). Used **only by OvisOCR3**.

---------------------------------------------------------------------------------------------------

## Task 4. Latest arXiv versions of entries already in references.bib (checked 2026-12-02)

| Key | arXiv | Latest | Date of latest | v1 date |
|---|---|---|---|---|
| luo2025agent | 2503.21460 | v1 | 27 Mar 2025 | same |
| tran2025multiagent | 2501.06322 | v1 | 10 Jan 2025 | same |
| glmocr | 2603.10910 | v2 | 16 Mar 2026 | 11 Mar 2026 |
| gotocr | 2409.01704 | v1 | 3 Sep 2024 | same |
| qwen25vl | 2502.13923 | v1 | 19 Feb 2025 | same |
| paddleocr | 2206.03001 | v2 | 14 Jun 2022 | 7 Jun 2022 |
| paragraph2graph | 2304.11810 | v1 | 24 Apr 2023 | same |
| unlimitedocr | 2606.23050 | v1 | 22 Jun 2026 | same |
| mineru25 | 2509.22186 | v2 | 29 Sep 2025 | 26 Sep 2025 |
| mineru25pro | 2604.04771 | v2 | 9 Apr 2026 | 6 Apr 2026 |
| paddleocrvl | 2510.14528 | v4 | 25 Nov 2025 | 16 Oct 2025 |
| deepseekocr | 2510.18234 | v1 | 21 Oct 2025 | same |
| deepseekocr2 | 2601.20552 | v1 | 28 Jan 2026 | same |
| lightonocr | 2601.14251 | v2 | 30 Jun 2026 | 20 Jan 2026 |
| ovisocr2 | 2607.13639 | v1 | 15 Jul 2026 | same |
| qwen2vl | 2409.12191 | v2 | 3 Oct 2024 | 18 Sep 2024 |
| paddleocrvl15 | 2601.21957 | v2 | 3 Apr 2026 | 29 Jan 2026 |
| paddleocrvl16 | 2606.03264 | v1 | 2 Jun 2026 | same |
| teleocr | 2608.12898 | v3 | 10 Sep 2026 | 13 Aug 2026 |
| wevisdoc | 2609.20423 | v1 | 17 Sep 2026 | same |
| xiaomiocr0 | 2609.36136 | v1 | 28 Sep 2026 | same |
| ovisocr3 | 2610.33066 | v1 | 20 Oct 2026 | same |
| puredocbench | 2605.07492 | v2 | 27 Sep 2026 | 8 May 2026 |
| real5omnidocbench | 2603.04205 | v2 | 22 Jun 2026 | 4 Mar 2026 |
| mdpbench | 2603.28130 | v1 | 30 Mar 2026 | same |
| parsebench | 2604.08538 | v3 | 13 Apr 2026 | 9 Apr 2026 |
| confbench | 2608.01792 | v1 | 3 Aug 2026 | same |
| olmocr | 2502.18443 | v3 | 2 Jul 2025 | 25 Feb 2025 |
| subramani2020survey | 2011.13534 | v2 | 4 Feb 2021 | 27 Nov 2020 |
| cui2021documentai | 2111.08609 | v1 | 16 Nov 2021 | same |
| ding2025vrdsurvey | 2408.01287 | v2 | 20 Jun 2025 | 2 Aug 2024 |
| **zhang2024docparsing** | 2410.21169 | **v5** | **4 Apr 2026** | 28 Oct 2024 |
| mineru | 2409.18839 | v1 | 27 Sep 2024 | same |
| docling | 2408.09869 | v5 | 9 Dec 2024 | 19 Aug 2024 |
| dotsocr | 2512.02498 | v4 | 17 Dec 2025 | 2 Dec 2025 |
| monkeyocr | 2506.05218 | v2 | 7 Feb 2026 | 5 Jun 2025 |
| kosmos25 | 2309.11419 | v2 | 21 Aug 2024 | 20 Sep 2023 |
| docowl | 2307.02499 | v1 | 4 Jul 2023 | same |
| selfrefine | 2303.17651 | v2 | 25 May 2023 | 30 Mar 2023 |
| reflexion | 2303.11366 | v4 | 10 Oct 2023 | 20 Mar 2023 |
| wang2025docintel | 2510.13366 | v1 | 15 Oct 2025 | same |
| hunyuanocr (placeholder, no id) | **2511.19575** | v2 | 11 Dec 2025 | 24 Nov 2025 (replacement entry in new_refs.bib) |

Entries in references.bib with no arXiv id (venue papers: ding2026mllmvrdu, mpdocbench, unikiebench, vml_graph, the ACL
Anthology entries, and others) were not version-checked.

**Zhang et al. (zhang2024docparsing).** There are five versions: v1 28 Oct 2024, v2 29 Oct 2024, v3 6 Nov 2024,
v4 16 Apr 2025, and **v5 4 Apr 2026** (2,426 KB). The title is unchanged. v5 is set in an ACM JACM template with a
placeholder DOI, so it may be under review at an ACM journal (UNVERIFIED). The revised abstract keeps the
pipeline-versus-unified-VLM taxonomy. The v5 full text now covers PaddleOCR-VL and v1.5, MinerU2.5, dots.ocr,
DeepSeek-OCR and MonkeyOCR, and lists Real5-OmniDocBench in its benchmark table. It does **not** compare models across
robustness benchmarks. Suggestion: cite as "Zhang et al. 2024 (rev. 2026)" with eprint 2410.21169v5, and do not describe
it as limited to pre-2025 systems.

---------------------------------------------------------------------------------------------------

## Task 5. Unlimited-OCR base model

Unlimited-OCR "adopts DeepSeek OCR as its baseline": it keeps DeepSeek-OCR's DeepEncoder (SAM-ViT cascaded with
CLIP-ViT, 16x token compression) and its DeepSeek MoE decoder (3B total, about 500M active), with every decoder attention layer replaced
by R-SWA. Training continues **from the DeepSeek-OCR checkpoint** for 4,000 steps on about 2M PDF samples, with the
DeepEncoder frozen and only the LLM trained (arXiv:2606.23050v1, Sec. 3.2 "Architecture", 3.3 "DeepEncoder"
and 4.2 "Implementation Details"). DeepSeek-OCR itself initialises its encoder from SAM-base and CLIP-large and its
decoder from DeepSeek3B-MoE (arXiv:2510.18234v1, Sec. 3).

Suggested sentence: "Unlimited-OCR is continued from the DeepSeek-OCR checkpoint, keeping its SAM/CLIP-based DeepEncoder
frozen and replacing all attention in the 3B mixture-of-experts decoder with R-SWA~\cite{unlimitedocr}."

Follow-up: **Unlimited-OCR 2**, arXiv:2610.39308 **v2** (30 Oct 2026), also 3B-A0.5B, scores ODB v1.6 94.02 (own Table 3).

---------------------------------------------------------------------------------------------------

## Task 6. OvisOCR3: KIE and cross-page table reconstruction (arXiv:2610.33066v1, 20 Oct 2026)

### KIE: Sec. 4.3, **Table 10** ("Performance comparison on KIE benchmarks")
* Benchmarks: the **OCRBench** KIE subset (200 samples; % correct under OCRBench answer matching), the **OCRBench v2** KIE subset
  (400 EN + 400 ZH; key-value agreement after normalisation; EN/ZH averaged), **CC-OCR** KIE (2,008 samples; normalised
  tree-edit-distance accuracy over JSON, mean of 6 subsets; schema-based prompts) and the **in-house KIE Bench** (644 images;
  per-field character similarity 1 - Levenshtein/max-length, averaged per category then across categories). Specified-field prompts are
  used except on CC-OCR. Empty or truncated outputs are counted.

| Model | OCRBench KIE | OCRBench v2 KIE | CC-OCR KIE | In-house KIE Bench |
|---|---:|---:|---:|---:|
| Qwen3.5-OCR | 78.50 | 72.90 | 88.43 | 59.90 |
| GLM-OCR | 79.00 | 74.22 | 68.36 | 75.25 |
| HunyuanOCR-1.5 | 81.00 | 68.63 | 66.08 | 75.96 |
| Xiaomi-OCR-0 | 76.50 | 74.66 | 79.53 | 75.68 |
| **OvisOCR3** | **90.50** | **83.01** | **88.69** | **77.73** |

The text adds that OvisOCR3 leads the strongest baseline by +9.50 (OCRBench) and +8.35 (OCRBench v2), +0.26 over
Qwen3.5-OCR on CC-OCR, and +1.77 over HunyuanOCR-1.5 on the in-house bench. Overall OCRBench / OCRBench v2 results are in
Table 7 (OCRBench 88.8; OCRBench v2 EN 65.9, ZH 61.3).

### Cross-page table reconstruction: Sec. 4.5, **Table 12**
* Procedure (Sec. 2.5, Fig. 2): each page is parsed to Markdown with HTML tables. The **same model** then takes two adjacent
  page images plus their parses and outputs a JSON list of {source_pages, html}. Longer documents are handled recursively.
* **CrossTabBench** (in-house): Relation F1 (P/R) over 890 page pairs and Reconstruction TEDS over 491 reference tables.
  **MPDocBench-Parse**: truncated-table TEDS under the benchmark's protocol, with no continuation gate.

| Model | CrossTabBench Relation F1 (P/R) | CrossTabBench Recon. TEDS | MPDocBench-Parse Truncated-Table TEDS |
|---|---|---:|---:|
| PaddleOCR-VL-1.6 | 42.61 (90.13/27.90) | 24.24 | 83.39 |
| Logics-Parsing-V3 | 44.55 (90.63/29.53) | 26.10 | 88.05 |
| MinerU2.5-Pro | 59.14 (93.81/43.18) | 41.02 | 91.44 |
| MinerU2.5-Pro + MinerU-PoPo | 54.76 (97.40/38.09) | 36.42 | 91.87 |
| Qwen3.8-Max | 94.47 (90.19/99.19) | **91.71** | 89.57 |
| **OvisOCR3** | **97.07 (96.20/97.96)** | 89.66 | **92.04** |

Note for the paper: OvisOCR3 does **not** top Reconstruction TEDS. Qwen3.8-Max scores 91.71 against 89.66. The specialised
parsers' low Relation F1 comes from low recall (28-43%), not low precision. Sec. 7 "Integration" could say that OvisOCR3
reports cross-page relation F1 97.07 on its own in-house benchmark, so the result is not independently reproducible.
