# EgoGuard-AR · Phased Execution Plan (12 Phases)

This document breaks the full **EgoGuard-AR** project into **12 sequential, self-contained phases**. Each phase has a clear goal, exact tasks, deliverables, verification gate, and rollback/recovery plan so issues can be isolated and fixed quickly without derailing the rest of the project.

- **Team:** Enku Sai Mohith (preprocessing, privacy, selection, headset) · K. Pushpak Siva Sai (detection, tracking, embeddings, retrieval, laptop side)
- **Related docs:** [README](README.md) · [plan.md](plan.md) · [agent.md](agent.md) · [Setup](docs/SETUP.md) · [Architecture](docs/ARCHITECTURE.md) · [Results](docs/RESULTS.md) · [Hardware](docs/HARDWARE.md)
- **Baseline date:** 23 December 2026

> **Core rule for every phase:** do not move to the next phase until the current phase's **Exit gate** passes. If a phase fails, follow its **If something goes wrong** row instead of patching downstream notebooks.

---

## Visual Roadmap

```mermaid
flowchart TD
    P1["Phase 1<br/>Environment & Compatibility"] --> P2["Phase 2<br/>Data & Model Acquisition"]
    P2 --> P3["Phase 3<br/>CV Foundations (01–02)"]
    P3 --> P4["Phase 4<br/>Clean Split & Features (03)"]
    P4 --> P5["Phase 5<br/>Clean Baseline & Sync (04–05)"]
    P5 --> P6["Phase 6<br/>Privacy Hardening (06)"]
    P5 --> P7["Phase 7<br/>Retrieval & HUD v1 (07)"]
    P7 --> P8["Phase 8<br/>Headset Loopback (08–09)"]
    P6 --> P8
    P8 --> P9["Phase 9<br/>Pi 5 Headset Build & Bench"]
    P9 --> P10["Phase 10<br/>Own Data & Real Privacy Eval"]
    P10 --> P11["Phase 11<br/>Long-Form Eval & Selector v2"]
    P6 --> P11
    P11 --> P12["Phase 12<br/>Freeze, Write-up & Final Demo"]
    P9 --> P12

    P5 -. "fix mismatch before expanding" .-> P4
    P8 -. "timing > 500 ms: tune detectors" .-> P6
    P10 -. "weak cues: upgrade features" .-> P11
```

---

## Phase Overview & Status Tracker

| Phase | Name | Primary Owner | Primary Artefacts | Status |
|---|---|---|---|---|
| 1 | Environment Setup & Compatibility Audit | Both | Working venv, kernel `egoguard`, `ffmpeg` | Completed (23 Dec 2026) |
| 2 | Data & Model Acquisition | Pushpak / Enku | `Codes/models/`, `Dataset/` (sample → full) | Completed (23 Dec 2026 — sample mode; full optional) |
| 3 | Foundations & Classical CV Verification | Enku | Notebooks `01`–`02`, blur & motion tables | Completed (24 Dec 2026) |
| 4 | Clean Person-Wise Split & Feature Extraction | Pushpak | `clip_list.csv`, `cache/features/`, latency table | Completed (26 Dec 2026 — 282/282 clips) |
| 5 | Clean Baseline, Evaluation & Repo Sync (M1) | Both | Notebooks `04`–`05`, `weights.json`, `findings.txt` | Completed (26 Dec 2026) |
| 6 | Privacy Gate Hardening & Stress Test | Enku | Notebook `06`, upgraded face/doc detectors | Completed (26 Dec 2026 — synthetic; real eval in Phase 10) |
| 7 | Retrieval, Abstention & HUD Demo v1 | Pushpak | Notebook `07`, `retrieval_tau.json`, HUD video | Completed (26 Dec 2026) |
| 8 | Headset Software Loopback Validation | Both | Notebooks `08`–`09`, `outputs/headset_session/` | Completed (26 Dec 2026 — loopback verified) |
| 9 | Physical Headset Build & Pi 5 Benchmarking | Enku | Printed CAD parts, Pi latency/thermal report | Waiting for hardware |
| 10 | Own Data Collection & Real Privacy Ground Truth | Both | 20–40 clips, `events.csv`, 200+ privacy boxes | Not started |
| 11 | Long-Form Evaluation & Selector v2 | Both | Ego4D/long-form results, Selector v2, ablations | Not started |
| 12 | Integration, Repo Tidy, Write-up & Final Demo | Both | Final report, slides, demo video, clean repo | Not started |

---

## Detailed Phases

### Phase 1 · Environment Setup & Compatibility Audit

**Goal:** Guarantee a clean, reproducible runtime before downloading data or executing notebooks.

- **Tasks:**
  1. Create a virtual environment (`egoguard-venv`) using Python 3.10+ (3.13 tested) and install `Codes/requirements.txt`.
  2. Register the Jupyter kernel as `egoguard` (`python -m ipykernel install --user --name egoguard`).
  3. Install `ffmpeg` and confirm it is available on `PATH` (required by notebook `07`).
  4. Confirm OS compatibility: macOS/Linux run natively; on Windows, use **WSL2** (preferred) or audit shell calls (`rm`, `caffeinate`) before running notebooks.
  5. Confirm folder layout: keep the code directory named `Codes` so outputs go to `../outputs` and dataset files go to `../Dataset` (or set `EGO_DATASET_DIR`).
- **Exit gate:**
  - `python --version`, `jupyter nbconvert --version`, and `ffmpeg -version` all succeed.
  - All imports from `Codes/requirements.txt` pass without version conflicts.
- **If something goes wrong:**
  - Recreate the venv cleanly rather than mixing global/system packages.
  - If kernel lookup fails when notebooks spawn subprocesses, set `EGO_KERNEL=python3` or re-register `egoguard`.
  - **Rollback:** Zero repo files changed; delete the venv and retry.

---

### Phase 2 · Data & Model Acquisition (Sample → Full)

**Goal:** Download all required pretrained weights and Charades-Ego videos safely, starting with a small smoke-test subset.

- **Tasks:**
  1. Run `Codes/notebooks/00_setup_data_and_models.ipynb` with `EGO_DATA_MODE=sample` (~0.5 GB, ~280 clips) first.
  2. Verify all five model files exist in `Codes/models/`:
     - `yolo11n.pt` (5.6 MB)
     - `mobileclip_blt.ts` (600 MB)
     - `hand_landmarker.task` (7.8 MB)
     - `blaze_face_short_range.tflite` (0.2 MB)
     - `yolo11n_320.onnx` (10.6 MB, exported locally for the Pi)
  3. Once sample mode is verified end-to-end (or ready for M1), run notebook `00` with `EGO_DATA_MODE=full` (~6 GB, 3,930 first-person clips).
  4. Keep the Charades-Ego licence file with the annotations and verify `.gitignore` excludes `Dataset/`, `Codes/models/`, and `Codes/cache/features/`.
- **Exit gate:**
  - Notebook `00` finishes with every package check printing `OK`.
  - `Codes/models/` contains all 5 model files.
  - `Dataset/CharadesEgo_v1_480/` contains readable `*EGO.mp4` files and `download_progress_<mode>.json`.
- **If something goes wrong:**
  - Interrupted download: simply re-run notebook `00` (it resumes from the saved byte offset).
  - `moov atom not found`: expected for cut/corrupt videos; delete the single broken file and re-run notebook `00`.
  - Disk space tight: keep `EGO_DATA_MODE=sample` or redirect with `EGO_DATASET_DIR`.

---

### Phase 3 · Foundations & Classical CV Verification (Notebooks 01–02)

**Goal:** Validate every classical CV building block and lock down any low-level bugs before expensive feature extraction.

- **Tasks:**
  1. Read and audit `Codes/notebooks/01_common_toolkit.ipynb` (single source of shared functions and `CFG`).
  2. Execute `Codes/notebooks/02_cv_building_blocks.ipynb` (from `Codes/notebooks/`).
  3. Verify the MobileCLIP zero-shot sanity check passes (confirming TorchScript weights copied cleanly with `strict=True`).
  4. Strengthen Week 2–3 foundation experiments:
     - Blur detection on **real** blurry frames (not only synthetic Gaussian blur).
     - YOLO11n vs YOLO11s speed/accuracy trade-off on ~100 frames.
     - Residual optical flow computed between closer frames / inside hand boxes vs 2-fps global flow.
     - ByteTrack hyperparameter comparison at 2 fps vs 5 fps.
- **Exit gate:**
  - `02_cv_building_blocks.ipynb` executes cleanly with updated saved outputs.
  - `outputs/table_blur_detection.csv` and building-block figures are regenerated and reviewed.
- **If something goes wrong:**
  - If `CFG` is changed here, record the change clearly before Phase 4 so extraction caches remain consistent.
  - Ignore the expected `open_clip` warning `"No pretrained weights loaded..."` — weights are copied immediately after.

---

### Phase 4 · Clean Person-Wise Split & Full Feature Extraction (Notebook 03)

**Goal:** Build a leak-free person-wise split and cache features for every usable clip (resumably).

- **Tasks:**
  1. Preserve the old 123-clip pilot list by letting notebook `03` rename `Codes/cache/clip_list.csv` → `clip_list_pilot.csv`.
  2. Run a **3-clip smoke test** first using `EGO_LIMIT=3`.
  3. Verify the generated `clip_list.csv` has **0 people shared** between `train`, `val`, and `test`.
  4. Run full extraction via `03_feature_extraction.ipynb` (which spawns `03w_extract_worker.ipynb` workers; test split is processed first).
  5. Save worker logs in `outputs/extraction_logs/` and inspect per-stage latency (`outputs/latency_ms_per_frame.csv`).
- **Exit gate:**
  - Every usable clip has `<vid>.pkl`, `<vid>.npz`, and `<vid>.timing.json` in `Codes/cache/features/`.
  - No `failed_worker*.txt` files remain unresolved.
  - `outputs/table_dataset_splits.csv` and `outputs/latency_ms_per_frame.csv` are generated and verified.
- **If something goes wrong:**
  - Interrupted run: just re-run notebook `03`; a clip counts as complete only when its `.pkl` is written last.
  - OOM / CPU overload: lower `EGO_WORKERS` (plan ~3 GB RAM per worker).
  - GPU produces different numbers than CPU: force `EGO_DEVICE=cpu` for reproducibility.

---

### Phase 5 · Clean Baseline Selection, Evaluation & Repository Sync (Milestone M1)

**Goal:** Produce **one single clean end-to-end run** so notebooks, CSVs, `weights.json`, `findings.txt`, and documentation all report the exact same numbers.

- **Tasks:**
  1. Execute `Codes/notebooks/04_selection_and_baselines.ipynb` (fit on `train`, choose on `val`, evaluate once on `test`).
  2. Confirm `Codes/cache/weights.json` now includes `final_method` and `best_learned` (resolves the known `KeyError` in notebook `05`).
  3. Execute `Codes/notebooks/05_evaluation.ipynb`.
  4. Inspect every generated file: `table_main_10pct.csv`, `summary_by_method_budget.csv`, `per_clip_results.csv`, `stats_vs_uniform.csv`, `table_ablation.csv`, `outputs/findings.txt`, and plots.
  5. Update `README.md` and `docs/RESULTS.md` **only** from generated CSVs and `findings.txt` (never edit result files by hand).
- **Exit gate:**
  - Notebooks `03`, `04`, `05` saved outputs match `outputs/*.csv`, `Codes/cache/weights.json`, `outputs/findings.txt`, `README.md`, and `docs/RESULTS.md`.
  - All missing previously-uncommitted files (`table_validation.csv`, `findings.txt`, `table_dataset_splits.csv`, `table_detector_summary.csv`) are committed.
- **If something goes wrong:**
  - If `05` throws `KeyError: 'final_method'`, re-run `04` first.
  - If numbers shift unexpectedly vs the pilot run, diff `outputs/findings.txt` against git history and verify split integrity before moving on.

---

### Phase 6 · Privacy Gate Hardening & Synthetic Stress Test (Notebook 06)

**Goal:** Keep privacy as a **hard constraint** (never a term in the score) and close the known detector gaps.

- **Tasks:**
  1. Re-run `Codes/notebooks/06_privacy_stress_test.ipynb` against the clean baseline and record exact baseline numbers (`table_privacy.csv`).
  2. Evaluate detector upgrades on weak areas identified in the pilot:
     - **Faces:** benchmark BlazeFace vs SCRFD or EgoBlur (distant/profile faces) and reduce "uncertain face" false positives on hands/objects.
     - **Documents & screens:** fine-tune a lightweight detector on ~150 labelled document/screen frames (since COCO lacks a paper-document class).
     - **Propagation:** test track-based or SAM 2 temporal mask propagation to eliminate one-frame misses.
  3. Re-run the stress test (opaque + 15% dilation vs no dilation, blur, pixelation) and verify OCR residual exposure.
- **Exit gate:**
  - Residual OCR exposure after opaque masking remains **0%**.
  - Sensitive-region recall improves or holds ≥ 96.7% with reduced over-masking / false positives.
  - Detector comparison table saved and documented.
- **If something goes wrong:**
  - If a new detector slows the frame budget drastically, keep it optional or apply OCR/heavy detection only at the gate threshold (documenting the trade-off).
  - Never weaken the rule: frames > 50% masked are rejected; uncertain faces are masked rather than leaked.

---

### Phase 7 · Retrieval, Abstention & HUD Demo v1 (Notebook 07)

**Goal:** Validate the *"Where did I last see …?"* query path, abstention calibration, and HUD rendering.

- **Tasks:**
  1. Re-run `Codes/notebooks/07_demo_hud_and_retrieval.ipynb` using the clean `weights.json` from Phase 5.
  2. Fit the abstention threshold `tau` on **validation** clips (`Codes/cache/retrieval_tau.json`) so ≤ 10% of absent-object queries get an answer.
  3. Verify `outputs/table_last_seen.csv`, `outputs/retrieval_threshold.png`, `outputs/egoguard_hud_demo.mp4`, `outputs/memory_contact_sheet.png`, and `outputs/hud_answer_*.png`.
  4. Smoke-test the custom recording section using a short `.mp4` placed in `Codes/data/own/` (never committed).
- **Exit gate:**
  - Present objects return the latest relevant masked frame + timestamp.
  - Absent objects (e.g., unseen items) honestly abstain ("not sure").
  - HUD video encodes cleanly without staying stuck as `.tmp.mp4`.
- **If something goes wrong:**
  - `.tmp.mp4` left behind → verify `ffmpeg` is installed and on `PATH`.
  - Over-abstention (~74% in pilot) → inspect query prompt templates and similarity distributions on validation clips before touching test clips.

---

### Phase 8 · Headset Software Loopback Validation (Notebooks 08–09)

**Goal:** Prove the split headset/laptop architecture works end-to-end **before** spending time on hardware debugging.

- **Tasks:**
  1. Run `Codes/notebooks/09_headset_mac_memory_hud.ipynb` with `EGO_LOOPBACK=1` (spawns `08_headset_pi_capture.ipynb` using a recorded video instead of a camera).
  2. Audit the JSON wire contract between `08` and `09`: only masked JPEGs + numeric metadata cross Wi-Fi; raw frames are deleted immediately after masking.
  3. Verify 20-second sliding-window selection (~10% budget), live browser HUD (`http://<laptop>.local:8765/hud`), and interactive question box.
  4. Commit generated session summaries/charts (`headset_latency.png`, `headset_hud_final.jpg`) without committing private recordings.
- **Exit gate:**
  - Complete loopback session finishes cleanly with saved memory frames, `frames.csv`, latency chart, and HUD screenshot.
  - Zero unmasked frames exist in `outputs/headset_session/` or `data/own/headset_*/`.
- **If something goes wrong:**
  - Subprocess notebook fails → check `EGO_KERNEL` and confirm `08` runs standalone with `EGO_SEND=0`.
  - MediaPipe unavailable in test env → confirm fallback to OpenCV YuNet or Haar cascade triggers cleanly.

---

### Phase 9 · Physical Headset Build, Pi 5 Deployment & Benchmarking

**Goal:** Move notebook `08` onto the real Raspberry Pi 5 headset and measure true on-device performance.

- **Tasks:**
  1. Procure parts listed in [docs/HARDWARE.md](docs/HARDWARE.md) (or borrow a loaner Pi 5/4 + Camera Module 3 Wide from the lab).
  2. Choose and caliper-check a CAD design (`v1` head strap, `v2` product with shutter, or `v3` compact glasses); print Pi-holding parts in **PETG** (not PLA, due to 60–70 °C heat).
  3. Flash Raspberry Pi OS Lite (64-bit), enable SSH, attach Active Cooler and 500 mm 22-to-15 pin ribbon cable (no sharp folds), test with `rpicam-still -o test.jpg`.
  4. Install Pi packages (no PyTorch; `python3-picamera2`, `onnxruntime`, `rapidocr-onnxruntime`, `mediapipe` or YuNet fallback) and copy `Codes/` + ONNX/TFLite models.
  5. Run `08` on Pi (`EGO_SOURCE=camera`) → `09` on laptop (`EGO_LOOPBACK=0`) over a phone hotspot (avoids college Wi-Fi client isolation).
  6. Run benchmarks: per-stage Pi latency chart (target ≤ 500 ms/frame for 2 fps) and a **60-minute battery & thermal test** (`vcgencmd get_throttled`).
- **Exit gate:**
  - Live camera session runs end-to-end with phone HUD displaying live masks and memories.
  - Real Pi 5 latency chart, battery runtime, and thermal throttling log (`0x0`) saved and documented in `docs/HARDWARE.md` and `docs/RESULTS.md`.
- **If something goes wrong:**
  - Pi > 500 ms/frame → apply in order: `EGO_OCR_EVERY=3`, lower frame rate (1.5 fps), or YOLO at 256 px.
  - Thermal throttling (`get_throttled != 0x0`) → verify Active Cooler fan and keep vents unobstructed.
  - Parts delayed → use a phone mounted on the head strap to record clips and run loopback mode as fallback.

---

### Phase 10 · Own Consent-Based Data Collection & Real Privacy Ground Truth

**Goal:** Replace synthetic-only privacy metrics and add realistic multi-room recordings.

- **Tasks:**
  1. Draft and collect signed consent forms before filming anyone.
  2. Record **20–40 clips** (1–3 min each, 2–3 rooms) using consenting participants, **fake documents**, and **dummy screens**.
  3. Annotate interaction events in `Codes/data/own/events.csv` (`video,object,action,start,end`).
  4. Annotate **200+ frames** in CVAT with bounding boxes for faces (including distant/profile), screens, and paper documents.
  5. Evaluate real-data privacy recall, missed-redaction rate, mask IoU, over-masking, and OCR residual exposure.
  6. Score EgoGuard vs Uniform sampling on the team's own clips (split by recording session, never by frame).
- **Exit gate:**
  - `events.csv` and CVAT privacy annotations complete (kept out of git if containing identifiable faces).
  - Real-data privacy and recall tables generated and committed (aggregated numbers + redacted examples only).
- **If something goes wrong:**
  - Accidental real PII/unconsented face recorded → delete the raw video immediately; never commit or show unmasked frames.
  - Low face recall at distance → feed failure frames back into Phase 6 detector selection.

---

### Phase 11 · Long-Form Evaluation & Selector v2

**Goal:** Test adaptive selection where it actually matters — long recordings with idle stretches — and upgrade the selector beyond pilot limitations.

- **Tasks:**
  1. Obtain Ego4D licence (VQ2D / NLQ) if approved, or run on multi-hour own recordings as fallback.
  2. Extract features for the long-form subset using the same resumable pipeline (`03` / `03w`).
  3. Implement **Selector v2** improvements:
     - Stronger interaction cue (household objects / dedicated hand–object contact detector, since COCO missed most Charades objects).
     - **Streaming (online, causal)** selector compared fairly against the offline oracle.
     - Better training labels for the learned selector (logistic regression vs MLP).
     - Optional stronger novelty embeddings (DINOv2 or MobileCLIP-S variant).
  4. Run full ablations and robustness tests (blur, low light, occlusion), reporting 95% bootstrap CIs and paired Wilcoxon tests.
- **Exit gate:**
  - Downstream memory accuracy vs storage budget evaluated on long-form video.
  - Fair comparison of Uniform, K-means, Novelty-only, EgoGuard v1, EgoGuard v2 (streaming & offline), and Full Memory completed.
- **If something goes wrong:**
  - Ego4D licence delayed/denied → complete the long-form analysis on multi-hour stitched/continuous own recordings and note the limitation honestly.
  - Selector still trails Uniform on a metric → document *why* with failure cases rather than tuning on the test split.

---

### Phase 12 · Integration, Repository Tidy, Write-up & Final Demo

**Goal:** Freeze a clean, reproducible, presentation-ready project.

- **Tasks:**
  1. Run one final integrity check across git status, `.gitignore`, and all links (fix the private viewer link in `Hardware/CAD/README.md`).
  2. Decide with both authors on adding an open-source `LICENSE` file (do not assume one without consent).
  3. Finalise report sections (method, privacy, perception, retrieval, efficiency, robustness, limitations, future work), slides, and a 2-page summary.
  4. Record a **backup demo video** of a full end-to-end live session.
  5. Rehearse the live demo twice with someone unfamiliar with the project, then tag a release / code freeze.
  6. *(Optional journal track)* Use clean Phase 5 + 9 + 10 + 11 results to draft a submission targeting IEEE TMM / TCSVT / IoT-J / Pattern Recognition / PETS.
- **Exit gate:**
  - Code frozen, no unverified hand-edited numbers, clean `git status`.
  - Report, slides, backup video, and live demo checklist signed off by both authors.
- **If something goes wrong:**
  - Live Wi-Fi or Pi failure during demo → switch immediately to the loopback mode of notebook `09` or the backup demo video.

---

## Cross-Phase Issue Recovery Rules

| Situation | Action |
|---|---|
| A notebook fails mid-run | Fix the root cause in `01_common_toolkit.ipynb` (if shared) or the failing notebook; never edit CSVs or JSON caches by hand. |
| Cached features feel stale after a `CFG` change | Delete only the affected `Codes/cache/features/<vid>.*` files (or rebuild via Phase 4) so numbers stay consistent. |
| Numbers in docs disagree with CSVs | Treat `outputs/*.csv` and `outputs/findings.txt` from the latest clean run as the single source of truth; regenerate docs from them. |
| Accidental large/private file staged | Unstage immediately (`git restore --staged <path>`), verify `.gitignore`, and confirm `git status` is clean before committing. |
| Need to roll back a bad code experiment | Revert on a feature branch (`git revert` / `git switch`) rather than editing history on shared branches; re-run only the affected phase gate. |
| A phase is blocked by external dependencies (parts, Ego4D licence) | Move to the next unblocked branch in the flowchart (e.g., Phase 8 loopback or Phase 10 own data) and record the block in `plan.md`. |
