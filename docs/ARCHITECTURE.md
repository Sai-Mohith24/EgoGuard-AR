# Architecture

How EgoGuard-AR is built: the stages of the offline pipeline, the algorithms, the live headset design, the
configuration and the files the notebooks exchange. For installing and running: [SETUP.md](SETUP.md). For the
numbers: [RESULTS.md](RESULTS.md).

## Contents

1. [Design principles](#1--design-principles)
2. [Offline pipeline](#2--offline-pipeline)
3. [Stages in detail](#3--stages-in-detail)
4. [Budgeted selection](#4--budgeted-selection)
5. [Metrics](#5--metrics)
6. [Live headset design](#6--live-headset-design)
7. [Configuration reference](#7--configuration-reference)
8. [Data flow between notebooks](#8--data-flow-between-notebooks)
9. [Design decisions and their reasons](#9--design-decisions-and-their-reasons)
10. [Known limitations](#10--known-limitations)

## 1 · Design principles

- **Privacy is a gate, not a score.** Sensitive regions are removed before anything is scored, stored or sent.
  A frame that would be mostly masked is rejected and can never be selected.
- **The budget unit is the sampled frame.** Video is sampled at 2 fps; "keep 10 %" means 10 % of these samples.
- **Interpretable cues.** Four explicit cues (novelty, motion, interaction, quality) with weights that can be
  read, tuned and ablated.
- **Raw is transient.** Only masked images and embeddings of masked images are stored. On the headset the raw
  frame never leaves the device.
- **Honest protocol.** Split by person; fit on train, choose on validation, report test once.

## 2 · Offline pipeline

```mermaid
flowchart LR
    V["Video<br/>sampled at 2 fps"] --> Q["Quality Q<br/>Laplacian · FFT · exposure"]
    V --> M["Motion M<br/>flow minus camera motion"]
    V --> N["Novelty N<br/>MobileCLIP embedding"]
    V --> O["Interaction O<br/>YOLO11 + ByteTrack · hands"]
    V --> G["Privacy gate<br/>faces · screens · text"]
    G -- "masked frame" --> EM["E_mem<br/>embedding of the masked frame"]
    N --> ER["E_raw<br/>embedding of the raw frame"]
    Q --> S["S(t) = w1·N + w2·M + w3·O + w4·Q"]
    M --> S
    O --> S
    N --> S
    G -- "eligible" --> K["Selection under budget"]
    S --> K
    ER --> K
    K --> MEM["Redacted memory<br/>JPEG · E_mem · time"]
    EM --> MEM
    MEM --> R["Text query<br/>answer or abstain"]
```

Notebook 03 (with its workers 03w) runs the whole front-end once per clip and caches the results. Notebooks 04–07
then work only on the cache, which is why they run in minutes.

## 3 · Stages in detail

All functions live in `Codes/notebooks/01_common_toolkit.ipynb`.

### 3.1 Frame sampling

The video is decoded once, sequentially. The frame nearest to every 1/`sample_fps` seconds is kept (index and
timestamp are recorded). A typical 30-second clip gives about 60 sampled frames.

### 3.2 Quality Q

Computed on the grey image resized to a long side of 256 px.

| Feature | Definition | CV concept |
|---|---|---|
| `lap_var` | Variance of the Laplacian (a second-derivative filter that responds to edges) | Spatial filtering. Sharp images have strong edges and a high variance; blur lowers it |
| `fft_hf` | 1 − (log-magnitude of the 2-D FFT inside a small square around the centre) / (total log-magnitude); square radius 8 % of the short side | Frequency domain. Blur is a low-pass filter: it removes high spatial frequencies |
| `dark`, `bright` | Fraction of pixels below 16 and above 240 | Histogram |

`Q = clip(0.6·robust01(log(1 + lap_var)) + 0.4·robust01(fft_hf) − 1.5·(dark + bright), 0, 1)`, where `robust01`
scales a feature to 0–1 per clip using its 5th and 95th percentiles.

### 3.3 Motion M

On a head-mounted camera everything moves when the head turns, so raw optical flow mostly measures head motion.

1. Dense optical flow (Farnebäck) between consecutive sampled frames, at a long side of 160 px.
2. One homography H is fitted to the flow with RANSAC (1.5 px): this is the camera motion.
3. Residual flow = measured flow − flow predicted by H. Large residuals are independent motion (hands, objects).
4. `residual_motion` = mean of the top 10 % of residual magnitudes, divided by the image diagonal. Also stored:
   `global_motion` (median flow magnitude) and `inlier_ratio`.

`M = robust01(residual_motion)`.

### 3.4 Embeddings and novelty N

MobileCLIP-B (LT) maps an image and a sentence into the same 512-dimensional space. The weights are loaded from
the TorchScript file `mobileclip_blt.ts` (published by Ultralytics); the image-encoder weights are copied into the
identical `open_clip` architecture because the TorchScript image branch has no callable forward. Portrait frames
are letterboxed to a square before resizing to 224 × 224, so the hands at the bottom are not cut off.

- `E_raw`: embedding of the raw frame. Used for novelty and for redundancy between frames. Transient.
- `E_mem`: embedding of the **masked** frame. The only embedding that is stored.
- `N_raw(t) = 1 − max cosine similarity to the previous 4 sampled frames` (2 s); `N = robust01(N_raw)`.

### 3.5 Perception: objects, tracks and hands

- **Objects and tracks:** YOLO11n (COCO, 80 classes) at 480 px with ByteTrack. Every detection stores its class,
  score, box and track id. Tracks appearing or disappearing hint that something changed.
- **Hands:** MediaPipe HandLandmarker (up to two hands, 21 landmarks each). The landmarks are turned into a hand
  box, padded by 10 %.
- **Interaction parts for one frame:** `hand_present` (highest hand score), `contact` (twice the largest overlap
  of a hand box with a non-person object box, divided by the smaller box, capped at 1), `track_change` (share of
  track ids that appeared or disappeared).

`O_raw = 0.35·hand_present + 0.40·contact + 0.25·track_change`, and `O = 0.5·robust01(O_raw) + 0.5·clip(O_raw, 0, 1)`
so that the absolute level is kept as well as the per-clip scaling.

### 3.6 Privacy gate

1. **Detect.** Faces (MediaPipe BlazeFace), screens and documents (YOLO classes `tv`, `laptop`, `cell phone`,
   `book` with a score of at least 0.35), text lines (RapidOCR text detector).
2. **Threshold faces.** A face with a score of at least 0.5 is a face. A score between 0.3 and 0.5 is an
   *uncertain* face and is masked as well ("when in doubt, mask").
3. **Grow.** Every box is enlarged by 15 % on each side. The previous frame's boxes are added (one-frame temporal
   propagation) to cover a detector miss.
4. **Paint.** The mask is filled with an opaque dark grey (40, 40, 40). Blur and pixelation exist only for the
   comparison in notebook 06.
5. **Decide.** The frame is *eligible* if at most 50 % of its area is masked. Ineligible frames can never be
   selected.

### 3.7 Per-frame table

For every sampled frame, one row with: `vid, k, frame, t`; quality (`lap_var, fft_hf, mean_int, dark, bright`);
motion (`global_motion, residual_motion, inlier_ratio`); interaction (`hand_present, contact, track_change,
n_hands, n_objects`); privacy (`n_faces, n_screens, n_text, mask_area, uncertain, eligible`); and the JSON columns
`objects`, `hands`, `privacy_boxes`. The normalised scores `N, M, O, Q` are added when the table is loaded.

### 3.8 Learning the cues

- **Tuned weights:** a grid search over all 286 weight vectors on a 0.1 grid with `w1 + w2 + w3 + w4 = 1`, then
  α ∈ {0, 0.25, 0.5, 0.75, 1}, both on training clips and sharp-evidence recall at 5 % and 10 %.
- **Learned selector:** logistic regression, gradient-boosted trees or a small MLP predict `P(frame shows an
  interaction)` from 13 features (the four scores, their parts, ±2-frame context averages and the position in the
  clip). The probability replaces `S(t)` in the same selection. Labels are event-weighted so that a short event
  counts as much as a long one.

## 4 · Budgeted selection

Every selector gets the same budget `k = round(fraction × number of sampled frames)` (at least 1) and may pick
only eligible frames.

**EgoGuard selector**

1. `S(t) = w1·N + w2·M + w3·O + w4·Q`.
2. **Content-adaptive time strata.** Activity `a(t) = α·mean(S) + (1−α)·S(t)`. The clip is cut into `k` pieces
   that each hold the same amount of cumulative activity, so busy moments get short pieces (more frames) and
   static moments get long ones. `α = 1` gives equal-time pieces, which is uniform sampling.
3. **Best frame per stratum.** The eligible frame with the highest `S(t) − λ·(highest cosine similarity to frames
   already kept)`, λ = 0.3 (MMR: relevant, but not a near-duplicate).
4. **Fill.** Strata without an eligible frame are filled greedily with a minimum gap of 1.5 s.
5. **Short-interaction safeguard.** A run of at most 3 s with `O ≥ 0.5` and no kept frame replaces its nearest kept
   frame if the replacement scores higher and lies within 12 s.

**Baselines**

| Baseline | Rule |
|---|---|
| Uniform | Evenly spaced positions over the clip, each snapped to the nearest eligible frame |
| Random (5 seeds) | Uniformly random eligible frames |
| Shot boundary | The `k` eligible frames with the largest embedding change from the previous frame |
| K-means | `k` clusters of the eligible raw embeddings; the frame nearest to each centroid |
| Novelty only | Greedy on `N` with the minimum gap and MMR |
| Greedy v1 (ablation) | Greedy on `S(t)` with the minimum gap, MMR and the safeguard; the team's first selector |
| Full memory | Every eligible frame (the reference, 100 % budget) |

## 5 · Metrics

| Metric | Definition |
|---|---|
| Evidence recall | Share of annotated interaction events that have at least one kept frame inside their interval |
| Sharp-evidence recall | The same, but the kept frame must also be sharp (Laplacian variance above the 20th percentile of training frames) |
| Recall loss | Reference (full privacy-screened memory) minus method, in percentage points |
| Redundancy | Mean, over kept frames, of the highest cosine similarity to another kept frame |
| Retrieval R@1, R@3 | Query "a photo of a {object}" against the kept frames' masked embeddings; a hit if a top-K frame lies within ±1 s of an interaction with that object |
| Last-seen accuracy | The newest kept frame above the threshold τ answers; correct, unsupported (wrong frame) or abstained |
| Privacy | Sensitive-region recall (at least 90 % of the planted text pixels masked), text-pixel coverage, mask IoU, over-masking, residual exposure (characters OCR can still read) |
| Efficiency | Milliseconds per sampled frame per stage; kilobytes per redacted JPEG |

Statistics: 95 % bootstrap confidence intervals over clips (2,000 resamples) for the difference to uniform
sampling, and a paired Wilcoxon signed-rank test on per-clip recall.

## 6 · Live headset design

The split follows the privacy rule: the device that owns the camera runs the privacy gate.

```mermaid
flowchart LR
    CAM["Camera Module 3 Wide<br/>640 × 480, 2 fps"] --> PI["Raspberry Pi 5<br/>quality + motion → drop blurry frames<br/>faces + screens + text → opaque masks"]
    PI -- "JSON: masked JPEG (base64) + scores" --> LAP["Laptop<br/>MobileCLIP novelty · YOLO + hands<br/>selection every 20 s at 10 %"]
    LAP --> HUD["HUD page on port 8765<br/>live view · memories · question box"]
```

**Headset (notebook 08, on the Pi).** For every frame: quality and motion on a small grey copy; drop the frame if
the Laplacian variance is below half the sharp threshold; detect faces (BlazeFace, else OpenCV YuNet, else a Haar
cascade), screens and documents (YOLO11n as ONNX at 320 px, decoded with non-maximum suppression in the notebook)
and text (RapidOCR on every second frame, boxes carried forward); apply the same `privacy_regions` and
`apply_mask` as the offline pipeline; encode a JPEG; send it in a background thread. The raw frame is deleted right
after masking. Masked frames are also saved on the Pi.

**Laptop (notebook 09).** A small web server receives the frames (`POST /frame`). A worker thread computes the
remaining features on the masked frame (embedding, YOLO + ByteTrack, hands), builds the same `N, M, O, Q` scores,
and closes a 20-second window every 20 s: `select_egoguard` runs on the window with the weights from notebook 04
and a 10 % budget. The HUD page (`/hud`) shows the latest frame as it left the headset, the newest memories and the
score curve; `/ask?q=keys` answers a question with the threshold τ from notebook 07.

**Differences from the offline pipeline**

| | Offline | Live |
|---|---|---|
| Novelty | From raw embeddings | From masked embeddings (the raw frame never reaches the laptop) |
| Selection | Whole clip | 20-second windows, so the memory is at most 20 s behind |
| Normalisation | Per clip | Over all frames received so far in the session |
| Interaction O | YOLO at 480 px with tracking on raw frames | On masked frames |
| Text detection | Every frame | Every second frame on the Pi |

**Loopback mode.** With `EGO_LOOPBACK=1` (the default), notebook 09 builds a two-minute video from four held-out
test clips, starts notebook 08 on it as if it were the camera, and runs the whole chain on one machine.

## 7 · Configuration reference

`CFG` in notebook 01 is the single source of defaults.

| Key | Default | Meaning |
|---|---|---|
| `sample_fps` | 2.0 | Sampled frames per second (the budget unit) |
| `analysis_side` | 256 | Long side used for quality and motion maths |
| `novelty_window` | 4 | Compare with the previous 4 sampled frames |
| `min_gap_s` | 1.5 | Minimum spacing between two kept frames |
| `mmr_lambda` | 0.3 | Redundancy penalty against frames already kept |
| `short_event_s` | 3.0 | Length of a "short interaction" |
| `safeguard_share` | 0.5 | Maximum share of the budget the safeguard may take |
| `face_conf` | 0.5 | Face above this score |
| `face_uncertain` | 0.3 | Uncertain face between this value and `face_conf` (still masked) |
| `reject_uncertain` | False | Reject frames with an uncertain face (off: about 30 % of frames have a weak false-positive face) |
| `screen_conf` | 0.35 | YOLO score for `tv`, `laptop`, `cell phone`, `book` |
| `mask_dilate` | 0.15 | Box growth per side |
| `reject_mask_area` | 0.5 | Reject a frame above this masked fraction |

Budgets: `[0.02, 0.05, 0.10, 0.20]`. Default weights `(0.35, 0.20, 0.30, 0.15)` in the order N, M, O, Q.

Changing a value that affects extraction (sampling rate, analysis size, thresholds, dilation) requires re-running
notebook 03. Environment variables are listed in [agent.md](../agent.md#6--configuration).

## 8 · Data flow between notebooks

```mermaid
flowchart LR
    D["Charades-Ego videos"] --> E["03 + 03w<br/>features per clip"]
    E --> C["cache/features<br/>pkl · npz · timing"]
    C --> S["04 selection<br/>weights.json · selections_test.pkl"]
    C --> V["05 evaluation<br/>tables · statistics"]
    S --> V
    C --> P["06 privacy stress test"]
    C --> R["07 demo + retrieval<br/>retrieval_tau.json"]
    S --> R
    H["08 headset capture"] -- "masked frames" --> M["09 live memory + HUD"]
    R --> M
```

| File (in `Codes/cache/`) | Written by | Read by | Content |
|---|---|---|---|
| `clip_list.csv` | 03 | 03, 03w, 04, 05, 07, 09 (02 and 06 use the pilot list) | `id, subject, scene, length, split, official, n_events, objects, script` |
| `features/<vid>.pkl` | 03w | 01 (`load_db`), 06 | The per-frame table of section 3.7 |
| `features/<vid>.npz` | 03w | 01 | `E_raw`, `E_mem` (512-D, float16) |
| `features/<vid>.timing.json` | 03w | 03 | Seconds per stage |
| `weights.json` | 04 | 05, 07, 09 | `w_tuned` (order N, M, O, Q), `alpha`, `w_default`, `final_method`, `best_learned` |
| `thresholds.json` | 04 | 05, 08 | `sharp_lap_thr` |
| `learned_selector.pkl` | 04 | – | Fitted models, feature list, best model name |
| `selections_test.pkl` | 04 | 05 | Kept frame indices per method, budget and clip |
| `retrieval_tau.json` | 07 | 09 | `tau` |

## 9 · Design decisions and their reasons

| Decision | Reason |
|---|---|
| Time strata instead of pure greedy selection | The first selector picked frames greedily by `S(t)`. On the first 20 clips it lost to uniform sampling (68 % against 80 % evidence recall at a 5 % budget) because its picks clustered in busy moments while the annotated actions are spread over the whole clip. The strata keep uniform's coverage and add content awareness; the greedy version stays as an ablation |
| Mask uncertain faces instead of rejecting the frame | The proposal suggested rejecting such frames. About 30 % of Charades-Ego frames contain a weak (0.3–0.5) false-positive face, so rejecting would discard a lot of evidence; masking costs a small area |
| Opaque masks instead of blur | Blurred text can often still be read. Notebook 06: after a light blur (σ = 2) OCR still read 27 % of the planted characters; after opaque masking 0 % |
| Privacy gate before the selection | Privacy is a constraint. A rejected frame is removed from the candidate set; the selector chooses among the remaining frames under the same budget |
| Sampled frames as the budget unit | Makes "10 %" independent of the frame rate of the video and the same for every method |
| Split by person | The same person in the same flat would otherwise appear in train and test, and the test score would be too optimistic |

## 10 · Known limitations

- **No ground truth for faces.** The privacy stress test plants documents and phone screens; face-masking recall
  has to be measured on the team's own annotated recordings.
- **BlazeFace is a short-range face model.** Bystanders at a distance may be missed; SCRFD or EgoBlur are stronger.
- **Synthetic documents are cleaner than real ones** (no glare, no motion blur), so the stress-test numbers are an
  upper bound on real-world recall.
- **COCO has no classes for many household objects** (towel, broom), so hand presence and hand–object contact are
  both needed, and the interaction cue fires on only a small share of frames.
- **Residual motion is uninformative at 2 fps.** Notebook 02: the residual is not higher on hand–object contact
  frames (AUC 0.36); flow between frames 0.5 s apart is too noisy.
- **Charades-Ego clips are short** (about 30 s) and actions are long and overlapping, which makes evenly spaced
  frames a strong baseline. Long recordings are the real test for adaptive selection.
- **The live pipeline is not evaluated with ground truth yet** and differs from the offline one (section 6).
