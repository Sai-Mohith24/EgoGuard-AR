# EgoGuard-AR

**Privacy-Aware Egocentric Computer Vision and Adaptive Visual Memory for Smart Glasses**
CV & IP semester project, Sem 6 — Enku Sai Mohith, K. Pushpak Siva Sai.

EgoGuard-AR picks a small budget of keyframes (for example 10 %) from first-person video. Every frame is
scored for novelty, camera-compensated motion, hand–object interaction and image quality, and a hard
privacy gate masks faces, screens and text before anything is stored. The kept frames form a searchable,
redacted visual memory, and a HUD answers questions like "where did I last see my keys?". A Raspberry Pi 5
headset runs the privacy gate on the wearable itself.

## Results so far (test split, ~10 % of frames kept)

| Method | Evidence recall | Sharp-evidence recall | R@1 | R@3 |
|---|---|---|---|---|
| Uniform | 94.18 | 87.72 | 71.09 | 90.89 |
| K-means | 89.82 | 83.36 | 69.33 | 90.49 |
| EgoGuard (tuned w) | 91.28 | **90.63** | 66.06 | **91.96** |
| EgoGuard (learned) | 93.70 | 84.01 | 69.33 | 89.58 |
| Full memory (88 %) | 98.71 | 96.93 | 70.13 | 85.28 |

Full tables are in `outputs/` (`table_main_10pct.csv`, `table_ablation.csv`, `table_privacy.csv`, …).

## Repository layout

```
├── EgoGuard-AR_Implementation_Plan.pdf      project plan
├── EgoGuard-AR_Hardware_Prototype_Plan.pdf  headset plan
├── Codes/                 notebooks 00–11, requirements, small cached weights/thresholds (see Codes/README.md)
├── outputs/               figures, CSV tables, HUD demo video, run log
├── Hardware/CAD/          parametric glasses model (build123d), STL/STEP exports, renders, v2/v3 designs
└── Shared Files/          standalone 3D viewer of the glasses CAD
```

## Getting started

```bash
cd Codes
python3 -m venv ~/egoguard-venv && source ~/egoguard-venv/bin/activate
pip install -r requirements.txt
jupyter lab
```

Run `notebooks/00_setup_data_and_models.ipynb` first: it downloads Charades-Ego and the models into
`Dataset/` and `Codes/models/`. Then run `03_feature_extraction.ipynb` to rebuild `Codes/cache/features/`.
Notebooks 04–09 then run in minutes. Details are in [Codes/README.md](Codes/README.md).

## What is not in this repo, and why

- **`Dataset/`** — Charades-Ego (Allen Institute for AI) is licensed for non-commercial academic use and
  **may not be redistributed**. Each teammate downloads it with notebook 00.
- **`Codes/cache/features/`** — per-frame features derived from the dataset videos; regenerate with notebook 03.
- **Downloaded models, own recordings, local backups and virtual environments.**
