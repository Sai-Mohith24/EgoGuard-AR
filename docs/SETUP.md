# Setup guide

Everything needed to install EgoGuard-AR, download the data and models, and run the pipeline once. The headset
(Raspberry Pi 5) has its own guide: [HARDWARE.md](HARDWARE.md). For AI coding agents: [agent.md](../agent.md).

## Contents

1. [What you need](#1--what-you-need)
2. [Install](#2--install)
3. [Data and models](#3--data-and-models)
4. [Run the pipeline](#4--run-the-pipeline)
5. [Full run in one command](#5--full-run-in-one-command)
6. [Your own recordings](#6--your-own-recordings)
7. [Check the installation](#7--check-the-installation)
8. [Troubleshooting](#8--troubleshooting)
9. [Disk use and cleaning up](#9--disk-use-and-cleaning-up)

## 1 · What you need

| Need | Details |
|---|---|
| Operating system | macOS (Apple silicon) or Linux x86-64, both tested. The notebooks call `ffmpeg` and `rm` through the shell; on Windows use WSL2 (not tested) |
| Python | 3.13 tested; 3.10 or newer should work |
| CPU and RAM | Any 64-bit computer. Notebook 03 starts about one worker per 3 cores and 3 GB of RAM (at most 4) |
| GPU | Optional. Apple MPS or NVIDIA CUDA is used automatically when it gives the same answers as the CPU; otherwise everything runs on the CPU |
| Disk | About 6 GB for the full first-person video set, about 0.65 GB for the models, a few GB for the feature cache, and about 1 GB for the Python environment |
| Network | For the dataset and model downloads only. The pipeline itself runs offline |
| Extra software | `ffmpeg` (notebook 07 encodes the HUD video), `git` |

Tested package versions (from `Codes/requirements.txt`): numpy 2.5.5, pandas 3.1.2, OpenCV 5.1.0, torch 2.15.0,
open_clip 4.3.0, ultralytics 8.4.237, mediapipe 1.4.0, rapidocr-onnxruntime 1.2.3, scikit-learn 1.10.0.

## 2 · Install

```bash
git clone https://github.com/Sai-Mohith24/EgoGuard-AR.git
cd EgoGuard-AR/Codes

python3 -m venv ~/egoguard-venv && source ~/egoguard-venv/bin/activate
pip install -r requirements.txt

# Register the environment as a Jupyter kernel (the full-run command uses the name "egoguard")
python -m ipykernel install --user --name egoguard --display-name "EgoGuard (venv)"

cd notebooks          # notebooks 00–09 must run from this folder
jupyter lab
```

Keep the code folder named `Codes`: with that name the notebooks put results in `../outputs` and the dataset in
`../Dataset`, next to the code. With any other name both go inside the code folder (`outputs/`, `data/charades/`).
Set `EGO_DATASET_DIR` to place the dataset somewhere else (for example on an external drive).

## 3 · Data and models

Run `00_setup_data_and_models.ipynb`. It does three things:

**Dataset.** It downloads the Charades-Ego annotations and streams the 11.4 GB video archive, writing only the
first-person videos (`…EGO.mp4`) to `Dataset/CharadesEgo_v1_480/`. The archive itself is never stored. The download
is resumable: the last finished file is remembered in `download_progress_<mode>.json`.

| Mode | How | Size | Use |
|---|---|---|---|
| `full` (default) | everything | about 6 GB, 3,930 clips | final numbers |
| `sample` | set `EGO_DATA_MODE=sample` | about 0.5 GB, about 280 clips | a first try-out |

The official splits: train 3,084 clips (26.4 hours, 75 people) and test 846 clips (6.7 hours, 28 people). A clip
is usable when it decodes to the end, is longer than one second and has at least one annotated interaction.

**Licence.** Charades-Ego is provided by the Allen Institute for AI for non-commercial academic use. It **may not
be redistributed**: never commit `Dataset/`, never share the videos, and show only still frames or short segments
in reports. The licence file is downloaded with the annotations.

**Models.** Downloaded into `Codes/models/`:

| File | Size | Used for |
|---|---|---|
| `yolo11n.pt` | 5.6 MB | Objects, screens and documents, with ByteTrack |
| `mobileclip_blt.ts` | 600 MB | Image and text embeddings (novelty and retrieval) |
| `hand_landmarker.task` | 7.8 MB | Hand landmarks |
| `blaze_face_short_range.tflite` | 0.2 MB | Faces |
| `yolo11n_320.onnx` | 10.6 MB | Exported locally from `yolo11n.pt`; the object detector on the Raspberry Pi |

Each model keeps its own licence (check the upstream project; YOLO11 from Ultralytics is AGPL-3.0).

## 4 · Run the pipeline

Open the notebooks from `Codes/notebooks/` and run them in this order:

| Step | Notebook | What happens | Time |
|---|---|---|---|
| 1 | `00_setup_data_and_models` | Dataset and models | 30–90 min (download) |
| 2 | `03_feature_extraction` | Builds the split by person (about 80 % of the training people for fitting, 20 % for choosing) and runs the perception front-end on every clip: quality, motion, objects and tracks, hands, faces, text boxes, privacy masks, and two MobileCLIP embeddings per frame. Results are cached per clip | Several hours to more than a day on CPUs (roughly 0.5–1 s per frame per worker); about 4–10 h on a MacBook with GPU acceleration |
| 3 | `04_selection_and_baselines` | Fits the score weights on train, compares the candidates on validation, fixes the final selector, runs every method once on the test clips | 30–60 min |
| 4 | `05_evaluation` | Test tables, plots, bootstrap intervals, Wilcoxon tests, ablation, failure cases | ~2 min |
| 5 | `07_demo_hud_and_retrieval` | Abstention threshold, last-seen accuracy, HUD video, memory sheet, answer cards | ~5 min |
| 6 | `02_cv_building_blocks` | The CV concepts one by one (blur detection, motion compensation, detection, tracking) | ~3 min |
| 7 | `06_privacy_stress_test` | Synthetic documents and phone screens, masking strategies, residual exposure | ~5 min |
| 8 | `09_headset_mac_memory_hud` | The live laptop side, with the headset software in loopback mode | ~3 min |

Notes:

- Notebook 01 (`01_common_toolkit`) holds all shared functions; the others load it. You do not run it by itself.
- Notebook 03 starts several copies of `03w_extract_worker.ipynb` and shows progress every 10 minutes. Test clips
  are processed first, so that the evaluation data is complete if a run is cut short. Stopping and re-running
  continues where it stopped.
- For a quick smoke test, set `EGO_LIMIT=3` before running notebook 03 (three clips per worker).
- All results are written to `outputs/` (figures, CSV tables, `findings.txt`), the fitted weights and thresholds to
  `Codes/cache/`.

## 5 · Full run in one command

From `Codes/notebooks/` (macOS; `caffeinate` keeps the laptop awake with the lid open):

```bash
caffeinate -ims sh -c 'for nb in 00_setup_data_and_models 03_feature_extraction 04_selection_and_baselines \
  05_evaluation 07_demo_hud_and_retrieval 02_cv_building_blocks 06_privacy_stress_test 09_headset_mac_memory_hud; do \
  jupyter nbconvert --to notebook --execute --inplace $nb.ipynb --ExecutePreprocessor.timeout=-1 \
  --ExecutePreprocessor.kernel_name=egoguard || exit 1; done' > ../../outputs/full_run.log 2>&1 &
```

On Linux, leave out `caffeinate -ims`. The loop stops at the first notebook that fails.

## 6 · Your own recordings

1. Record clips of 1–3 minutes with a phone at chest or forehead height (a cheap head strap works). Only film
   people who agreed; use fake documents and dummy screens for privacy tests.
2. Copy the `.mp4` or `.mov` files to `Codes/data/own/` (never committed).
3. Run the last section of notebook 07: it runs the whole pipeline on each file and renders a HUD video.
4. Optional ground truth for scoring: `Codes/data/own/events.csv` with one line per interaction:

   ```
   video,object,action,start,end
   kitchen01,cup,pick up cup,12.4,15.0
   kitchen01,keys,put keys on table,40.2,42.1
   ```

Headset sessions recorded with notebook 08 are saved in `Codes/data/own/headset_<date>_<time>/` and can be scored
the same way.

## 7 · Check the installation

- Notebook 00 prints the Python version and one line per package; every line must say `OK`.
- The zero-shot check in notebook 02 (a few images and captions) confirms that the MobileCLIP weights load
  correctly.
- After notebook 03, `Codes/cache/clip_list.csv` exists and reports 0 people shared between any two splits.
- After notebook 05, `outputs/findings.txt` summarises the test results in a few lines.

## 8 · Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `No pretrained weights loaded for model 'MobileCLIP-B'. Model initialized randomly.` | Expected: the weights are copied from the TorchScript file in the next step | None |
| `moov atom not found` in notebooks 00 or 03 | Expected in sample mode (the last video is cut) or for a broken video; the clip is skipped | None. To retry a broken video, delete it and run notebook 00 again (missing files are re-downloaded) |
| The download was interrupted | Network problem | Run notebook 00 again; it continues from the saved byte offset |
| `KeyError: 'final_method'` in notebook 05 | `Codes/cache/weights.json` is from an older version of the code | Re-run notebook 04, which rewrites the file |
| Notebook 05 finds no clips | The per-frame features are not there | Run notebook 03 first |
| `Kernel not found: egoguard` when notebooks start each other | The kernel is not registered | `python -m ipykernel install --user --name egoguard`, or set `EGO_KERNEL=python3` |
| Everything runs on the CPU although a GPU exists | Notebook 03 found that the GPU gives different answers, or the device is forced | Check the printed lines in notebook 03, section 2; `EGO_DEVICE` overrides |
| The run stops when the laptop lid is closed | Sleep | Use the `caffeinate` command above |
| The HUD video is missing or stays `.tmp.mp4` | `ffmpeg` is not installed | Install ffmpeg and re-run notebook 07 |
| `mediapipe` does not install on the Raspberry Pi | No wheel for that Python version | Skip it: notebook 08 falls back to OpenCV YuNet, then to the Haar cascade |
| The laptop cannot reach the Pi (or the reverse) | College or office Wi-Fi blocks device-to-device traffic | Use a phone hotspot for both devices |
| Out of disk space | Dataset, features, models and the environment together need about 9 GB | Use `EGO_DATA_MODE=sample`, or move the dataset with `EGO_DATASET_DIR` |

## 9 · Disk use and cleaning up

| Folder | Contents | Safe to delete? |
|---|---|---|
| `Dataset/` | Charades-Ego videos and annotations | Yes; notebook 00 downloads again |
| `Codes/cache/features/` | Per-frame features (derived from the dataset) | Yes; notebook 03 rebuilds them (slow) |
| `Codes/cache/` (the small JSON and CSV files) | Fitted weights, thresholds, selections | No: notebooks 05–09 need them; rebuild with notebooks 03, 04 and 07 |
| `Codes/models/` | Downloaded models | Yes; notebook 00 downloads again |
| `Codes/data/own/headset_*/`, `outputs/headset_session/` | Masked frames of headset sessions | Yes, unless you need them for evaluation |
