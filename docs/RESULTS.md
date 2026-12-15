# Results

Every result of the project, where it comes from and how to regenerate it. All tables on this page are copies of
the committed files in `outputs/`; nothing here is typed by hand elsewhere. How the numbers are produced:
[ARCHITECTURE.md](ARCHITECTURE.md). Status and next steps: [plan.md](../plan.md).

## Contents

1. [How to regenerate](#1--how-to-regenerate)
2. [Data as used](#2--data-as-used)
3. [Protocol](#3--protocol)
4. [Main table at the 10 % budget](#4--main-table-at-the-10--budget)
5. [Budget sweep](#5--budget-sweep)
6. [Is EgoGuard better than uniform sampling?](#6--is-egoguard-better-than-uniform-sampling)
7. [Ablation](#7--ablation)
8. [Retrieval and last-seen questions](#8--retrieval-and-last-seen-questions)
9. [Privacy stress test](#9--privacy-stress-test)
10. [Building-block experiments](#10--building-block-experiments)
11. [Efficiency and storage](#11--efficiency-and-storage)
12. [Headset loopback test](#12--headset-loopback-test)
13. [What the numbers say](#13--what-the-numbers-say)
14. [Result files](#14--result-files)
15. [Known issues](#known-issues)

## 1 · How to regenerate

| Tables | Written by | Needs |
|---|---|---|
| Selection, evaluation, statistics, ablation | Notebook 04, then notebook 05 | Features from notebook 03 |
| Privacy stress test | Notebook 06 | Dataset videos, toolkit |
| Retrieval, last-seen accuracy, demo | Notebook 07 | Features, `weights.json` from notebook 04 |
| Latency per stage | Notebook 03 | Timing files of the extraction |
| Blur and motion experiments | Notebook 02 | Features of the pilot clips |

Run the notebooks in the order given in [SETUP.md](SETUP.md#4--run-the-pipeline). After a change, compare the
new `outputs/findings.txt` with the old one.

## 2 · Data as used

Charades-Ego, first-person videos, sample-mode download (283 videos). Source: saved outputs of notebooks 03 and 04.

| Split | Usable clips | People | Hours | Interaction events | Clips with features at the last saved run |
|---|---|---|---|---|---|
| train | 177 | 34 | 1.55 | 1,715 | 47 |
| validation | 42 | 9 | 0.34 | 342 | 29 |
| test | 63 | 15 | 0.49 | 619 | 63 |
| total | 282 | 58 | 2.37 | 2,676 | 139 |

The **test set** of all tables below: 63 clips, 3,554 sampled frames (22–114 per clip, mean 56), 619 annotated
interactions (2–24 per clip), 36 object types queried. Event lengths: 18 events under 3 s, 278 from 3 to 8 s,
323 over 8 s.

The official Charades-Ego test split has 846 clips and 28 people; the numbers here are a pilot on about 7 % of it.

## 3 · Protocol

- **Budget unit:** share of the frames sampled at 2 fps. Budgets 2 %, 5 %, 10 %, 20 %.
- **Evidence recall:** share of annotated interaction events with at least one kept frame inside their interval.
  *Sharp* evidence recall also requires the kept frame to be sharp (Laplacian variance above the 20th percentile of
  training frames).
- **Reference:** the full privacy-screened memory (every eligible frame). **Recall loss** = reference − method.
- **Hypothesis H1:** at a 10 % budget, recall loss of at most 5 percentage points.
- **Retrieval R@1 / R@3:** the text query "a photo of a {object}" against the kept frames' masked embeddings; a hit
  if a top-K frame lies within ±1 s of an interaction with that object.
- **Statistics:** 95 % bootstrap confidence intervals over clips (2,000 resamples) for the difference to uniform
  sampling, and a paired Wilcoxon signed-rank test on per-clip recall.
- **Tuning:** score weights, α and the blur threshold are fitted on train; the final selector is chosen on
  validation; test is reported once. The final selector is **EgoGuard (tuned weights)**.

## 4 · Main table at the 10 % budget

Source: `outputs/table_main_10pct.csv` (rounded).

| Method | Frames kept | Evidence recall | Recall loss | Sharp-evidence recall | R@1 | R@3 |
|---|---|---|---|---|---|---|
| Uniform | 9.6 % | **94.2** | **4.5** | 87.7 | **71.1** | 90.9 |
| Random (5 seeds) | 9.9 % | 82.7 | 16.0 | 78.5 | 67.7 | 86.7 |
| Shot boundary | 9.9 % | 76.3 | 22.5 | 68.7 | 64.7 | 82.9 |
| K-means on embeddings | 9.9 % | 89.8 | 8.9 | 83.4 | 69.3 | 90.5 |
| Novelty only | 9.9 % | 86.8 | 12.0 | 80.0 | 67.2 | 87.2 |
| EgoGuard (default weights) | 9.9 % | 92.6 | 6.1 | 89.0 | 64.7 | 90.5 |
| **EgoGuard (tuned weights)** | 9.9 % | 91.3 | 7.4 | **90.6** | 66.1 | **92.0** |
| EgoGuard (learned selector) | 9.9 % | 93.7 | 5.0 | 84.0 | 69.3 | 89.6 |
| Full privacy-screened memory | 87.8 % | 98.7 | 0.0 | 96.9 | 70.1 | 85.3 |

![Evidence recall and sharp-evidence recall against the share of frames kept](../outputs/recall_vs_budget.png)

## 5 · Budget sweep

Source: `outputs/summary_by_method_budget.csv`. Evidence recall / sharp-evidence recall, in percent.

| Budget | Uniform | K-means | EgoGuard (tuned) | EgoGuard (learned) | Full memory |
|---|---|---|---|---|---|
| 2 % | 52.2 / 43.8 | 44.6 / 38.6 | 37.5 / 37.5 | 44.1 / 35.1 | 98.7 / 96.9 |
| 5 % | 80.5 / 73.5 | 72.9 / 66.7 | 72.7 / 72.5 | 77.1 / 64.8 | 98.7 / 96.9 |
| 10 % | 94.2 / 87.7 | 89.8 / 83.4 | 91.3 / 90.6 | 93.7 / 84.0 | 98.7 / 96.9 |
| 20 % | 98.1 / 93.5 | 97.3 / 92.9 | 96.8 / 95.0 | 98.1 / 93.9 | 98.7 / 96.9 |

## 6 · Is EgoGuard better than uniform sampling?

Source: `outputs/stats_vs_uniform.csv`. Difference of EgoGuard (tuned weights) to uniform sampling, in percentage
points; negative means EgoGuard is lower.

| Budget | Metric | Difference | 95 % CI | Wilcoxon p | Significant |
|---|---|---|---|---|---|
| 2 % | Evidence recall | −14.7 | −21.6 to −7.8 | 0.00001 | yes, EgoGuard lower |
| 2 % | Sharp-evidence recall | −6.3 | −14.4 to +2.4 | 0.12 | no |
| 5 % | Evidence recall | −7.8 | −13.2 to −2.3 | 0.004 | yes, EgoGuard lower |
| 5 % | Sharp-evidence recall | −1.0 | −6.6 to +4.4 | 0.81 | no |
| 10 % | Evidence recall | −2.9 | −5.9 to 0.0 | 0.15 | no |
| 10 % | Sharp-evidence recall | +2.9 | −1.5 to +8.2 | 0.55 | no |
| 20 % | Evidence recall | −1.3 | −2.9 to +0.2 | 0.48 | no |
| 20 % | Sharp-evidence recall | +1.5 | −0.9 to +4.2 | 0.37 | no |

The same file contains the comparisons for the default weights, the learned selector, "novelty only" and k-means.
Per clip at the 10 % budget (from `outputs/per_clip_results.csv`): EgoGuard (tuned) has a higher evidence recall
than uniform in 8 clips, a lower one in 15 clips, and the same in 40 clips.

## 7 · Ablation

Source: `outputs/table_ablation.csv`. Sharp-evidence recall when one part of EgoGuard (tuned weights) is removed.

| Variant | Sharp recall at 5 % | Sharp recall at 10 % | Change at 10 % |
|---|---|---|---|
| EgoGuard (tuned weights) | 72.5 | 90.6 | – |
| No novelty N | 75.9 | 90.5 | −0.2 |
| No motion M | 72.9 | 90.3 | −0.3 |
| No interaction O | 72.5 | 90.6 | 0.0 |
| No quality Q | 66.9 | 85.8 | **−4.8** |
| No safeguard | 72.7 | 90.6 | 0.0 |
| No MMR | 71.9 | 90.5 | −0.2 |
| Equal-time strata (α = 1) | 73.7 | 90.3 | −0.3 |
| Greedy, no strata (first version) | 65.3 | 86.3 | **−4.4** |

The tuned weights stored in `Codes/cache/weights.json` are N 0.2, M 0.1, **O 0.0**, Q 0.7, so "no O" is identical
to the full model in this run.

## 8 · Retrieval and last-seen questions

R@1 and R@3 are in the main table. Last-seen accuracy at the 10 % budget
(source: `outputs/table_last_seen.csv`, 317 queries):

| Memory | Correct | Unsupported answer | Abstained |
|---|---|---|---|
| Uniform | **20.2** | **6.0** | 73.8 |
| EgoGuard (tuned weights) | 15.8 | 11.0 | 73.2 |

The abstention threshold τ = 0.143 (`Codes/cache/retrieval_tau.json`) is chosen on validation clips so that at most
10 % of questions about absent objects get an answer.

## 9 · Privacy stress test

Source: `outputs/table_privacy.csv` and `outputs/privacy_stress_results.csv` (notebook 06). 120 real egocentric
test frames with a planted fake document (51) or phone screen (69), random perspective warp, size and position.

| Strategy | Secrets protected | Text pixels masked | Card area masked | Mask IoU | Over-masking | Frames rejected | Characters readable after |
|---|---|---|---|---|---|---|---|
| **Opaque + 15 % dilation (ours)** | 96.7 % | 99.4 % | 44.9 % | 0.28 | 14.8 % | 10.0 % | **0.0 %** |
| Opaque, no dilation | 96.7 % | 99.4 % | 33.3 % | 0.24 | 9.1 % | 4.2 % | 0.0 % |
| Strong blur (σ = 6) + dilation | 96.7 % | 99.4 % | 44.9 % | 0.28 | 14.8 % | 10.0 % | 0.0 % |
| Light blur (σ = 2) + dilation | 96.7 % | 99.4 % | 44.9 % | 0.28 | 14.8 % | 10.0 % | 27.3 % |
| Pixelate + dilation | 96.7 % | 99.4 % | 44.9 % | 0.28 | 14.8 % | 10.0 % | 0.1 % |

- A secret counts as protected when at least 90 % of its text pixels are masked. "Characters readable after" is the
  share of the planted characters that OCR still reads from the redacted image.
- Documents: 100 % protected (51 of 51). Phone screens: 94.2 % (65 of 69).
- All five strategies share the same detectors, so protection differs only where the fill leaks (light blur).
- **This is an upper bound.** The planted cards are cleaner than real documents (no glare, no motion blur), and
  **faces are not measured at all** because the dataset has no face annotations.

What the gate does on real frames (saved output of notebook 06, pilot test clips): 12.4 % of frames with a detected
face, 28.9 % with an *uncertain* face, 10.6 % with a screen or book, 4.9 % with text; 12.2 % of frames rejected
because more than half would be masked. `outputs/privacy_real_examples.png` shows that many "face?" boxes are weak
false positives on hands and objects.

## 10 · Building-block experiments

Source: `outputs/table_blur_detection.csv` (notebook 02). 200 sharp frames and synthetic blurred copies; threshold
chosen on one half, tested on the other.

| Feature | ROC-AUC | Precision | Recall | F1 |
|---|---|---|---|---|
| Laplacian variance (log) | **0.938** | 0.829 | 0.920 | 0.872 |
| FFT high-frequency ratio | 0.770 | 0.681 | 0.960 | 0.797 |
| Combined (z-sum) | 0.937 | – | – | – |

Motion compensation (saved output of notebook 02): the residual motion is **not** higher on frames where a hand
touches an object (AUC 0.36; raw motion 0.50). Flow between frames 0.5 s apart at 160 px is too noisy, and people
hold the camera steadier while handling things.

## 11 · Efficiency and storage

Latency per sampled frame (source: `outputs/latency_ms_per_frame.csv`, notebook 03, CPU):

| Stage | ms per frame |
|---|---|
| MobileCLIP embeddings | 224.3 |
| OCR text detection | 161.7 |
| YOLO11n + ByteTrack | 69.8 |
| Hands and faces (MediaPipe) | 23.5 |
| Motion (Farnebäck flow + homography) | 21.6 |
| Quality (Laplacian + FFT) | 2.6 |
| Privacy mask | 1.3 |
| **Total** | **504.9** |

The saved notebook output from a 4-core Linux machine (two workers with two threads each) measured about 1,012 ms
per frame. At 2 fps the real-time budget is 500 ms per frame.

Storage (saved output of notebook 05): a redacted JPEG is about 9–14 KB, so the full memory needs roughly 65–96 MB
per recorded hour and the 10 % memory about 6–10 MB, plus 1 KB per frame for the 512-dimensional embedding.

## 12 · Headset loopback test

Source: saved outputs of notebooks 08 and 09. No Raspberry Pi was involved: a 110-second video built from four
test clips was fed to notebook 08 as if it came from the camera, on a 4-core x86 computer.

| Quantity | Value |
|---|---|
| Frames captured / dropped as blurry / processed | 221 / 16 / 205 |
| Frames kept in memory | 21 (10.2 %) |
| Headset side (quality, detectors, masks, JPEG) | about 93 ms per frame |
| Laptop side (embedding, tracking, hands) | 290 ms per frame |
| Frames with a face masked / a screen masked / text masked | 24 / 11 / 1 |
| Mean masked area | 13.0 % |
| Frames not eligible | 5 |

The session had no ground truth, so this tests the chain, not the accuracy. Measured numbers from a real Pi 5
(latency, power, heat) do not exist yet.

## 13 · What the numbers say

1. **Uniform sampling is the strongest method for plain evidence recall**, at every budget. EgoGuard with tuned
   weights is the best on sharp evidence (+2.9 points at 10 %) and R@3 (+1.1), but the difference is not
   statistically significant.
2. **H1 is not met by any EgoGuard variant** (loss 5.0–7.4 points at 10 %); uniform sampling meets it (4.5).
3. **Only the quality cue matters.** Removing N, M, O, MMR or the safeguard changes the result by at most
   0.3 points; removing Q costs 4.8. Tuning set the weight of O to zero. In effect the method is "the sharpest
   frame per time slot".
4. **The pilot cannot show an advantage for adaptive selection.** Clips are about 30 s long, about 84 % of sampled
   frames lie inside an annotated interaction and only 18 of 619 test events are shorter than 3 s, so evenly
   spaced frames are close to optimal by construction.
5. **Redaction works on synthetic text** and fails only when both the OCR detector and the object detector miss
   the planted screen. **Faces are unmeasured**, and the "uncertain face" class fires often on hands and objects.
6. **The question-answering memory abstains in about three quarters of the queries** for both memories.

What would change the picture: long recordings with idle stretches (Ego4D, own headset sessions), a stronger
interaction cue, real privacy ground truth, and a clean full-dataset run. See [plan.md](../plan.md).

## 14 · Result files

All in `outputs/`.

| File | Written by | Content |
|---|---|---|
| `table_main_10pct.csv` | 05 | Main table at the 10 % budget |
| `summary_by_method_budget.csv` | 05 | Every method and ablation at every budget |
| `per_clip_results.csv` | 05 | Per-clip metrics (5,103 rows) |
| `stats_vs_uniform.csv` | 05 | Differences to uniform with bootstrap CIs and Wilcoxon p |
| `table_ablation.csv`, `ablation.png` | 05 | Ablation of the tuned selector |
| `recall_vs_budget.png` | 05 | Recall against budget |
| `table_last_seen.csv`, `retrieval_threshold.png` | 07 | Last-seen accuracy and the abstention threshold |
| `table_privacy.csv`, `privacy_stress_results.csv` | 06 | Privacy stress test (summary and per image) |
| `privacy_synthetic_examples.png`, `privacy_before_after.png`, `privacy_real_examples.png` | 06 | Privacy figures |
| `table_blur_detection.csv`, `blur_detection_roc.png`, `fft_sharp_vs_blur.png`, `motion_compensation.png`, `cv_representation.png`, `detection_tracking_examples.png` | 02 | Building-block experiments |
| `latency_ms_per_frame.csv`, `latency.png` | 03 | Latency per stage |
| `scores_timeline_example.png`, `tuned_weights.png`, `learned_selector_coefficients.png` | 04 | Selection figures |
| `egoguard_hud_demo.mp4`, `hud_still_30.jpg`, `hud_still_72.jpg`, `memory_contact_sheet.png`, `hud_answer_*.png` | 07 | Demo video and answer cards |
| `full_run.log` | – | Log of the last automated full run (two lines) |

Figures contain still frames of Charades-Ego. The licence allows still images in academic work; the repository is
private. Do not upload videos.

## Known issues

Found during the documentation review on 15 December 2026. Until they are fixed, read the numbers as preliminary.

1. **The saved notebook outputs and the CSV tables come from different runs.** `Codes/cache/weights.json`
   (N 0.2, M 0.1, O 0.0, Q 0.7) matches the committed CSV tables. The saved outputs of notebooks 04, 05, 07 and 09
   show a run with weights (0.1, 0.0, 0.2, 0.7) and slightly different numbers: evidence recall 89.3 % for the tuned
   selector at 10 % (−4.8 points against uniform, p = 0.005), sharp recall 87.1 %. The conclusions are the same
   in both runs. Fix: one clean end-to-end run so that notebooks, CSV files and README agree.
2. **Pilot scale.** Only the sample-mode download was used (63 test clips of 846), and at the last saved run the
   features existed for 47 of 177 training and 29 of 42 validation clips.
3. **Detector statistics differ between saved outputs.** Notebook 03 reports a detected face in 28.3 % of test
   frames, notebook 06 in 12.4 %. Reconcile in the clean re-run.
4. **Generated files that are not committed:** `table_validation.csv`, `findings.txt`,
   `table_dataset_splits.csv`, `table_detector_summary.csv`, the headset outputs (`headset_latency.png`,
   `headset_hud_final.jpg`, `headset_session/`) and the extraction logs.
5. **No face ground truth and no on-device measurements** (sections 9 and 12).
6. **`Codes/cache/clip_list.csv` is the 123-clip pilot list**, not the list of the 282-clip sample.
