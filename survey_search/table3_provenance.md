# Provenance audit of Table `tab:cross` (v3 IJCAI survey, main.tex lines 222-244)

Audit date: 2026-12-02. main.tex was not edited.

## How sources were read

| Code | Source type | Where read | Snapshot |
|---|---|---|---|
| A-ODB | OmniDocBench v1.6 official leaderboard (OpenDataLab; note that OpenDataLab also develops MinerU) | README table "Comprehensive evaluation of document parsing on OmniDocBench (v1.6_full)", https://github.com/opendatalab/OmniDocBench | commit `3b9b0bb` (2026-11-30); news: TeleOCR/OvisOCR2 added 2026-09-11, OvisOCR3 added 2026-11-23 |
| A-R5 | Real5-OmniDocBench official leaderboard (PaddlePaddle/Baidu; the authors include PaddleOCR-VL authors) | "1. Overall" table, https://huggingface.co/datasets/PaddlePaddle/Real5-OmniDocBench | dataset rev `2ced0db` (lastModified 2026-11-29); news: PaddleOCR-VL-1.6 and MinerU2.5-Pro 2026-05-28, OvisOCR2 2026-08-08, TeleOCR 2026-08-27, Xiaomi-OCR-0 2026-10-12, OvisOCR3 and MiniCPM-OCR-1.0 2026-11-02 |
| A-PD | PureDocBench official leaderboard | "Main Leaderboard" in https://github.com/zhihengli-casia/PureDocBench (also `results/leaderboard.csv`, `data/README.md`, `results/README.md#doclayoutv3-rescore`, `results/archive/paddleocr_vl_1_6_before_rescore_20261027.json`, `data/community_results.json`) | commit `83b9782` (2026-11-28); 58 models |
| A-MDP | MDPBench official leaderboard | `leaderboard.json` of https://huggingface.co/spaces/Delores-Lin/MDPBench-leaderboard (rev `b913da8`, "updated 2026-11-30"), cross-checked against the "Main Results" table of https://github.com/Yuliang-Liu/MultimodalOCR/tree/main/MDPBench (commit `5770b5c`, 2026-11-17) | Overall = public split ("calculated over released samples"); metric = "page-level mean of available text, formula, and table task scores (x100)"; Private = held-out split run by the maintainers |
| B | Model developer's own report / repo / model card | arXiv reports (local copies downloaded 2026-12-01; arXiv version number not recorded) and repos/cards listed per cell | |
| C | OvisOCR3 report consolidation | https://arxiv.org/abs/2610.33066, Tables 3 (v1.6), 4 (PureDocBench), 5 (Real5), 6 (MDPBench public). Caption rule: baselines **without** a dagger "follow the official leaderboard" (accessed 2026-10-09; Xiaomi Real5 updated 2026-10-14; OvisOCR2 Pure updated 2026-10-13); **dagger = locally evaluated by the OvisOCR3 authors** (settings not given). Same numbers in the card https://huggingface.co/ATH-MaaS/OvisOCR3 | |
| D | Other consolidations | PaddleOCR-VL-1.6 report https://arxiv.org/abs/2606.03264 (Table 2 v1.6, Table 3 Real5); TeleOCR report https://arxiv.org/abs/2608.12898 (Table 1 v1.6, Table 3 PureDocBench tracks); also Xiaomi-OCR-0 report https://arxiv.org/abs/2609.36136 (Tables 1-2), WeVisDoc report https://arxiv.org/abs/2609.20423 (Tables 2-3), OvisOCR2 report https://arxiv.org/abs/2607.13639 (Tables 2-3) | |

Metric definitions (all checked at the source): ODB and Real5 Overall = [(1-TextEdit)x100 + TableTEDS + FormulaCDM]/3; Real5 Overall averages the five capture conditions (OmniDocBench v1.5 protocol). PureDocBench per-track Overall uses the same formula; every PureDocBench value below is **Avg3** (mean of Clean, Digital, Real tracks) unless a track is named. MDPBench values are the **public-split Overall** unless "private" is stated.

## 1. Cell-by-cell provenance

Legend: **=** identical to the table value; **≠** differs; "none" = searched, no value found; UNVERIFIED = no source of that type could be found.

### TeleOCR (1.2B)

| Col | Table | A (benchmark author) | B (developer) | C (OvisOCR3) | D (others) | Verdict |
|---|---|---|---|---|---|---|
| ODB | 96.87 | ≠ **96.91** (A-ODB; Text 0.0267, CDM 96.59, TEDS 96.82) | = 96.87 (TeleOCR report Table 1 + abstract; NaviDC-OCR/TeleOCR README https://github.com/caipeng328/NaviDC-OCR) | not listed | Xiaomi report Table 1: 96.87 (copied from B) | Table uses B. A is 0.04 higher. |
| Real5 | --- | **90.72** (A-R5, added 2026-08-27; 92.33/90.63/89.09/90.90/90.63) | none (report covers ODB, Wild, Pure, Sci-ImageMiner only) | not listed | Xiaomi card shows "—" | **A value exists but table prints ---.** |
| Pure | 78.41 | ≠ **78.55** (A-PD main table: 87.16/79.40/69.08, maintainer-run "current" row); the author-reported 78.41 is kept only as a community entry under the old name NaviDC-OCR (`data/community_results.json`) | = 78.41 (abstract; Table 3 tracks 86.90/77.47/70.85, mean 78.41). Protocol: OmniDocBench v1.6 docker, quick_match; repetitive-generation outputs on some Real/Clean pages were **deleted and scored zero** (report App., Table 5); README recommends `LAYOUT_MODE="Segmentation"` on the Real track | not listed | none | Table uses B (footnote a correct about the averaging). |
| MDP | --- | none (not on A-MDP) | none | not listed | none | UNVERIFIED; --- correct. |

### Xiaomi-OCR-0 (0.8B)

| Col | Table | A | B | C | D | Verdict |
|---|---|---|---|---|---|---|
| ODB | 96.83 | **not on A-ODB** | = 96.83 **two-stage** (PP-DocLayoutV3 layout + Xiaomi-OCR-0 per-crop recognition; report Table 1, Sec. 4.1 "Document-parsing inference"); developer's **end-to-end** reference = **95.19** (95.1926; https://github.com/SeerRay-Lab/Xiaomi-OCR-0/blob/main/evaluation_pipeline/README.md, commit `4abc240`) | = 96.83 (Table 3, no dagger, cites report) | none | Table uses the two-stage B value; no benchmark-author value. |
| Real5 | 92.73 | = **92.73** (A-R5, added 2026-10-12; 93.73/92.76/92.80/92.68/91.69; inference mode not stated) | ≠ **95.24 two-stage** (PP-DocLayoutV3 thr. 0.25; report Table 2, abstract, card); ≠ **93.45 end-to-end** (repo evaluation_pipeline README, "e2e and two-stage results") | = 92.73 (Table 5, no dagger, "updated from the leaderboard on 2026-10-14") | none | **Three values from two parties: 92.73 (A), 93.45 (B, e2e), 95.24 (B, two-stage).** A's 92.73 matches neither developer mode. The row mixes modes: ODB is two-stage B, Real5 is A. |
| Pure | 74.60 | **not on A-PD** | none | 74.60 **dagger = OvisOCR3 local run** (79.48/75.81/68.51; mode/settings unstated) | none | **Single source = interested party's own run.** |
| MDP | 73.0 | **not on A-MDP** | none | 73.0 **dagger = OvisOCR3 local run** (Digital 86.5, Photo 68.6, Latin 79.8, Non-Latin 65.4) | none | **Single source = interested party's own run.** |

### OvisOCR3 (0.8B)

| Col | Table | A | B (= C, same document) | D | Verdict |
|---|---|---|---|---|---|
| ODB | 96.74 | ≠ **96.69** (96.6861, A-ODB added 2026-11-23; Text 0.0258, CDM 97.66, TEDS 94.99) | = 96.74 (Table 3; Markdown parsing prompt) | none (later than D reports) | Table uses self-report; A is 0.05 lower (the paper's own rerun gives 96.63). |
| Real5 | 93.63 | ≠ **93.71** (A-R5 added 2026-11-02; 94.13/93.38/93.64/94.14/93.27); **rank 2 on A-R5, behind MiniCPM-OCR-1.0 93.75** (not in the table) | = 93.63 (Table 5) | none | Table uses self-report. |
| Pure | 82.31 | **not on A-PD** (A-PD best Avg3 = GLM-5.3-Flash 79.69) | = 82.31 (Table 4: 85.89/82.98/78.05) | none | **Only the developer's own value.** |
| MDP | 88.8 | = **88.8** (A-MDP: Digital 93.1, Photo 87.4, Latin 89.5, Non-Latin 87.9, **private 90.6**); **rank 2 on A-MDP behind Wasabi-30B 89.1** (not in the table) | = 88.8 (Table 6: 93.0/87.4/89.5/88.0) | none | Agrees. |

### OvisOCR2 (0.8B)

| Col | Table | A | B | C | D | Verdict |
|---|---|---|---|---|---|---|
| ODB | 96.58 | ≠ **96.47** (A-ODB, added 2026-09-11) | = 96.58 (OvisOCR2 report Table 2, abstract, card) | = 96.58 (Table 3) | TeleOCR Table 1 96.58; Xiaomi Table 1 96.58 | Table uses B/C; A is 0.11 lower. |
| Real5 | 92.29 | = 92.29 (A-R5, added 2026-08-08) | none (report covers ODB and Pure only) | = 92.29 | Xiaomi Table 2: 92.29 | Agrees. |
| Pure | 75.10 | = 75.10 (A-PD: 81.53/77.29/66.49, "supplied evaluation results"; earlier author-reported value archived) | ≠ **75.06** (report Table 3 "Avg3": 81.55/77.09/66.56) | = 75.10 (Table 4) | TeleOCR Table 3 tracks 82.14/77.77/66.61 (mean 75.51, computed by me; TeleOCR prints no Avg3) | Table uses A/C. |
| MDP | 69.0 | **not on A-MDP** | none | 69.0 **dagger = OvisOCR3 local run** (Latin 80.1, Non-Latin 56.4) | none | **Single source = interested party's own run** (OvisOCR3's own predecessor). |

### PaddleOCR-VL-1.6 (0.9B)

| Col | Table | A | B | C | D | Verdict |
|---|---|---|---|---|---|---|
| ODB | 96.33 | ≠ 96.34 (A-ODB: Text 0.0326, CDM 97.53) | = **96.33** (report Table 2, abstract; HF card) | 96.34 (Table 3) | TeleOCR 96.33; Xiaomi 96.33; WeVisDoc 96.33 | Table uses B as the caption says. |
| Real5 | 93.19 | = 93.19 (A-R5, added 2026-05-28) | = 93.19 (report Table 3) | = 93.19 | Xiaomi 93.19 | Agrees everywhere. |
| Pure | 65.44 | ≠ **67.21** (A-PD current row = 2026-10-27 rescore of a **PP-DocLayoutV3 + PaddleOCR-VL-1.6** pipeline submission: 72.65/67.01/61.96); **previous A-PD row 59.33** (64.46/59.29/54.24), archived | **none** (the PaddleOCR-VL-1.6 report has no PureDocBench result) | 65.44 **dagger = OvisOCR3 local run** (70.52/64.97/60.83) | WeVisDoc Table 3: **66.98** (asterisk = WeVisDoc's own pipeline; 72.15/67.17/61.63) | **Caption is wrong for this cell**: 65.44 is OvisOCR3's local run, not Paddle's own report. Four values exist: 59.33 / 65.44 / 66.98 / 67.21. |
| MDP | 78.9 | = 78.9 (A-MDP: 87.1/76.3, Latin 81.4, Non-Latin 76.1; **private 83.0**) | none | = 78.9 (Table 6, no dagger) | none | Agrees (but the caption's "own-report" does not apply). |

### MinerU2.5-Pro (1.2B)

| Col | Table | A | B | C | D | Verdict |
|---|---|---|---|---|---|---|
| ODB | 95.75 | = 95.75 (A-ODB; CDM 97.45) | ≠ **95.69** (report https://arxiv.org/abs/2604.04771 and card MinerU2.5-Pro-2604-1.2B, CDM 97.29); **95.72** for the 2605 checkpoint (card https://huggingface.co/opendatalab/MinerU2.5-Pro-2605-1.2B) | = 95.75 | Paddle 95.75; TeleOCR 95.75; Xiaomi 95.75; WeVisDoc 95.75 | Table uses A/C. Note that main.tex's own Table `tab:rerun` uses 95.69 for the same model and labels it "own report". |
| Real5 | 88.94 | = 88.94 (A-R5) | none | = 88.94 | Paddle Table 3: **88.96** (Illumination 91.42 vs 91.31); Xiaomi 88.94 | Agrees except a 0.02 typo-level difference in D. |
| Pure | 70.07 | = 70.07 (A-PD: 75.87/71.77/62.56) | none | = 70.07 | TeleOCR tracks give 70.07; WeVisDoc 70.07 | Agrees. |
| MDP | 71.0 | = 71.0 (A-MDP "MinerU-2.5-Pro-1.2B"; **private 74.3**) | none | = 71.0 | none | Agrees. |

### WeVisDoc (4B)

| Col | Table | A | B | C | D | Verdict |
|---|---|---|---|---|---|---|
| ODB | 95.38 | **not on A-ODB** | = 95.38 (report Table 2, mean of 3 inference runs; HF card tencent/WeVisDoc-4B) | not listed | none | Table uses B, as the caption says. |
| Real5 | --- | none | none | not listed | none | UNVERIFIED; --- correct. |
| Pure | 75.57 | = 75.57 (A-PD "current evaluation": 79.59/77.99/69.14); A-PD `data/README.md` notes the authors' original submission had Avg3 **75.54** | ≠ **75.54** (report Table 3: 79.81/77.74/69.08, 3-run mean; card) | = 75.57 (Table 4) | none | **Caption is wrong for this cell**: 75.57 is the leaderboard/OvisOCR3 value, not the own-report 75.54. |
| MDP | --- | none | none | not listed | none | UNVERIFIED; --- correct. |

### GLM-OCR (0.9B)

| Col | Table | A | B | C | D | Verdict |
|---|---|---|---|---|---|---|
| ODB | 95.22 | = 95.22 (A-ODB) | **no v1.6 value**: the report (https://arxiv.org/abs/2603.10910) and card give OmniDocBench **v1.5** 94.6/94.62 only | = 95.22 | Paddle, TeleOCR, Xiaomi, WeVisDoc: 95.22 | Agrees. |
| Real5 | 90.32 | = 90.32 (A-R5, added 2026-03-05) | none | = 90.32 | Paddle 90.32; Xiaomi 90.32 | Agrees. |
| Pure | 63.34 | = 63.34 (A-PD: 68.65/63.06/58.31) | none | = 63.34 | TeleOCR tracks give 63.34; WeVisDoc 63.34; OvisOCR2 63.34 | Agrees. |
| MDP | 67.3 | = 67.3 (A-MDP and GitHub main table: Digital 77.9, Photo 63.7, **Latin 78.7, Non-Latin 54.3**, **private 68.8**) | none | = 67.3 (Table 6, same breakdown) | none | Agrees. The text's 78.7 vs 54.3 (gap 24.4) is **verified on the public split** by the benchmark authors; the private split has no script breakdown. |

### DeepSeek-OCR-2 (3B)

| Col | Table | A | B | C | D | Verdict |
|---|---|---|---|---|---|---|
| ODB | 90.25 | = 90.25 (A-ODB) | no v1.6 value (report https://arxiv.org/abs/2601.20552 evaluates OmniDocBench **v1.5** only) | = 90.25 | Paddle 90.25; Xiaomi 90.25; WeVisDoc 90.25; **TeleOCR 90.17** | Agrees except TeleOCR. |
| Real5 | 73.01 | = 73.01 (A-R5) | none | = 73.01 | Paddle 73.01; Xiaomi 73.01 | Agrees. |
| Pure | 49.51 | = 49.51 (A-PD: 55.53/49.41/43.60) | none | = 49.51 | WeVisDoc 49.51; OvisOCR2 49.51 | Agrees. |
| MDP | --- | none (A-MDP lists DeepSeek-OCR v1 at 51.8, not OCR-2) | none | not listed | none | UNVERIFIED; --- correct. |

### Gemini 3 Pro (API)

| Col | Table | A | B | C | D | Verdict |
|---|---|---|---|---|---|---|
| ODB | 92.91 | = 92.91 (A-ODB) | none (Google publishes no score) | = 92.91 | Paddle 92.91 (Paddle card says it evaluated Gemini-3 Pro itself); Xiaomi 92.91; WeVisDoc 92.91; **TeleOCR 92.85** | Agrees except TeleOCR. |
| Real5 | 89.24 | = 89.24 (A-R5) | none | = 89.24 | Paddle 89.24; Xiaomi 89.24 | Agrees. |
| Pure | --- | Gemini 3 Pro not on A-PD (A-PD has **Gemini-3.1-Pro 70.43** and Gemini 3.6 Flash 78.27, which are different models) | none | not listed | TeleOCR Table 3 lists Gemini-3.1-Pro tracks only | --- correct for Gemini 3 Pro. |
| MDP | 86.4 | = 86.4 (A-MDP "gemini-3-pro-preview": Digital 90.4, Photo 85.1, Latin 88.4, Non-Latin 84.1, **private 89.8**) | none | = 86.4 | none | Agrees. |

### Tally

* 34 non-empty cells: **21 equal the benchmark-author value**, **7 differ from it** (TeleOCR ODB and Pure, OvisOCR3 ODB and Real5, OvisOCR2 ODB, PaddleOCR-VL-1.6 ODB by 0.01 and Pure), and **6 have no benchmark-author value** (Xiaomi ODB, Pure, MDP; WeVisDoc ODB; OvisOCR3 Pure; OvisOCR2 MDP).
* **Cells whose printed value comes only from the OvisOCR3 authors' own runs**: Xiaomi Pure 74.60, Xiaomi MDP 73.0, OvisOCR2 MDP 69.0, OvisOCR3 Pure 82.31 (self), and PaddleOCR-VL-1.6 Pure 65.44 (an OvisOCR3 run, although the leaderboard now has 67.21).
* **Empty cell for which a value exists**: TeleOCR Real5 = 90.72 (A-R5).
* **Caption errors**: (i) WeVisDoc Pure is not from its own report (75.54 there; 75.57 is the leaderboard and OvisOCR3 value); (ii) PaddleOCR-VL-1.6 "own-report value" applies only to ODB and Real5: Pure 65.44 is an OvisOCR3 local run and MDP 78.9 is the leaderboard value; (iii) footnote b should say that 95.24 is the two-stage (PP-DocLayoutV3) result, that the developer's end-to-end result is 93.45, and that 92.73 is the Real5 maintainers' run.
* The OvisOCR3 consolidation is mostly a copy of the leaderboards as of 9-14 October 2026, plus its own dagger runs. For the rows audited here, every non-dagger baseline value in it matches either the current leaderboard or the cited developer report (OvisOCR2 ODB 96.58 and Xiaomi ODB 96.83 come from the developer reports). The interested-party problem is therefore concentrated in the **dagger cells and OvisOCR3's own row**, not in the copied baselines.
* Note that benchmark authors are not neutral for every row: Real5 is maintained by PaddlePaddle (PaddleOCR-VL-1.6 row) and OmniDocBench by OpenDataLab (MinerU2.5-Pro row).

## 2. Recomputed derived claims

Policies:
* **(a)** Current table values.
* **(b)** Self-reported where available, else benchmark-author, else consolidation. Changes from (a): MinerU ODB 95.69; TeleOCR Real5 90.72; Xiaomi Real5 95.24 (two-stage); OvisOCR2 Pure 75.06; PaddleOCR-VL-1.6 Pure 67.21 (A, because there is no self-report); WeVisDoc Pure 75.54. Xiaomi Pure/MDP and OvisOCR2 MDP remain OvisOCR3 dagger values (C).
* **(c)** Benchmark-author values only (blanks wherever A is missing): ODB TeleOCR 96.91, Xiaomi ---, OvisOCR3 96.69, OvisOCR2 96.47, Paddle 96.34, MinerU 95.75, WeVisDoc ---, GLM 95.22, DeepSeek 90.25, Gemini 92.91. Real5 TeleOCR 90.72, Xiaomi 92.73, OvisOCR3 93.71, rest as in (a). Pure TeleOCR 78.55, Xiaomi ---, OvisOCR3 ---, OvisOCR2 75.10, Paddle 67.21, MinerU 70.07, WeVisDoc 75.57, GLM 63.34, DeepSeek 49.51. MDP OvisOCR3 88.8, Paddle 78.9, MinerU 71.0, GLM 67.3, Gemini 86.4; Xiaomi, OvisOCR2 ---.

"Top five" in main.tex line 248 is computed as **the five v1.6 leaders (TeleOCR, Xiaomi-OCR-0, OvisOCR3, OvisOCR2, PaddleOCR-VL-1.6) and their spread on each benchmark**. That is how 16.9 (82.31-65.44) and 19.8 (88.8-69.0) arise. The top five *within* PureDocBench span only 7.71 under (a). The sentence should say which reading is meant. Spans are over specialized parsers in the table (Gemini excluded).

| Claim (main.tex) | (a) current | (b) self > author > consolidation | (c) author only |
|---|---|---|---|
| Top-5 span on v1.6 = 0.54 | 0.54 (survives) | 0.54 (survives: same five, MinerU 95.69 is still 6th) | Xiaomi has no A value. The top five become TeleOCR/OvisOCR3/OvisOCR2/Paddle/MinerU, **span 1.16**; the paper's four remaining systems span 0.57. **Fails as stated.** |
| Same five on PureDocBench span 16.9 | 16.87 (survives) | **15.10** (82.31 - Paddle 67.21) | Only TeleOCR/OvisOCR2/Paddle have A values: **11.34** (78.55-67.21); with policy-(c) top five (adds MinerU): 11.34. |
| (Alternative reading: top-5 within PureDocBench) | 7.71 | 7.71 | 11.34 |
| Same five on MDPBench span 19.8 ("where reported") | 19.80 (4 systems; survives) | 19.80 (unchanged, but 2 of the 4 values are OvisOCR3 dagger runs) | Only OvisOCR3 and Paddle: **9.9**; with policy-(c) top five (adds MinerU): **17.8**. **Fails as stated.** |
| Contrast "0.54 vs much larger on robustness benchmarks" (qualitative) | holds | holds | holds (1.16 vs 11.3 / 17.8) |
| GLM-OCR 1.65 from top on v1.6 | 1.65 | 1.65 | 1.69 |
| GLM-OCR trails best by 19 on PureDocBench | 18.97 (survives) | 18.97 (survives; best = OvisOCR3 self-report 82.31, which has no author value) | **15.21** (best in table = TeleOCR 78.55); 16.35 vs the leaderboard-wide best (GLM-5.3-Flash 79.69). **Fails.** |
| GLM-OCR trails best by 21.5 on MDPBench | 21.5 | 21.5 | 21.5 (survives; leaderboard-wide best Wasabi-30B 89.1 gives 21.8) |
| GLM-OCR non-Latin 54.3 vs Latin 78.7 (public) | verified | verified | verified at A-MDP (gap 24.4); survives under all policies |
| PaddleOCR-VL-1.6 ahead of MinerU2.5-Pro on v1.6 | +0.58 | +0.64 | +0.59. Direction survives everywhere, but **main.tex's own rerun gives +0.35 [-0.20, 0.90]**, so "ahead" is not resolved on v1.6. |
| ... and on Real5 | +4.25 | +4.25 | +4.25 (survives) |
| ... yet 4.6 behind on PureDocBench | -4.63 (survives) | **-2.86** | **-2.86** |
| Ranking inversion (qualitative) | survives | survives (magnitude 2.9, not 4.6) | survives (magnitude 2.9). The size depends on which of four PaddleOCR-VL-1.6 Pure values is used (59.33 / 65.44 / 66.98 / 67.21) and on PaddleOCR-VL-1.6 being scored as a PP-DocLayoutV3 pipeline. |
| Gemini 3 Pro (86.4) beats every specialized parser in the table except OvisOCR3 on MDPBench | survives (above Xiaomi 73.0, OvisOCR2 69.0, Paddle 78.9, MinerU 71.0, GLM 67.3) | survives (same values) | survives, but only 4 specialized parsers have A values (OvisOCR3, Paddle, MinerU, GLM). Also holds on the private split (Gemini 89.8 vs OvisOCR3 90.6, Paddle 83.0, MinerU 74.3, GLM 68.8). **Caveat**: on the full A-MDP leaderboard a specialized model, **Wasabi-30B (89.1)**, also exceeds Gemini; U2-OCR (86.0) does not. So the claim holds for *compact* parsers but not for "every specialized parser" outside the table. |
| Leader on Real5 (bold OvisOCR3 93.63) | OvisOCR3 93.63 | **Xiaomi-OCR-0 95.24** (two-stage self-report); OvisOCR3 93.63 second | OvisOCR3 **93.71** among table rows, but **MiniCPM-OCR-1.0 (93.75) leads the official leaderboard**. If the developer's end-to-end Xiaomi value (93.45) were used, OvisOCR3 would still lead the table. |
| TeleOCR bold on v1.6 | 96.87 top of table | 96.87 | 96.91 top of table; leaderboard-wide, Sangfor-OCR 97.12, Youtu-Parsing-Omni 97.11 and OXR-1.0 97.03 are higher. |
| OvisOCR3 bold on PureDocBench (82.31) | yes | yes | **no author value**; the best A value in the table is TeleOCR 78.55 (leaderboard-wide GLM-5.3-Flash 79.69). |

### Which claims survive

* **Under all three policies**: the qualitative contrast (small v1.6 spread vs. much larger robustness spreads); GLM-OCR roughly 1.7 from the top on v1.6 and 21.5 behind on MDPBench; GLM-OCR's Latin/non-Latin gap (78.7 vs 54.3, public split); PaddleOCR-VL-1.6 ahead of MinerU2.5-Pro on Real5 and behind it on PureDocBench (direction only); Gemini 3 Pro above every compact parser in the table except OvisOCR3 on MDPBench.
* **Only under (a), or (a) and (b)**: the exact 16.9 (becomes 15.1 under b, 11.3 under c); "4.6 behind" (2.9 under b and c); "19 points" on PureDocBench (survives b, fails c at 15.2); 19.8 on MDPBench (survives b, fails c at 9.9 or 17.8); 0.54 on v1.6 (survives b, fails c at 1.16).
* **Policy-dependent leader**: Real5 is led by OvisOCR3 under (a) and (c) (among table rows) but by Xiaomi-OCR-0's two-stage result under (b). OvisOCR3's PureDocBench lead rests only on its own report.
* **Unresolved regardless of policy**: PaddleOCR-VL-1.6 vs MinerU2.5-Pro on v1.6 (+0.35 [-0.20, 0.90] in the paper's own rerun).

## 3. Suggested fixes (for the authors; not applied)

1. Fill TeleOCR Real5 = 90.72 (Real5 leaderboard).
2. Fix the caption: WeVisDoc Pure 75.57 is the leaderboard value (own report 75.54); PaddleOCR-VL-1.6 Pure 65.44 is an OvisOCR3 local run (leaderboard now 67.21; before 2026-10-27 it was 59.33; WeVisDoc's run gives 66.98).
3. Mark the dagger cells (Xiaomi Pure/MDP, OvisOCR2 MDP, Paddle Pure) as "run by the OvisOCR3 authors", and OvisOCR3 Pure 82.31 as self-reported with no leaderboard entry.
4. Make the Xiaomi row mode-consistent: ODB 96.83 and the 95.24 footnote are two-stage (PP-DocLayoutV3); end-to-end is 95.19 (ODB) and 93.45 (Real5); 92.73 is the Real5 maintainers' run.
5. Either print leaderboard values with the self-report in parentheses where they differ (TeleOCR 96.91/96.87, OvisOCR3 96.69/96.74 and 93.71/93.63, OvisOCR2 96.47/96.58, TeleOCR Pure 78.55/78.41), or state the policy explicitly and give the access date (leaderboards accessed 2026-12-02).
6. Reword line 248 to say "the five systems leading on v1.6 span ... on PureDocBench" and give the policy, and soften "4.6 points" to "about 3-5 points, depending on the evaluation run".
