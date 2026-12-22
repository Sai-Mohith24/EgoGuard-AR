# EgoGuard-AR

**Privacy-aware egocentric computer vision and adaptive visual memory for smart glasses**

CV & IP semester project, Sem 6 — Enku Sai Mohith, K. Pushpak Siva Sai.

<p align="center"><img src="Hardware/CAD/v3_compact/renders/01_hero.png" alt="EgoGuard-AR compact glasses (CAD, version 3)" width="560"></p>

**Status: working research prototype.** The offline pipeline, the synthetic privacy stress test, the HUD demo and
a laptop loopback test of the headset software are implemented and documented with saved outputs. The
Raspberry Pi 5 headset is designed in CAD (versions 1–3) but not built yet, and every number on this page is a
preliminary result from a 63-clip pilot of Charades-Ego.

## Contents

1. [What it is](#1--what-it-is)
2. [Objectives](#2--objectives)
3. [Features](#3--features)
4. [How it works](#4--how-it-works)
5. [Architecture](#5--architecture)
6. [Results so far](#6--results-so-far)
7. [Prerequisites](#7--prerequisites)
8. [Getting started](#8--getting-started)
9. [Notebook guide](#9--notebook-guide)
10. [Headset and CAD](#10--headset-and-cad)
11. [Data, licences and responsible recording](#11--data-licences-and-responsible-recording)
12. [Roadmap](#12--roadmap)
13. [Documentation](#13--documentation)
14. [Contributing](#contributing)
15. [Acknowledgements](#acknowledgements)
16. [Citation](#citation)

## 1 · What it is

A camera on a pair of glasses sees what the wearer sees, all day. Keeping all of it would be wasteful, and it
would record bystanders, screens and documents that were never meant to be stored.

EgoGuard-AR is a small visual memory that keeps only a few keyframes (for example 10 %) of a first-person video,
chosen to preserve evidence of what the wearer did. Every frame is stored only after a **hard privacy gate** has
painted faces, screens and text opaque. Each sampled frame is scored for novelty, motion, hand–object interaction
and image quality. The kept frames form a searchable, redacted memory, and a HUD answers questions such as
*"Where did I last see my keys?"*, or says that it is not sure. The privacy gate is designed to run on the
wearable itself, so that unmasked images never leave the headset.

## 2 · Objectives

| # | Objective | How it is measured |
|---|---|---|
| O1 | **Budgeted memory.** Keep at most 10 % of the frames (sampled at 2 fps) and lose at most 5 percentage points of evidence recall compared with the full privacy-screened memory (hypothesis H1). | Evidence recall, sharp-evidence recall, recall loss |
| O2 | **Privacy as a hard constraint.** No face, screen, document or text pixels are ever stored or sent. | Sensitive-region recall, missed-redaction rate, residual exposure (OCR after redaction) |
| O3 | **Searchable memory.** The wearer can ask for an object and gets the last stored frame showing it, or an honest "not sure". | Retrieval R@1/R@3, last-seen accuracy with abstention |
| O4 | **Privacy on the device.** The gate runs on the headset, before anything is transmitted. | Milliseconds per frame on the Raspberry Pi 5, frames dropped |
| O5 | **Understandable building blocks.** Every classical CV concept is implemented explicitly and explained. | Notebooks 01 and 02 (Laplacian, FFT, optical flow, RANSAC, embeddings, detection, tracking, MMR) |

## 3 · Features

- **Four per-frame scores:** novelty (N), camera-compensated motion (M), hand–object interaction (O) and image
  quality (Q), combined into one interpretable score `S(t)`.
- **Budgeted keyframe selection** with content-adaptive time strata, MMR (no near-duplicates) and a safeguard
  for short interactions. Uniform, random, shot-boundary, k-means and novelty-only baselines are included.
- **Hard privacy gate:** faces, screens/documents and text lines are detected, the boxes are enlarged and
  carried one frame forward, then painted opaque. A frame that would be more than half masked is rejected.
- **Redacted visual memory** with text queries ("a photo of a cup") through MobileCLIP, an abstention threshold
  and a "where did I last see …?" HUD.
- **Train / validation / test protocol split by person**, with bootstrap confidence intervals, a Wilcoxon test
  and a full ablation, including the team's own first (greedy) selector.
- **On-device capture software** for the Raspberry Pi 5 (ONNX and MediaPipe detectors, no PyTorch) and a live
  laptop-side memory and HUD, testable without hardware through a loopback mode.
- **Parametric CAD** of three headset designs (head strap, product version, compact everyday glasses).
- **Synthetic privacy stress test:** fake documents and phone screens with known masks, plus an OCR check of what
  can still be read after blur, pixelation or opaque masking.

## 4 · How it works

### 4.1 Pipeline

```mermaid
flowchart LR
    V["First-person video<br/>2 frames per second"] --> Q["Q · quality<br/>Laplacian, FFT, exposure"]
    V --> M["M · motion<br/>optical flow minus camera motion"]
    V --> N["N · novelty<br/>MobileCLIP embedding"]
    V --> O["O · interaction<br/>YOLO11 + hand landmarks"]
    V --> G{"Privacy gate<br/>faces · screens · documents · text"}
    G -- "masked and usable" --> S["Score S(t) = w1·N + w2·M + w3·O + w4·Q"]
    G -- "more than half masked" --> X["Rejected: never stored"]
    Q --> S
    M --> S
    N --> S
    O --> S
    S --> K["Budgeted selection<br/>strata + MMR + safeguard"]
    K --> MEM["Redacted visual memory<br/>JPEG + embedding + timestamp"]
    MEM --> ASK["Where did I last see …?<br/>answer, or abstain"]
```

### 4.2 Per-frame scores

Each cue is scaled to 0–1 per clip with a robust min–max (5th–95th percentile).

| Cue | Computed from | Tool |
|---|---|---|
| **N** novelty | 1 − highest cosine similarity to the previous 4 sampled frames | MobileCLIP-B image embedding (letterboxed to 224 px) |
| **M** residual motion | Mean of the top 10 % of optical-flow magnitude left after removing a RANSAC homography (the head motion) | OpenCV Farnebäck flow + homography |
| **O** interaction | 0.35 × hand present + 0.40 × hand–object contact + 0.25 × track change | YOLO11n + ByteTrack, MediaPipe hands |
| **Q** quality | 0.6 × log Laplacian variance + 0.4 × FFT high-frequency ratio − exposure penalty | OpenCV, NumPy FFT |

### 4.3 Budgeted selection

1. `S(t) = w1·N + w2·M + w3·O + w4·Q` with hand-set weights, weights tuned on the training clips, or a learned
   selector that replaces `S(t)`.
2. **Content-adaptive time strata:** activity `a(t) = α·mean(S) + (1−α)·S(t)`; the clip is cut into *k* pieces of
   equal cumulative activity, so busy moments get more frames (α = 1 gives equal time, like uniform sampling).
3. **Best frame per stratum:** the privacy-approved frame with the highest `S(t) − λ·(highest similarity to frames
   already kept)` (MMR).
4. **Short-interaction safeguard:** a short run of high interaction with no kept frame can replace its nearest kept
   frame.

### 4.4 Privacy gate

1. Detect **faces** (MediaPipe BlazeFace), **screens and documents** (YOLO classes tv, laptop, cell phone, book) and
   **text lines** (RapidOCR).
2. Grow every box by 15 % and add the previous frame's boxes (covers one-frame detector misses).
3. Paint the boxes **opaque**; blurred text can often still be read (see the stress test in notebook 06).
4. Mask uncertain faces too ("when in doubt, mask").
5. Reject a frame if more than 50 % of it would be masked. Only masked images and embeddings of masked images are
   ever stored.

### 4.5 Querying the memory

A question becomes a MobileCLIP text embedding and is compared with the embeddings of the **masked** kept frames.
The newest frame above a threshold τ answers; τ is set on validation clips so that at most 10 % of questions about
absent objects get an answer.

## 5 · Architecture

### 5.1 Two ways to run

| | Offline pipeline (notebooks 00–07) | Live headset (notebooks 08–09) |
|---|---|---|
| Input | Charades-Ego clips or your own recordings | Camera on the Raspberry Pi 5 |
| Where the privacy gate runs | Laptop / desktop | **On the Pi**, before anything leaves the headset |
| Selection | Whole clip at once | Every 20-second window, 10 % budget |
| Embeddings and tracking | Raw frames for novelty, masked frames for the memory | Masked frames only (raw frames never reach the laptop) |
| Output | Tables, figures, statistics, HUD video | Live HUD page and question box in a browser |

```mermaid
flowchart LR
    CAM["Camera Module 3 Wide"] --> PI["Raspberry Pi 5 on the headset<br/>drop blurry frames · faces, screens, text to opaque masks"]
    PI -- "masked JPEG + scores over Wi-Fi" --> LAP["Laptop<br/>novelty, interaction, selection every 20 s, memory"]
    LAP --> HUD["Browser HUD<br/>live view, newest memories, question box"]
```

Details, formulas and configuration reference: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### 5.2 Repository layout

```
EgoGuard-AR/
├── README.md                      this file
├── plan.md                        objectives, status, milestones, schedules, risks
├── agent.md                       working guide for AI coding agents and new contributors
├── CONTRIBUTING.md                workflow and conventions
├── docs/
│   ├── SETUP.md                   prerequisites, installation, full run, troubleshooting
│   ├── ARCHITECTURE.md            pipeline, algorithms, configuration, cache formats
│   ├── RESULTS.md                 evaluation protocol, every result table, known issues
│   └── HARDWARE.md                headset bill of materials, build steps, CAD versions
├── Codes/                         notebooks 00–11, requirements, small cached weights and thresholds
│   ├── notebooks/                 run in order from this folder
│   ├── cache/                     clip list, weights, thresholds (per-frame features are not committed)
│   └── data/own/                  your own recordings (never committed)
├── outputs/                       figures, CSV tables, HUD demo video, run log
├── Hardware/CAD/                  parametric glasses models, STL/STEP exports, renders, v2 and v3 designs
├── Shared Files/                  standalone 3D viewer of the glasses CAD
├── EgoGuard-AR_Implementation_Plan.pdf   project plan (PDF)
└── EgoGuard-AR_Hardware_Prototype_Plan.pdf  headset plan (PDF)
```

## 6 · Results so far

Test split: **63 held-out Charades-Ego clips** (15 people, 3,554 sampled frames, 619 annotated interactions).
Budget 10 % of the frames sampled at 2 fps. Source: `outputs/table_main_10pct.csv`.

| Method | Frames kept | Evidence recall | Sharp-evidence recall | R@1 | R@3 |
|---|---|---|---|---|---|
| Uniform | 9.6 % | **94.2** | 87.7 | **71.1** | 90.9 |
| Random (5 seeds) | 9.9 % | 82.7 | 78.5 | 67.7 | 86.7 |
| Shot boundary | 9.9 % | 76.3 | 68.7 | 64.7 | 82.9 |
| K-means on embeddings | 9.9 % | 89.8 | 83.4 | 69.3 | 90.5 |
| Novelty only | 9.9 % | 86.8 | 80.0 | 67.2 | 87.2 |
| EgoGuard (default weights) | 9.9 % | 92.6 | 89.0 | 64.7 | 90.5 |
| EgoGuard (tuned weights) | 9.9 % | 91.3 | **90.6** | 66.1 | **92.0** |
| EgoGuard (learned selector) | 9.9 % | 93.7 | 84.0 | 69.3 | 89.6 |
| Full privacy-screened memory | 87.8 % | 98.7 | 96.9 | 70.1 | 85.3 |

How to read this:

- **Uniform sampling is the strongest method for plain evidence recall** on this pilot. EgoGuard with tuned
  weights trades 2.9 points of it for the best sharp-evidence recall (+2.9 points over uniform) and the best R@3,
  but neither difference is statistically significant (95 % CI −1.5 to +8.2 points, Wilcoxon p = 0.55).
- At the 2 % and 5 % budgets uniform is clearly better on evidence recall (EgoGuard tuned: −14.7 and −7.8 points).
- **H1 is not met by any EgoGuard variant yet** (7.4 points of loss for the tuned weights); uniform meets it (4.5).
- In the ablation only the quality cue matters (−4.85 points without Q). Removing N, M, O, MMR or the safeguard
  changes sharp recall by at most 0.32 points.
- This pilot cannot show an advantage for adaptive selection: clips are about 30 s long, most frames lie inside an
  annotated interaction and only 18 of the 619 test events are shorter than 3 s. The real test is long recordings
  with idle stretches (see the [roadmap](plan.md)).
- **Privacy stress test** (120 planted documents and phone screens): 96.7 % had their text masked, and OCR read
  0 % of the characters after opaque masking (27 % after a light blur). Faces are not measured yet.
- **Efficiency:** about 0.5 s per sampled frame on a laptop CPU (MobileCLIP 224 ms, OCR 162 ms, YOLO with tracking
  70 ms). A redacted JPEG is about 9–14 KB, so the full memory needs roughly 65–96 MB per recorded hour and the
  10 % memory about 6–10 MB.

All tables, the statistics and the known issues: [docs/RESULTS.md](docs/RESULTS.md).

![Evidence recall and sharp-evidence recall against the share of frames kept](outputs/recall_vs_budget.png)

## 7 · Prerequisites

| Need | Details |
|---|---|
| Operating system | macOS (Apple silicon) or Linux x86-64. The notebooks call `ffmpeg` and `rm` through the shell, so on Windows use WSL2 (not tested) |
| Python | 3.13 tested; 3.10 or newer should work |
| Hardware | Any 64-bit computer; a GPU is optional (Apple MPS or NVIDIA CUDA). Plan about 3 GB of RAM per extraction worker |
| Disk | About 6 GB for the full first-person video set, about 0.65 GB for the models, plus the feature cache |
| Extra software | `ffmpeg` (notebook 07 encodes the HUD video), JupyterLab |
| Dataset | Charades-Ego, downloaded by notebook 00 (non-commercial academic licence, no application needed) |
| For the headset | Raspberry Pi 5, Camera Module 3 Wide and the parts listed in [docs/HARDWARE.md](docs/HARDWARE.md) |

## 8 · Getting started

```bash
# 1. Clone the repository and enter the code folder
git clone https://github.com/Sai-Mohith24/EgoGuard-AR.git
cd EgoGuard-AR/Codes

# 2. Virtual environment and packages
python3 -m venv ~/egoguard-venv && source ~/egoguard-venv/bin/activate
pip install -r requirements.txt
python -m ipykernel install --user --name egoguard --display-name "EgoGuard (venv)"

# 3. Start Jupyter from the notebooks folder
cd notebooks
jupyter lab
```

Then:

1. Run `00_setup_data_and_models.ipynb`. It downloads Charades-Ego and the models into `Dataset/` and
   `Codes/models/`. Set `EGO_DATA_MODE=sample` to stop after about 280 clips for a quick try-out.
2. Run `03_feature_extraction.ipynb`. It builds the person-wise split and extracts features for every clip in
   parallel (several hours for the full set). Everything is cached per clip, so you can stop and resume.
3. Run `04`, `05` and `07` for selection, evaluation and the demo, then `02`, `06` and `09`.

The complete instructions, timings and troubleshooting are in [docs/SETUP.md](docs/SETUP.md). The headset build
and the Raspberry Pi setup are in [docs/HARDWARE.md](docs/HARDWARE.md).

To try the system on your own recording, put an `.mp4` or `.mov` file in `Codes/data/own/` and run the last
section of notebook 07.

## 9 · Notebook guide

| # | Notebook | What it does | Time |
|---|---|---|---|
| 00 | `00_setup_data_and_models` | Environment check, resumable dataset download (`full` or `sample`), model downloads | 30–90 min download |
| 01 | `01_common_toolkit` | All shared functions; the other notebooks load it with `%run` | – |
| 02 | `02_cv_building_blocks` | CV concepts one by one: blur detection, motion compensation, detection, tracking | ~3 min |
| 03 | `03_feature_extraction` | Person-wise train/validation/test split, parallel feature extraction, profiling | hours |
| 03w | `03w_extract_worker` | One extraction worker, started by notebook 03 (not by hand) | – |
| 04 | `04_selection_and_baselines` | Fit on train, choose on validation, run every method once on test | 30–60 min |
| 05 | `05_evaluation` | Test tables, plots, bootstrap intervals, Wilcoxon tests, ablation, failure cases | ~2 min |
| 06 | `06_privacy_stress_test` | Synthetic documents and phone screens, masking strategies, residual exposure | ~5 min |
| 07 | `07_demo_hud_and_retrieval` | Abstention threshold, last-seen accuracy, HUD video, memory sheet, own videos | ~5 min |
| 08 | `08_headset_pi_capture` | **Runs on the Raspberry Pi:** camera, quality, privacy masks, send to the laptop | per session |
| 09 | `09_headset_mac_memory_hud` | **Runs on the laptop:** live memory, selection and HUD; loopback mode for testing | ~3 min |
| 10, 11 | `10_glasses_cad_model`, `11_glasses_compact_cad` | Parametric CAD of the headset (v2) and the compact glasses (v3) | minutes |

Notebook-level details: [Codes/README.md](Codes/README.md).

## 10 · Headset and CAD

The headset splits the work along the privacy rule: the **Raspberry Pi 5 owns the camera** and does capture, the
blur check and the privacy masking, so only masked JPEGs and a few numbers ever leave it. The **laptop** computes
the embeddings, tracking and interaction scores, selects the frames to remember and serves the HUD. Notebook 09
has a loopback mode that feeds notebook 08 a recorded video instead of a camera, so the whole chain can be tested
without the hardware.

Three CAD designs are in `Hardware/CAD/`: **v1**, a head-strap model with seven printed parts; **v2**, a product
version that hides the camera ribbon in the frame and adds a physical privacy shutter and a recording LED; and
**v3**, compact everyday glasses with the camera in the bridge and the Pi in a neck pod. Each comes as STL for
printing, STEP for editing, renders and a bill of materials.

Build instructions, bill of materials and the on-device time budget: [docs/HARDWARE.md](docs/HARDWARE.md).

## 11 · Data, licences and responsible recording

- **Charades-Ego** (Allen Institute for AI) is used under a licence for non-commercial academic use. **It may not
  be redistributed**, so `Dataset/` is never committed; each user downloads it with notebook 00.
- Per-frame features derived from the videos (`Codes/cache/features/`), downloaded models, virtual environments
  and own recordings are not committed either.
- **Own recordings:** only film people who agreed to be filmed, and use fake documents and dummy screens for
  privacy tests. Show only masked frames in demos.
- The repository itself has **no licence file yet**; until one is added, the authors keep all rights. Bundled
  models keep their own licences (for example YOLO11 from Ultralytics is AGPL-3.0, MediaPipe is Apache-2.0).

## 12 · Roadmap

The current status, the 16-week semester plan, the headset build schedule, risks and an optional track towards a
journal paper are kept in [plan.md](plan.md). In short: finish a clean full-dataset baseline, build and measure
the headset, record and annotate the team's own clips, evaluate privacy on real data, then move to long-form
egocentric video (Ego4D) where adaptive selection should matter.

## 13 · Documentation

| File | Contents |
|---|---|
| [plan.md](plan.md) | Objectives, status, milestones, semester and hardware schedules, risks, publication track |
| [agent.md](agent.md) | Working guide for AI coding agents and new contributors: repository map, commands, artefact contracts, rules, pitfalls |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Workflow, conventions, pull-request checklist |
| [docs/SETUP.md](docs/SETUP.md) | Prerequisites, installation, dataset and models, full pipeline run, troubleshooting |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Pipeline, scores, selection, privacy gate, live design, configuration reference, cache formats |
| [docs/RESULTS.md](docs/RESULTS.md) | Evaluation protocol, every result table, how to regenerate them, known issues |
| [docs/HARDWARE.md](docs/HARDWARE.md) | Headset bill of materials, build steps, Raspberry Pi and laptop setup, CAD versions |
| [Codes/README.md](Codes/README.md) | Notebook-by-notebook guide and the full-run command |
| [Hardware/CAD/README.md](Hardware/CAD/README.md) | Version 1 CAD model, printed parts and printing checks |

## Contributing

Work on a branch, re-execute the notebooks you change so that the saved outputs match the code, and never commit
dataset files. Details: [CONTRIBUTING.md](CONTRIBUTING.md).

## Acknowledgements

- [Charades-Ego](https://prior.allenai.org/projects/charades-ego) (Allen Institute for AI) for the dataset.
- [MobileCLIP](https://github.com/apple/ml-mobileclip) (Apple) for image and text embeddings.
- [Ultralytics YOLO11 and ByteTrack](https://github.com/ultralytics/ultralytics) for object detection and tracking.
- [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Google) for hand landmarks and face detection.
- [RapidOCR](https://github.com/RapidAI/RapidOCR) and [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) for
  text detection and recognition.
- [OpenCV](https://github.com/opencv/opencv), [open_clip](https://github.com/mlfoundations/open_clip), [scikit-learn](https://scikit-learn.org/),
  [CadQuery](https://cadquery.readthedocs.io/en/latest/) and [build123d](https://build123d.readthedocs.io/en/latest/).

## Citation

If you use this repository, please cite it as:

```bibtex
@misc{egoguard_ar_2026,
  title  = {EgoGuard-AR: Privacy-Aware Egocentric Computer Vision and Adaptive Visual Memory for Smart Glasses},
  author = {{Enku Sai Mohith} and {K. Pushpak Siva Sai}},
  year   = {2026},
  howpublished = {\url{https://github.com/Sai-Mohith24/EgoGuard-AR}},
  note   = {CV \& IP semester project, prototype}
}
```
