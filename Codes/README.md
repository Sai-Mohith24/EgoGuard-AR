# EgoGuard-AR — prototype

Privacy-aware, motion- and interaction-aware keyframe selection for egocentric (first-person) video.
CVIP semester project (Enku Sai Mohith, K. Pushpak Siva Sai).

Project-wide documentation: [README](../README.md) · [plan](../plan.md) · [agent guide](../agent.md) ·
[setup](../docs/SETUP.md) · [architecture](../docs/ARCHITECTURE.md) · [results](../docs/RESULTS.md) ·
[hardware](../docs/HARDWARE.md).

The system watches first-person video, scores every frame for **novelty (N)**, **camera-compensated
motion (M)**, **hand–object interaction (O)** and **image quality (Q)**, masks faces, screens and text
with a **hard privacy gate**, and keeps only a small budget of frames (for example 10 %) as a
searchable, redacted visual memory. A HUD answers "where did I last see my …?". A Raspberry Pi 5
headset (notebooks 08–09) runs the privacy gate on the wearable itself.

## Folder layout

```
Project files/
├── EgoGuard-AR_Implementation_Plan.pdf   the plan (also a live Claude Doc)
├── Dataset/                              Charades-Ego, downloaded by notebook 00 (~6 GB, never share it)
│   ├── CharadesEgo/                        annotations + license
│   └── CharadesEgo_v1_480/                 3,930 first-person videos
├── outputs/                              figures, CSV tables, HUD videos, extraction logs (written by the notebooks)
└── Codes/                                all code (this folder)
    ├── README.md                         this file
    ├── requirements.txt                  Python packages
    ├── 10_glasses_cad_model.ipynb        CAD of the headset, version 2 (run from this folder)
    ├── 11_glasses_compact_cad.ipynb      CAD of the compact glasses, version 3 (run from this folder)
    ├── notebooks/                        run in order (all outputs are saved inside)
    │   ├── 00_setup_data_and_models.ipynb  full dataset download (resumable) + models
    │   ├── 01_common_toolkit.ipynb         shared functions (other notebooks %run it)
    │   ├── 02_cv_building_blocks.ipynb     CVIP concepts + blur / motion experiments
    │   ├── 03_feature_extraction.ipynb     train/val/test split by person + parallel feature extraction
    │   ├── 03w_extract_worker.ipynb        one extraction worker (started by 03, not by hand)
    │   ├── 04_selection_and_baselines.ipynb fit on train, choose on validation, run on test
    │   ├── 05_evaluation.ipynb             test tables, plots, statistics, ablation
    │   ├── 06_privacy_stress_test.ipynb
    │   ├── 07_demo_hud_and_retrieval.ipynb teacher demo: HUD video, memory, queries
    │   ├── 08_headset_pi_capture.ipynb     runs ON THE RASPBERRY PI: camera, quality, privacy masking, send
    │   └── 09_headset_mac_memory_hud.ipynb runs on the MacBook: live memory, selection, HUD page
    ├── cache/                            clip list, fitted weights and thresholds; extracted features in `cache/features/` (lets 04–09 run in minutes)
    ├── data/own/                         your own recordings and headset sessions
    └── models/                           downloaded by 00
```

Because this folder is named `Codes`, the notebooks save results to `../outputs` and the dataset to
`../Dataset`. If the code folder has another name, both go inside it instead (`outputs/`,
`data/charades/`); see `OUT` and `CHARADES` in `01_common_toolkit.ipynb`.

## Data split (train / validation / test, by person)

| Split | Source | Used for |
|---|---|---|
| train | ~80 % of the people in the official Charades-Ego train split | fitting weights, α, thresholds, learned selectors |
| validation | the other ~20 % of those people | choosing the final selector and the answer threshold τ |
| test | the official test split (846 clips, 28 people in the full set; the committed results use the 63 clips of the sample-mode download) | reported once, in notebook 05 |

## Quick start (MacBook)

```bash
cd "Project files/Codes"
python3 -m venv ~/egoguard-venv && source ~/egoguard-venv/bin/activate
pip install -r requirements.txt
python -m ipykernel install --user --name egoguard --display-name "EgoGuard (venv)"
jupyter lab
```

## Full run (overnight)

Download (30–90 min) + features for ~240,000 frames (several hours) + training and evaluation.
Keep the MacBook plugged in with the lid open. Everything is resumable: if it stops, run the same
command again.

```bash
cd "Project files/Codes/notebooks"
caffeinate -ims sh -c 'for nb in 00_setup_data_and_models 03_feature_extraction 04_selection_and_baselines 05_evaluation 07_demo_hud_and_retrieval 02_cv_building_blocks 06_privacy_stress_test 09_headset_mac_memory_hud; do jupyter nbconvert --to notebook --execute --inplace $nb.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=egoguard || exit 1; done' > ../../outputs/full_run.log 2>&1 &
```

## Data and license

Charades-Ego (Allen Institute for AI) is used because it needs no license application and has
time-stamped actions with objects. It is for **non-commercial academic use only and may not be
redistributed**: do not upload `Dataset/` to GitHub or share it. Ego4D (the proposal's main benchmark)
can be added once your license is approved.

## Your own recordings

Put `.mp4`/`.mov` files in `data/own/` and run the last section of notebook 07, or record with the
headset (notebook 08). Only record people who agreed, and use fake documents / dummy screens for
privacy tests.
