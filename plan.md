# EgoGuard-AR · Project plan

This is the living plan of the project: what we are building, where it stands, what comes next and what could go
wrong. Update the status table and the checklists as work progresses; keep the dates in the schedules as they are
unless the plan itself changes.

- **Team:** Enku Sai Mohith (preprocessing, privacy, selection, headset) · K. Pushpak Siva Sai (detection,
  tracking, embeddings, retrieval, laptop side)
- **Status date:** 15 December 2026
- **Related documents:** [README](README.md) · [Results](docs/RESULTS.md) · [Hardware](docs/HARDWARE.md) ·
  [Setup](docs/SETUP.md) · PDF versions: `EgoGuard-AR_Implementation_Plan.pdf`, `EgoGuard-AR_Hardware_Prototype_Plan.pdf`

## 1 · Goals

| # | Goal | Success criterion |
|---|---|---|
| G1 | A budgeted visual memory that keeps the evidence of daily interactions | At a 10 % budget, evidence-recall loss of at most 5 percentage points against the full privacy-screened memory (**hypothesis H1**) |
| G2 | Privacy as a hard constraint, never a term in a score | No face, screen, document or text pixels stored or transmitted; sensitive-region recall and residual exposure measured |
| G3 | A memory the wearer can question | "Where did I last see …?" answered with a frame and a time, or an honest abstention |
| G4 | The privacy gate runs on the wearable | All detectors run on the Raspberry Pi 5 within 500 ms per frame (2 fps) |
| G5 | Every building block is understood and explained | Each CV concept is implemented explicitly and demonstrated in notebooks 01 and 02 |
| G6 (optional) | Results strong enough for a journal paper | See section 7 |

## 2 · Current status

Inferred from the committed artefacts on 15 December 2026.

| Area | State | Notes and evidence |
|---|---|---|
| Offline pipeline (notebooks 00–07) | Done at pilot scale | Saved outputs in the notebooks; results on 63 held-out clips |
| Selection, baselines, statistics, ablation | Done at pilot scale | `outputs/summary_by_method_budget.csv`, `stats_vs_uniform.csv`, `table_ablation.csv` |
| Synthetic privacy stress test | Done (120 images) | `outputs/table_privacy.csv`: 96.7 % of planted secrets masked |
| Headset software (notebooks 08 and 09) | Done in loopback mode | 110-second session on a laptop; **not yet run on a Raspberry Pi** |
| CAD of the headset | Done (v1, v2, v3) | `Hardware/CAD/`: STL, STEP, renders, bills of materials |
| Raspberry Pi 5 headset build | Planned | Parts list in [docs/HARDWARE.md](docs/HARDWARE.md); no Pi latency, power or heat measurements yet |
| Full Charades-Ego download and feature extraction | In progress | Only the sample-mode download (283 videos) was used so far; features existed for 139 of the 282 usable clips at the last saved run |
| One clean end-to-end run (notebooks, CSVs and README from the same run) | To do | Saved notebook outputs and committed CSV tables come from different runs (see [docs/RESULTS.md](docs/RESULTS.md#known-issues)) |
| Ego4D licence | Not applied for | Needed for long-form evaluation |
| Own recordings with consent, event annotations, privacy boxes | Not started | 20–40 clips planned |
| Privacy evaluation with real ground truth (faces, screens, documents) | Not started | Only synthetic documents and phones so far |
| Evaluation on long recordings | Not started | Where adaptive selection should matter |
| Report and paper | Not started | |

## 3 · Milestones

| ID | Milestone | Content | Exit criterion | State |
|---|---|---|---|---|
| M0 | Prototype | Pipeline, selectors, baselines, privacy gate, demo | Notebooks 00–09 run with saved outputs | Done |
| M1 | Clean baseline | Full dataset, features for every clip, one end-to-end run, repository tidy | Notebooks, CSV tables and README show the same numbers; all generated files committed | Next |
| M2 | Headset | Build the Pi 5 headset, run notebooks 08 and 09 on it | Live end-to-end session; latency chart from the Pi; 60-minute battery and heat test | Planned |
| M3 | Own data | Record 20–40 clips, annotate events and privacy boxes, evaluate privacy on real frames | Events file, 200 annotated frames, recall and over-masking reported | Planned |
| M4 | Long-form evaluation | Ego4D VQ2D / NLQ subset or multi-hour own recordings | Recall@K and last-seen accuracy against the storage budget | Planned |
| M5 | Selector v2 | Streaming (online) selector, stronger interaction cue, learned selector with better labels | Beats uniform sampling where uniform is weak (short events, idle stretches) or the reason is understood | Planned |
| M6 | Final evaluation | Held-out evaluation, robustness tests, failure cases | Final tables and figures | Planned |
| M7 | Write-up | Report, slides, demo video | Submission | Planned |

## 4 · Semester plan (16 weeks)

Weeks are counted from the approval meeting. Short names: **Enku** = Enku Sai Mohith, **Pushpak** = K. Pushpak
Siva Sai.

| Week | Phase | Enku | Pushpak | Deliverable |
|---|---|---|---|---|
| 1 | Foundations | Run notebooks 00–02 and explain each CV block | Apply for the Ego4D licence; run 03 | Approval demo; Ego4D request sent |
| 2 | Foundations | Blur experiment with real (not synthetic) blurry frames | YOLO11n vs YOLO11s: speed and accuracy on 100 frames | Blur and detector comparison table |
| 3 | Foundations | Motion compensation check: residual vs raw flow | ByteTrack settings at 2 fps vs 5 fps | Motion and tracking notes |
| 4 | Baselines | Re-run notebooks 04 and 05; understand every number | Add DINOv2 or MobileCLIP-S as a novelty feature | Baseline results v1 on Charades-Ego |
| 5 | Privacy | Swap BlazeFace for SCRFD or EgoBlur faces | Screen and document detector: fine-tune YOLO on 150 labelled frames | Detector upgrade report |
| 6 | Data collection | Write the consent form; record 20 clips | Record 20 clips; set up CVAT | 40 raw clips |
| 7 | Annotation | Label 200 frames: faces, screens, documents | Label events (start, end, object) for the 40 clips | `events.csv` and privacy boxes |
| 8 | Privacy | Real-data privacy recall, mask IoU, residual exposure | Temporal mask propagation with tracks or SAM 2 | Privacy results on own data |
| 9 | Selection | Streaming (online) version of the selector | Ego4D VQ2D subset: feature extraction | Online selector and Ego4D cache |
| 10 | Selection | Learned selector with better labels (MLP vs logistic) | Retrieval on Ego4D: Recall@K, last-seen accuracy | Selector v2 |
| 11 | Retrieval and HUD | Weight tuning and ablation on Ego4D | HUD polish: query box, timeline, abstention message | HUD demo v2 |
| 12 | Integration | End-to-end run on own clips | Latency and memory profiling on the MacBook (ONNX or Core ML optional) | Integrated system |
| 13 | Evaluation | Held-out evaluation, bootstrap intervals, failure cases | Held-out retrieval evaluation | Final tables and figures |
| 14 | Evaluation | Extra ablations | Robustness tests: blur, low light, occlusion | Robustness section |
| 15 | Write-up | Report: method, privacy, results | Report: perception, retrieval, efficiency | Full report draft |
| 16 | Final | Slides and live demo | Demo video and code clean-up | Submission |

**Graded checkpoints:** week 4 (baselines) · week 8 (privacy on real data) · week 12 (integrated demo) · week 16
(report and demo).

## 5 · Headset build schedule (6 weeks, 15 December to 25 January)

The plan leaves one week of slack before the demo. Parts and the build steps are in
[docs/HARDWARE.md](docs/HARDWARE.md).

| Week | Tasks | Checkpoint |
|---|---|---|
| 1 (15–21 Dec) | Order the parts from two shops; ask the college lab about a loaner Pi and camera; review the full-dataset results of the overnight run; run the loopback test of notebook 09 and read the HUD output | — |
| 2 (22–28 Dec) | Flash Raspberry Pi OS, camera test, install the software; run notebook 08 on the Pi with the loopback video, sending to the MacBook; read the latency chart | **28 Dec:** the Pi masks and sends frames at 2 fps |
| 3 (29 Dec–4 Jan) | Mount camera and Pi on the head strap; set the camera angle; live camera run with the HUD on a phone over a hotspot | **4 Jan:** live end-to-end demo works |
| 4 (5–11 Jan) | Record 20–40 clips of 1–3 minutes in 2–3 rooms, with consent and fake documents; write the interactions into `data/own/events.csv`; score EgoGuard against uniform on the own clips | — |
| 5 (12–18 Jan) | HUD and question box polish; 60-minute battery and heat test | **18 Jan:** full rehearsal with someone who has not seen it |
| 6 (19–25 Jan) | Code freeze on 20 Jan; slides and a two-page summary; record the backup video; rehearse twice | **25 Jan:** demo |

## 6 · Risks and fallbacks

| Risk | Why it matters | Mitigation |
|---|---|---|
| Charades-Ego stands in for Ego4D | Clips are about 30 s long and actions overlap, so recall is easier than on long videos | Report Charades-Ego as development data; final numbers on Ego4D and own clips |
| Uniform sampling is a very strong baseline | EgoGuard does not beat it on plain evidence recall in the pilot | Evaluate on long recordings with idle stretches; strengthen the interaction cue; report honestly |
| Saved notebook outputs and CSV tables come from different runs | Numbers in the repository do not all match | One clean end-to-end run (milestone M1); never edit a result file by hand |
| Only part of the dataset was used so far | 63 test clips instead of 846; tuning used 47 train and 29 validation clips | Full download, features for every clip, then re-tune |
| Ego4D licence is slow or refused | The main long-form benchmark is missing | Charades-Ego plus own recordings still give a complete evaluation |
| Charades action times are crowd-annotated and approximate | An event can be "missed" by a second of label noise | A 1 s tolerance variant is easy to add; check the failure list by eye |
| BlazeFace is a short-range face model | Bystanders at a distance may be missed | Weeks 5 and 8: swap in SCRFD or EgoBlur and measure on own clips |
| COCO has no class for paper documents | Documents are caught only by OCR text boxes | Fine-tune a small detector on 150 own frames in week 5 |
| CPU-only runtime (about 0.5–1 s per frame) | Slow on a laptop CPU; not real time on a small device | Profile per stage; OCR only on frames about to be stored; ONNX or Core ML |
| Parts sold out or late | No headset for the demo | Order from a second shop, borrow a Pi, or record with a phone on the strap and use loopback mode |
| Pi too slow for 2 fps | Cannot keep up with the camera | Text detector every 3rd frame, 1.5 fps, or YOLO at 256 px |
| Pi overheats and slows down | Frames dropped mid-session | Active cooler; keep the Pi uncovered on the strap; check `vcgencmd get_throttled` |
| Filming people without consent | Ethical and legal problem | Only people who agreed; fake documents and dummy screens; show only masked frames |
| Two-person team, 16 weeks | Scope creep | Each week adds one measurable improvement |

## 7 · Optional track: strengthening the work for a journal paper

Proposed on 15 December 2026 after a review of the repository. Not part of the course deliverables; pick it up
once milestone M1 is done.

1. **Clean, reproducible baseline.** One end-to-end run from a fresh cache; notebooks, CSV tables and README
   agree; every generated file committed; a licence added to the repository.
2. **Long-form data where the question is real.** Ego4D (VQ2D and NLQ; apply for the licence now), EgoLife or
   multi-hour own recordings. Score by downstream memory accuracy (visual-query success, NLQ R@1) against the
   storage budget, not by action-interval hits on 30-second clips.
3. **One contribution, in depth.** Either a benchmark with strong baselines including streaming and learned
   selectors, or a measured privacy–utility trade-off (redaction strength as a knob; selection by post-redaction
   usefulness), or a causal streaming selector compared with the offline oracle.
4. **Real privacy ground truth.** Hand-annotate 300–500 frames from consenting recordings (faces at a distance
   and in profile, screens, documents); compare with EgoBlur and one stronger detector; report misses and
   over-masking.
5. **Real hardware numbers.** Per-stage latency on the Pi 5, sustained fps, power and a 60-minute thermal run.
6. **Writing.** Related-work section (EgoBlur, egocentric video summarisation, Ego4D episodic memory, EgoLife,
   bystander privacy for smart glasses) and a faculty co-author.

Realistic target after steps 1–6: a Q1 journal such as IEEE TMM, TCSVT, IoT-J or Pattern Recognition, or PETS if
the privacy measurement becomes the core. Quartiles differ between the JCR, Scopus and CAS lists; check the list
the institute uses.

## 8 · Definition of done

- [ ] One clean end-to-end run; notebooks, CSV tables and README agree
- [ ] Full Charades-Ego evaluated (all usable clips)
- [ ] Headset built and measured (latency, battery, heat)
- [ ] 20–40 own clips recorded with consent and annotated
- [ ] Privacy evaluated on real frames (faces, screens, documents)
- [ ] Selector evaluated on long recordings
- [ ] Report, slides and demo video
