# Taxonomy attributes for 20 compact document parsers (checked 2026-12-02)

## How this was verified (read first)

- From this machine, arxiv.org, huggingface.co, github.com and alphaxiv cannot be opened directly. WebFetch, curl and the web-fetch agent all return HTTP 503 from the corporate firewall.
- Every fact below therefore comes from **WebSearch result summaries that quote the named URL**. None of the PDFs, tables or model cards were read in full.
- About 70 searches were run. Four batches ran in parallel: I did TeleOCR, Xiaomi-OCR-0, OvisOCR3, OvisOCR2 and WeVisDoc myself, and three helper agents did the other three groups.
- Before citing any number or quoted phrase in the paper, re-check it against the PDF on a machine that can reach arXiv. Snippets usually drop table column headers.

**Conventions used below**

| Mark | Meaning |
|---|---|
| n.r. | A source indicates the report does not state it. |
| UNVERIFIED | No search result stated it. |
| (3p) | Third-party source only (another paper's comparison table, a leaderboard, a blog). |
| "Only vN seen" | The highest arXiv version number that appeared in any result URL. A later version may exist. |

**Pipeline codes**

| Code | Pipeline |
|---|---|
| 1M1P | one model, one pass (whole page to markup) |
| 1M2P | one model, two passes (the same VLM does layout, then region recognition) |
| D+R | a separate layout detector plus a VLM recognizer on regions |

## Compact table

| System | a. Primary source | b. Pipeline (main ODB setting) | c. Params (VLM / detector) | d. Label source | e. Post-training | f. Boxes in default output | g. Horizon | h. ODB v1.6 / v1.5 overall | i. Init / backbone |
|---|---|---|---|---|---|---|---|---|---|
| TeleOCR | arXiv 2608.12898, v3 seen (date UNVERIFIED) | 1M2P: the same model's layout prompt then content parsing ("decoupled VLM paradigm"); no external detector; crop and assembly code UNVERIFIED | ~1.2B (safetensors index 1.42B) / none | pseudo-labels by Multi-node Consensus Voting + synthetic distortion (2M) + image-to-image self-verification | staged training, then GRPO with verifiable rewards (stage 4) | yes (layout pass: boxes or polygons + category + rotation) | single page | 96.87 (README of OmniDocBench: 96.91) / v1.5 UNVERIFIED (Wild-ODB 88.53) | Qwen2.5-VL vision encoder + Qwen3-0.6B LM + MLP aligner trained from scratch |
| Xiaomi-OCR-0 | arXiv 2609.36136v1, 28 Sep 2026; only v1 seen | D+R for headline results (PP-DocLayoutV3 + crops). Also has a whole-page 1M1P mode (~95.19 on v1.6; column header unconfirmed) | 0.8B / PP-DocLayoutV3 ≈33.3M (HF card for PP-DocLayoutV3) | consensus/voting of expert OCR models; render-based verification UNVERIFIED; ~170M samples | Mix-RL: DAPO-style objective built on GRPO | via detector (pipeline) / VLM-emitted boxes UNVERIFIED | single page | 96.83 two-stage / v1.5 UNVERIFIED | Qwen3.5-0.8B(-Base) |
| OvisOCR3 | arXiv 2610.33066 (version UNVERIFIED), Oct 2026 | 1M1P per page | 0.8B / none | "real and synthetic data" + multi-teacher distillation (five 4B domain teachers); finer provenance UNVERIFIED | CPT → mid-training → multi-teacher on-policy distillation → mixed-task RL (GRPO) | optional: layout detection is a separate task; default parse is Markdown + HTML tables | per-page parse; separate cross-page table reconstruction task, same model | 96.74 / v1.5 UNVERIFIED | Qwen3.5-0.8B (teachers: Qwen3.5-4B) |
| OvisOCR2 | arXiv 2607.13639v1 (date UNVERIFIED, Jul 2026); only v1 seen | 1M1P | 0.8B / none | real-document annotations (filtered) + synthetic HTML-derived pages (3p); finer provenance UNVERIFIED | SFT → GRPO on a 4B branch → on-policy distillation into 0.8B → weighted model fusion | UNVERIFIED (3p: reading-order Markdown) | single page | 96.58 (OmniDocBench README: 96.47) / v1.5 UNVERIFIED | Qwen3.5-0.8B (teacher Qwen3.5-4B) |
| PaddleOCR-VL | arXiv 2510.14528, v4 seen (date UNVERIFIED) | D+R: PP-DocLayoutV2 (RT-DETR + pointer net for reading order) + VLM | 0.9B / PP-DocLayoutV2 params UNVERIFIED | combination: public + synthetic + pseudo-labels (PP-StructureV3 or ERNIE-4.5-VL, refined by large VLMs; differs across versions) | SFT only (2 stages; RL not mentioned) | yes (pipeline JSON block_bbox) | single page (inferred) | 94.18 (3p, PaddleOCR-VL-1.6 Table 2; column inferred) / 92.86 | NaViT encoder (from Keye-VL) + ERNIE-4.5-0.3B |
| PaddleOCR-VL-1.5 | arXiv 2601.21957v1; only v1 seen | D+R: PP-DocLayoutV3 + VLM | 0.9B / PP-DocLayoutV3 ≈33.3M | combination: PP-OCRv5 labels + IoU cross-filter + VLM refinement; distortion synthesis | SFT → RL (GRPO) | yes (block_bbox; plus a text-spotting task) | single page (inferred) | 94.93 (3p, 1.6 report; ABot: 94.87) / 94.50 | PaddleOCR-VL 0.9B architecture; checkpoint init UNVERIFIED |
| PaddleOCR-VL-1.6 | arXiv 2606.03264v1, 2 Jun 2026; only v1 seen | D+R: PP-DocLayoutV3 + VLM | 0.9B / PP-DocLayoutV3 ≈33.3M | multi-expert consensus pseudo-labels + render-guided refinement (judge) | CPT → SFT → GRPO | yes (block_bbox) | single page (inferred) | 96.33 (OmniDocBench README: 96.34) / UNVERIFIED | initialized from the PaddleOCR-VL-1.5 checkpoint |
| MinerU2.5 | arXiv 2509.22186v2, 29 Sep 2025 | 1M2P: layout on a 1036² thumbnail, then native-resolution crops | 1.2B / none | model pre-annotation + IMIC consistency mining + expert curation | SFT only (3 stages; RL not found) | yes (layout pass) | single page | 92.98 (3p, MinerU2.5-Pro) / 90.67 | NaViT encoder (675M) + Qwen2-0.5B (split from 3p) |
| MinerU2.5-Pro | arXiv 2604.04771v1, 9 Apr 2026; only v1 seen | 1M2P (architecture unchanged from MinerU2.5) | 1.2B / none | 3-model consensus pseudo-labels + render judge-and-refine + expert human annotation for hard cases; 65.5M | pre-train → hard-sample SFT → GRPO | yes (inherited) | single page | 95.69 (3p tables: 95.75) / UNVERIFIED | MinerU2.5 architecture |
| WeVisDoc | arXiv 2609.20423v1; only v1 seen (date UNVERIFIED, Sep 2026) | 1M1P (no detector, OCR engine or table parser) | 4B (and 2B) / none | ~40M records: public + internal + crawled web/PDF + synthesized "executable page programs" + degradation synthesis | 2-stage SFT (Stage II: encoder frozen, residual-targeted data); no RL found | no (targets are reading-order Markdown / HTML / LaTeX) | single page | 95.38 (4B), 95.06 (2B; 3p summary) / UNVERIFIED | Qwen3-VL-2B/4B-Instruct |
| GLM-OCR | arXiv 2603.10910v1, 11 Mar 2026 (v2 UNVERIFIED) | D+R: PP-DocLayoutV3 + parallel region recognition | 0.9B (0.4B CogViT + 0.5B GLM) / PP-DocLayoutV3 ≈33.3M | UNVERIFIED | SFT → RL (GRPO); MTP loss | UNVERIFIED (Markdown + JSON) | single page (inferred) | 95.22 (3p, PaddleOCR-VL-1.6) / 94.62 | CogViT (in-house) + GLM-0.5B |
| Unlimited-OCR | arXiv 2606.23050v1, 22 Jun 2026; only v1 seen | 1M1P over a page or a whole multi-page document | 3B MoE, 0.5B active / none | pseudo-labels from a single parser (PaddleOCR; block coordinates + content) + synthetic multi-page concatenation; ~2M samples | continued SFT only (4k steps, encoder frozen) | yes (likely, from the training-target format) | multi-page, single pass (R-SWA) | 93.92 (OmniDocBench README: 94.00) / 93.23 | DeepSeek-OCR checkpoint (DeepEncoder + DeepSeek-3B-MoE), attention replaced by R-SWA |
| DeepSeek-OCR-2 | arXiv 2601.20552 (version UNVERIFIED), 27–28 Jan 2026 | 1M1P | ~3B (MoE decoder ~0.5B active) / none | same data sources as DeepSeek-OCR; provenance UNVERIFIED | 3 supervised stages; no RL found | optional (`<\|grounding\|>` prompt) | single page | report gives v1.5 only; v1.6 90.25 (3p) / 91.09 (OpenDataLab rerun: 90.25) | DeepEncoder V2 (Qwen2-0.5B-based) + DeepSeek-3B-MoE |
| LightOnOCR-2 | arXiv 2601.14251, v2 seen (v1 20 Jan 2026) | 1M1P | ~1B / none | distillation: Qwen3-VL-235B-A22B teacher transcriptions of rendered PDFs (~43M pages) | RLVR with GRPO | no (separate -bbox variant gives image boxes only) | single page | n.r. / n.r. (only v1.0, App. C.2 Tab. 6) | Mistral-Small-3.1 (Pixtral) vision encoder + Qwen3 decoder |
| HunyuanOCR-1.5 | arXiv 2607.04884, v2 seen (v1 Jul 2026) | 1M1P (+ DFlash speculative draft ~90.7M) | 1B / none | combination: cleaned v1.0 data + "Agentic Data Flow" + human review; detail UNVERIFIED | pretrain → SFT → RL (verifiable + judge rewards; "IcePop" GRPO variant, weakly sourced) | UNVERIFIED | single page as evaluated | 94.74 / UNVERIFIED | HunyuanOCR-1.0 architecture (ViT + Hunyuan-0.5B) |
| Youtu-Parsing | arXiv 2601.20430v1; only v1 seen | 1M2P: the same VLM does layout (boxes + order), then region-prompted parallel decoding | 2.5B / none | UNVERIFIED | SFT → GRPO (20k hard samples) | yes (layout pass coordinates) | single page as evaluated | 93.74 (3p; 93.68 / 93.37 elsewhere) / 93.22 | ViT + Youtu-LLM-2B |
| Logics-Parsing-v2 | HF card Logics-MLLM/Logics-Parsing-v2, 13 Feb 2026 (no arXiv found) | 1M1P (page to HTML) | 4B / none | UNVERIFIED | UNVERIFIED (v1: SFT + GRPO) | UNVERIFIED (v1 emits bbox) | UNVERIFIED | 93.33 (3p; ABot: 93.27) / 93.23 | Qwen3-VL architecture (4B base per 3p GGUF) |
| FireRed-OCR | arXiv 2603.01840v1; only v1 seen (Mar 2026) | 1M1P | 2B / none | "Geometry + Semantics" data factory (synthesis + curation); provenance UNVERIFIED | pre-alignment → SFT → format-constrained GRPO | no (Markdown) | single page | 93.26 (3p) / 92.94 | Qwen3-VL-2B-Instruct |
| OpenDoc-0.1B | GitHub Topdu/OpenOCR docs/opendoc.md, 25 Dec 2025; recognizer paper UniRec-0.1B arXiv 2512.21095, v2 seen | D+R: PP-DocLayoutV2 + UniRec-0.1B | 0.1B / PP-DocLayoutV2 params UNVERIFIED | public + synthetic rendered (TeX, colour-aligned) + PDF text layers (UniRec40M) | supervised from scratch; no RL | yes (from the layout detector) | single page (inferred) | 90.67 (3p; 90.64 elsewhere) / 90.57 | FocalNet + 6-layer Transformer decoder; no LLM |
| OCRVerse | arXiv 2601.21639v1; only v1 seen (Jan 2026) | 1M1P | 4B / none | combination: VLM pseudo-labels (domain models, Qwen2.5-VL-72B, GOT re-annotation) + rendered charts and web pages | SFT → GRPO (domain rewards) | UNVERIFIED | UNVERIFIED | 88.60 (3p; 88.44 / 88.55 elsewhere) / 89.23 (README: 87.9) | Qwen3-VL-4B |

## Implications for the taxonomy and for Table 1 in main.tex

**1. The pipeline dimension should have three members, not two.**
- D+R: PaddleOCR-VL, -1.5 and -1.6; GLM-OCR; OpenDoc-0.1B; Xiaomi-OCR-0 in its headline setting.
- 1M2P: MinerU2.5 and MinerU2.5-Pro; Youtu-Parsing; TeleOCR (very likely).
- 1M1P: everything else.
- Xiaomi-OCR-0 supports both D+R and 1M1P. OvisOCR3 and DeepSeek-OCR-2 can emit layout through a prompt or task, but their default parse is 1M1P.

**2. TeleOCR is listed as "2-stage" in Table 1, but it does not use an external detector.**
- The same 1.2B model is prompted for layout ("Analyze the image layout.").
- The paper says it follows the "decoupled VLM paradigm" but replaces rectangular detection with layout segmentation.
- 1M2P is the best fit. The crop-and-assemble step was not confirmed: the HF card points to a separate NaviDC-OCR repo for complete parsing.

**3. Label-source members found:**
- consensus/voting: TeleOCR, Xiaomi-OCR-0, PaddleOCR-VL-1.6, MinerU2.5-Pro, PaddleOCR-VL-1.5 (cross-filter);
- single-parser pseudo-labels: Unlimited-OCR (PaddleOCR);
- teacher distillation: LightOnOCR-2 (235B teacher), OvisOCR2/3 (4B teachers);
- synthetic/rendered: OpenDoc/UniRec, WeVisDoc, OCRVerse (charts/web), OvisOCR2 (HTML-derived);
- human: MinerU2.5-Pro (hard cases), HunyuanOCR-1.5 (key-sample review).

**4. Post-training members found:**
- SFT only: PaddleOCR-VL, MinerU2.5, WeVisDoc, Unlimited-OCR, DeepSeek-OCR-2, OpenDoc;
- GRPO or a GRPO variant: most of the rest. Xiaomi-OCR-0 uses DAPO-style; HunyuanOCR-1.5 uses IcePop (weakly sourced);
- on-policy distillation: OvisOCR2 (one 4B teacher) and OvisOCR3 (five 4B teachers), both also with GRPO.

**5. Horizon:** Unlimited-OCR is the only true multi-page decoder. OvisOCR3 adds cross-page table reconstruction as a separate task. Everything else is single-page.

**6. Table 1 numbers to recheck:**
- DeepSeek-OCR-2: its own report gives v1.5 91.09. The 90.25 figure is OpenDataLab's rerun, and the 90.25 that 3p tables give on v1.6 also matches it.
- Unlimited-OCR: "3B MoE" should read 3B total / 0.5B active.
- MinerU2.5-Pro: its own report gives 95.69; Table 1 uses 95.75.
- LightOnOCR-2 reports no v1.5 or v1.6 score of its own.

## Per-system notes with URLs

### TeleOCR

**a. Source:** https://arxiv.org/abs/2608.12898. Version v3 appears at https://arxiv.org/html/2608.12898v3; its date is UNVERIFIED. GitHub: https://github.com/caipeng328/TeleOCR. HF card: https://huggingface.co/XingChen-AGI/TeleOCR (StarDoc-AI/TeleOCR mirror). A news write-up says the model was first posted as NaviDC-OCR and renamed TeleOCR in Sep 2026.

**b. Pipeline:** the paper "follows the decoupled VLM paradigm" and replaces rectangular detection with layout segmentation.
- The HF quick start calls the same model with "Analyze the image layout." or a multi-point segmentation prompt.
- The repo setting `LAYOUT_MODE` takes Detection or Segmentation.
- There is no dewarping model and no external detector.
- The full crop-and-recognize assembly is in a separate repo (github.com/caipeng328/NaviDC-OCR), so it is UNVERIFIED.

**c. Params:** ~1.2B ("TeleOCR contains approximately 1.2B parameters...", arXiv). The safetensors index gives 1.42B (3p).

**d. Labels:** GitHub and HF list Multi-node Consensus Voting (MCV) pseudo-labels and image-to-image self-verification.
- The paper describes several heterogeneous models compared by IoU (layout), edit similarity (text), TEDS (tables) and CDM (formulas), with a consensus threshold τ.
- 3p summaries add about 4M digital samples plus 2M synthetically distorted samples in the deformation-aware stage, and about 120K curated samples in the content-structure decoupled stage.

**e. Post-training:** four stages: pre-training, deformation-aware training, content-structure decoupled learning, and RL. The RL stage uses GRPO with task-specific verifiable rewards; the paper motivates it by residual pseudo-label errors.

**f. Boxes:** yes. Digital pages get rectangular boxes on a [0,999] grid plus category and rotation. Camera pages get polygons.

**h. Scores:**
- v1.6: 96.87 (arXiv abstract and HF card). The OmniDocBench GitHub README lists 96.91.
- Wild-OmniDocBench: 88.53. PureDocBench: 78.41.
- Plain v1.5 overall: UNVERIFIED.

**i. Backbone:** vision encoder from Qwen2.5-VL (a 3p GGUF page says Qwen2.5-VL-3B-Instruct), Qwen3-0.6B LM, and an MLP aligner trained from scratch (arXiv).

### Xiaomi-OCR-0

**a. Source:** https://arxiv.org/abs/2609.36136. HTML v1 is at https://arxiv.org/html/2609.36136v1, submitted 28 Sep 2026. GitHub: https://github.com/xiaomi-research/Xiaomi-OCR-0. HF: https://huggingface.co/xiaomi-research/Xiaomi-OCR-0.

**b. Pipeline:** headline results are D+R: "PP-DocLayoutV3 detects regions, Xiaomi-OCR-0 recognizes each crop, and the predictions are assembled into a page-level output" (arXiv). The GitHub repo specifies PaddleX PP-DocLayoutV3 at threshold 0.25.
- The evaluation README also defines an e2e mode, whole page to Markdown: https://github.com/SeerRay-Lab/Xiaomi-OCR-0/blob/main/evaluation_pipeline/README.md.
- The HF space (https://seerray-lab-xiaomi-ocr-0.static.hf.space/index.html) lists v1.6 "End to end 95.1926" vs "Two stage 96.8277". Column headers were not visible, so the first column being Overall is inferred.

**c. Params:** 0.8B VLM. PP-DocLayoutV3 is ≈33.3M (https://huggingface.co/PaddlePaddle/PP-DocLayoutV3_safetensors).

**d. Labels:** about 170M OCR-centric samples. A consensus of expert OCR models cross-checks and votes on text, table and formula regions (3p: themoonlight, HF space). "Render-based verification" was not found and is UNVERIFIED; main.tex currently claims it.

**e. Post-training:** the Mix-RL stage uses a DAPO-style objective: GRPO with token-level loss, clip-higher and dynamic sampling (arXiv via search).

**f. Boxes:** the two-stage pipeline has detector boxes, but whether the final output exposes them is UNVERIFIED.

**h. Scores:** v1.6 96.83, Real5 95.24, Wild 87.94. v1.5 UNVERIFIED.

**i. Backbone:** "a unified 0.8B VLM initialized from Qwen3.5-0.8B" (arXiv).

### OvisOCR3

**a. Source:** https://arxiv.org/abs/2610.33066 (Xia et al., Oct 2026). The version number is UNVERIFIED; only unversioned URLs appeared. HF: https://huggingface.co/ATH-MaaS/OvisOCR3.

**b. Pipeline:** "parses each page independently into Markdown, with tables represented in HTML". The same model also performs cross-page reconstruction.

**c. Params:** 0.8B.

**d. Labels:** "real and synthetic data". Five domain-specific 4B teachers are each initialized from Qwen3.5-4B, then trained with SFT and domain RL. Pseudo-labelling detail is UNVERIFIED.

**e. Post-training:** four stages: continued pretraining, domain-balanced mid-training, multi-teacher on-policy distillation, and mixed-task RL. The report says it uses "group-relative policy optimization (GRPO)".

**f. Boxes:** the report adds "document layout detection" as a task, so boxes are an optional mode. The default parse is Markdown. The output representations are in Table 1, which was not seen.

**g. Horizon:** page-level parsing. Cross-page tables are a separate task; CrossTabBench Relation F1 is 97.07. How multi-page input is structured is UNVERIFIED.

**h. Scores:** v1.6 96.74 (arXiv and HF card); Real5 93.71 (HF card). v1.5 UNVERIFIED.

**i. Backbone:** Qwen3.5-0.8B.

### OvisOCR2

**a. Source:** https://arxiv.org/abs/2607.13639. HTML and PDF v1 are at https://arxiv.org/html/2607.13639v1. HF: https://huggingface.co/ATH-MaaS/OvisOCR2.

**b. Pipeline:** an end-to-end 0.8B parser. The HF card says it is "the first end-to-end model to top this leaderboard previously dominated by pipeline methods".

**d. Labels:** a data engine combining filtered real-document annotations with source-aligned synthetic pages, described as "synthetic HTML-derived pages" by a follow-up paper (3p). Provenance of the real annotations is UNVERIFIED.

**e. Post-training:** SFT on 0.8B and 4B, then GRPO RL on the 4B branch, then on-policy distillation into the 0.8B model, then weighted model fusion.
- RL rewards are text similarity, CDM and TEDS, each counted only when that content type is present.
- The report says direct RL on 0.8B diverges more and lowers table quality.
- The reverse-KL top-k OPD objective comes only from 3p (themoonlight), so it is UNVERIFIED.
- Sources conflict: one search summary described SFT only. That probably reflects a different version of the paper.

**f. Boxes:** UNVERIFIED.

**h. Scores:** v1.6 96.58 (abstract). The OmniDocBench README lists 96.47 (added 2026/09/11). v1.5 UNVERIFIED.

**i. Backbone:** Qwen3.5-0.8B; the teacher is Qwen3.5-4B.

### WeVisDoc

**a. Source:** https://arxiv.org/abs/2609.20423, HTML v1 at https://arxiv.org/html/2609.20423v1. HF: https://huggingface.co/tencent/WeVisDoc-4B and https://huggingface.co/tencent/WeVisDoc-2B.

**b. Pipeline:** 1M1P. "Neither scale adds an external document detector, OCR engine, table parser, or specialized decoder."

**c. Params:** 4B and 2B.

**d. Labels:** about 40M records from public datasets, internal collections, targeted web and PDF crawling, and synthesized "executable page programs", plus structure-preserving degradations. The ~40M count and the page-programs detail come from alphaxiv and a GitHub-issue summary, so they are 3p. Labelling provenance is UNVERIFIED.

**e. Post-training:** two-stage supervised training.
- Stage I trains the full model.
- Stage II freezes the vision encoder and adds residual-targeted data with token-budget reallocation.
- No RL was found.

**f. Boxes:** no. Targets are reading-order Markdown, HTML tables and LaTeX.

**h. Scores:** v1.6 95.38 for 4B. For 2B, 3p gives 93.50 after Stage I and 95.06 after Stage II. v1.5 UNVERIFIED.

**i. Backbone:** Qwen3-VL-2B/4B-Instruct.

### PaddleOCR-VL (original)

**a. Source:** https://arxiv.org/abs/2510.14528. v4 is visible at https://arxiv.org/html/2510.14528v4; its date is UNVERIFIED.

**b. Pipeline:** PP-DocLayoutV2 (RT-DETR plus a pointer network for reading order), then the VLM on crops.

**d. Labels:** about 30M samples.
- Pseudo-labelling differs across paper versions: either ERNIE-4.5-VL labels with a 28B checker, or PP-StructureV3 labels refined by VLMs.

**e. Post-training:** alignment pre-training (~29M) and instruction fine-tuning (~2.7M). No RL was found.

**f. Boxes:** block_bbox appears in the pipeline JSON: https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md

**h. Scores:**
- v1.5: 92.86.
- v1.6: 94.18, from PaddleOCR-VL-1.6 Table 2. The snippet had no headers, so taking it as the Overall column is inferred.

**i. Backbone:** NaViT encoder initialized from Keye-VL, plus ERNIE-4.5-0.3B.

### PaddleOCR-VL-1.5

**a. Source:** https://arxiv.org/abs/2601.21957 (v1).

**b. Pipeline:** D+R with PP-DocLayoutV3. That detector is RT-DETR-based, with masks and reading order, and is initialized from PP-DocLayout_plus-L.

**d. Labels:** pre-training data grew from 29M to 46M. PP-OCRv5 produced initial labels, an IoU cross-filter removed inconsistent ones, and PaddleOCR-VL and Qwen3-VL refined ambiguous cases. A distortion-synthesis pipeline was added.

**e. Post-training:** SFT, then GRPO.

**h. Scores:** v1.5 94.50 (Table 2). v1.6 94.93 in the 1.6 report; ABot-OCR gives 94.87.

### PaddleOCR-VL-1.6

**a. Source:** https://arxiv.org/abs/2606.03264, v1, 2 Jun 2026.

**b. Pipeline:** D+R with PP-DocLayoutV3; only the VLM was upgraded.

**d. Labels:** "multi-expert consensus with render-guided iterative refinement".

**e. Post-training:** CPT, then SFT, then GRPO. Overall moves 94.93 → 95.62 → 96.25 → 96.33.

**h. Scores:** v1.6 96.33; the OmniDocBench README lists 96.34. Real5 93.19.

**i. Init:** the 1.5 checkpoint. HF card: https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6

### MinerU2.5

**a. Source:** https://arxiv.org/abs/2509.22186v2, v2 dated 29 Sep 2025 (v1 26 Sep 2025).

**b. Pipeline:** 1M2P with a 1036×1036 thumbnail layout pass.

**d. Labels:** refined automated annotation plus Iterative Mining via Inference Consistency (IMIC) with expert curation.

**e. Post-training:** stages of 6.9M pre-training and 630K SFT; no RL found.

**h. Scores:** v1.5 90.67. v1.6 92.98 comes from https://arxiv.org/html/2604.04771.

### MinerU2.5-Pro

**a. Source:** https://arxiv.org/abs/2604.04771, v1 dated 9 Apr 2026. HF cards: https://huggingface.co/opendatalab/MinerU2.5-Pro-2604-1.2B and -2605-1.2B.

**b. Pipeline:** the architecture is "completely fixed" from MinerU2.5, so 1M2P is inherited.

**d. Labels:** a data engine grew the pool from under 10M to 65.5M pages.
- Cross-Model Consistency Verification across three models sorts samples into Easy, Medium and Hard tiers.
- Judge-and-Refine renders outputs and checks them to correct hard-sample labels.
- Cases it cannot resolve go to human experts.

**e. Post-training:** pre-training, then hard-sample SFT, then GRPO.

**h. Scores:** v1.6 Full 95.69 (Hard 94.08, Base 96.12). 3p tables list 95.75.

### GLM-OCR

**a. Source:** https://arxiv.org/abs/2603.10910 (HTML v1). GitHub: https://github.com/zai-org/GLM-OCR.

**b. Pipeline:** PP-DocLayoutV3, then parallel region recognition, then a merge step.

**c. Params:** 0.9B = 0.4B CogViT + 0.5B GLM.

**e. Post-training:** MTP during training, SFT, then GRPO with difficulty-graded rollouts.

**h. Scores:** v1.5 94.62 (Table 1 / Fig. 1). v1.6 95.22 is 3p.

### Unlimited-OCR

**a. Source:** https://arxiv.org/abs/2606.23050, v1 dated 22 Jun 2026.

**b. Pipeline:** Base mode (1024²) is used for multi-page input; Gundam mode (dynamic resolution) for single pages. 3p coverage: https://www.marktechpost.com/2026/06/24/baidu-releases-unlimited-ocr-a-3b-model-that-keeps-the-kv-cache-flat-for-long-document-parsing/

**c. Params:** "3B-A0.5B" (Table 1).

**d. Labels:** about 2M samples, single-page to multi-page at 9:1.
- Single-page labels come from PaddleOCR (block coordinates plus content).
- Multi-page samples are concatenated from single pages.
- The follow-up "Unlimited OCR Works 2" (arXiv 2610.39308) instead uses MinerU2.5-Pro and PaddleOCR-VL-1.6 pseudo-labels.

**e. Post-training:** SFT for 4,000 steps from the DeepSeek-OCR checkpoint with DeepEncoder frozen.

**h. Scores:** v1.5 93.23, v1.6 93.92. The OmniDocBench README lists 94.00.

### DeepSeek-OCR-2

**a. Source:** https://arxiv.org/abs/2601.20552. README: https://github.com/deepseek-ai/DeepSeek-OCR-2/blob/main/README.md

**c. Params:** about 3B in total. Encoder and decoder split UNVERIFIED.

**e. Post-training:** three stages: encoder pretraining, query enhancement, and decoder specialization. No RL reported.

**f. Boxes:** emitted with the `<|grounding|>Convert the document to markdown.` prompt; not emitted with `Free OCR.`.

**g. Horizon:** single page, 256–1,120 visual tokens.

**h. Scores:** v1.5 91.09 (Table 2; reading-order edit distance 0.057). OpenDataLab's rerun gives 90.25.

### LightOnOCR-2

**a. Source:** https://arxiv.org/abs/2601.14251. v1 is dated 20 Jan 2026. v2 is at https://arxiv.org/html/2601.14251v2; a 30 Jun 2026 date for it is UNVERIFIED. The arXiv title says "LightOnOCR"; the paper introduces LightOnOCR-2-1B.

**d. Labels:** the teacher is Qwen3-VL-235B-A22B-Instruct on rendered PDFs, about 43M pages.

**e. Post-training:** RLVR with GRPO, using OlmOCR-2-style unit-test rewards. OlmOCR-Bench moves 81.8 → 83.2.

**f. Boxes:** the separate -bbox variant predicts embedded-image boxes with IoU reward.

**h. Scores:** OmniDocBench only v1.0, in App. C.2 Table 6; no overall number was retrieved.

**i. Backbone:** Mistral-Small-3.1 vision encoder plus a Qwen3 decoder; the decoder size is UNVERIFIED.

### HunyuanOCR-1.5

**a. Source:** https://arxiv.org/abs/2607.04884 ("Making Lightweight OCR VLMs Faster and Better"). v2 is at https://arxiv.org/html/2607.04884v2. GitHub: https://github.com/Tencent-Hunyuan/HunyuanOCR.

**b. Pipeline:** end-to-end. DFlash block-diffusion speculative decoding gives 6.37× speedup under Transformers and 2.14× under vLLM.

**e. Post-training:** RL "with verifiable rewards and judge-based supervision". "IcePop" appears only in an alphaxiv summary.

**h. Scores:** v1.6 94.74 (vs 92.03 for v1.0). PolyOCR-Venus (arXiv 2609.37712) lists 51.10, probably a different setting.

### Youtu-Parsing

**a. Source:** https://arxiv.org/abs/2601.20430 (v1). GitHub: https://github.com/TencentCloudADP/youtu-parsing. HF: https://huggingface.co/tencent/Youtu-Parsing. Not to be confused with Youtu-Parsing-Omni (arXiv 2610.39301, ~4.5–5B, v1.6 96.96), which exceeds the 4B cap.

**b. Pipeline:** layout prompt, then region-prompted decoding of up to 5 boxes in parallel, with token parallelism.

**e. Post-training:** SFT, then GRPO on 20k high-complexity samples.

**h. Scores:**
- v1.5: 93.22, the paper's own figure.
- v1.6: 93.74 in the Omni and OvisOCR2 tables; 93.68 in MinerU2.5-Pro; 93.37 on the leaderboard.

### Logics-Parsing-v2

**a. Source:** https://huggingface.co/Logics-MLLM/Logics-Parsing-v2. No arXiv report was found. v1 is arXiv 2509.19760.

**b. Pipeline:** "end-to-end ... within a single model", outputting HTML. Flowcharts come out as Mermaid and music as ABC notation.

**h. Scores:** v1.5 93.23 (self-reported). v1.6 93.33 (3p, e.g. https://arxiv.org/html/2609.20423v1).

**i. Backbone:** Qwen3-VL architecture. The 4B base is stated only by https://huggingface.co/42ailab/Logics-Parsing-v2-GGUF.

### FireRed-OCR

**a. Source:** https://arxiv.org/abs/2603.01840 (v1). HF: https://huggingface.co/FireRedTeam/FireRed-OCR.

**e. Post-training:** multi-task pre-alignment (detection, region OCR, layout-to-Markdown), then SFT, then Format-Constrained GRPO. Rewards cover formula syntax, table integrity, hierarchical closure and text accuracy.

**h. Scores:** v1.5 92.94 (abstract). The Qwen3-VL-2B baseline is 81.87. v1.6 93.26 (3p, PaddleOCR-VL-1.6).

### OpenDoc-0.1B

**a. Source:** https://github.com/Topdu/OpenOCR/blob/main/docs/opendoc.md. Recognizer paper: https://arxiv.org/abs/2512.21095 (UniRec-0.1B; v2 seen).

**b. Pipeline:** PP-DocLayoutV2, then an enhanced UniRec-0.1B.

**d. Labels:** UniRec40M: public data, about 2M TeX sources rendered with per-token colour alignment, and PDF text layers extracted via PyMuPDF.

**h. Scores:** v1.5 90.57 (own figure). v1.6 90.67 (README and PaddleOCR-VL-1.6); 90.64 in ABot-OCR and MinerU2.5-Pro.

### OCRVerse

**a. Source:** https://arxiv.org/abs/2601.21639 (v1). GitHub: https://github.com/DocTron-hub/OCRVerse.

**d. Labels:**
- Text-centric data: bootstrapped by domain models, then re-annotated by Qwen2.5-VL-72B and GOT.
- Vision-centric data: rendered charts, web pages and plots.

**e. Post-training:** SFT, then GRPO. The formula reward is BLEU after normalization; the table reward is TEDS-S.

**h. Scores:** v1.5 89.23 (paper); the README gives 87.9. v1.6 88.60, 88.44 or 88.55 depending on the 3p table.

## Consolidated UNVERIFIED list

**Network limit on every item:** no primary page was opened directly; everything rests on search-snippet quotes.

**Versions:**
- Dates of the latest version: TeleOCR v3, PaddleOCR-VL v4, LightOnOCR-2 v2, HunyuanOCR-1.5 v2, GLM-OCR v2 (whether v2 exists at all).
- Version numbers: OvisOCR3, DeepSeek-OCR-2.

**Pipeline:**
- TeleOCR: the crop-and-assemble step, i.e. that 1M2P is the exact OmniDocBench setting.
- Xiaomi-OCR-0: that 95.19 is the e2e Overall.
- PaddleOCR-VL family and GLM-OCR: whether a whole-page mode also exists.

**Parameters:**
- PP-DocLayoutV2 parameter count.
- Per-component splits: DeepSeek-OCR-2, LightOnOCR-2 decoder, MinerU2.5 (3p only).

**Label sources:**
- Not found at all: GLM-OCR, Youtu-Parsing, Logics-Parsing-v2, HunyuanOCR-1.5 (detail), FireRed-OCR (provenance), OvisOCR2/3 (provenance), WeVisDoc (provenance), DeepSeek-OCR-2.
- Xiaomi-OCR-0 "render-based verification" (currently stated in main.tex).

**Post-training:**
- Logics-Parsing-v2: unknown.
- HunyuanOCR-1.5: algorithm name.
- OvisOCR2: OPD objective detail.
- WeVisDoc, PaddleOCR-VL, MinerU2.5, DeepSeek-OCR-2: "no RL" rests on absence of evidence, not an explicit statement.

**Boxes:** Xiaomi-OCR-0 final output, OvisOCR2, GLM-OCR, HunyuanOCR-1.5, Logics-Parsing-v2, OCRVerse; Unlimited-OCR (only inferred from the training format).

**Horizon:** single-page is inferred for most systems; only Unlimited-OCR (multi-page) and OvisOCR3 (cross-page task) are explicit.

**OmniDocBench v1.5 overall:** TeleOCR, Xiaomi-OCR-0, OvisOCR3, OvisOCR2, WeVisDoc, PaddleOCR-VL-1.6, MinerU2.5-Pro, HunyuanOCR-1.5.

**OmniDocBench v1.6:** for PaddleOCR-VL (94.18), whether that value is the Overall column.
