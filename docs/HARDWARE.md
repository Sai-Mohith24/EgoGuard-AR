# Hardware: the EgoGuard-AR headset

The wearable side of the project: a Raspberry Pi 5 with a camera on a head strap or a pair of glasses, and the
laptop that keeps the memory. This page holds the bill of materials, the build steps, the software setup, the
time budget, the three CAD designs and the risks. System design: [ARCHITECTURE.md](ARCHITECTURE.md#6--live-headset-design).
Schedule: [plan.md](../plan.md#5--headset-build-schedule-6-weeks-15-december-to-25-january).

**Status (15 December 2026):** the software (notebooks 08 and 09) is complete and tested in loopback mode on a
laptop; the CAD designs are complete; the headset itself is **not built yet**, so there are no measurements from a
real Raspberry Pi.

## Contents

1. [What the headset does](#1--what-the-headset-does)
2. [Bill of materials](#2--bill-of-materials)
3. [Build and set up the Pi](#3--build-and-set-up-the-pi)
4. [Run the headset](#4--run-the-headset)
5. [Time budget on the Pi](#5--time-budget-on-the-pi)
6. [Test checklist](#6--test-checklist)
7. [CAD designs](#7--cad-designs)
8. [Risks and fallbacks](#8--risks-and-fallbacks)
9. [Consent and care](#9--consent-and-care)

## 1 · What the headset does

The headset follows one privacy rule: **the device that owns the camera runs the privacy gate.**

```mermaid
flowchart LR
    CAM["Camera Module 3 Wide<br/>forehead, tilted 20° down"] --> PI["Raspberry Pi 5<br/>2 fps · drop blurry frames<br/>faces, screens, text to opaque masks"]
    PI -- "masked JPEG + scores, Wi-Fi" --> MAC["Laptop<br/>embeddings, tracking, selection every 20 s<br/>memory and HUD"]
    MAC --> PHONE["Phone or laptop browser<br/>live HUD and question box"]
```

The Pi samples two frames per second, drops frames that are too blurry, and masks faces, screens and text with
opaque boxes before anything leaves the device. The laptop keeps about 10 % of the received frames as the visual
memory and shows a live HUD. At the end, a question such as "where did I leave my keys?" is answered with the last
stored frame that shows the object and its time, or with "not sure" for something that was never seen.

The recording sessions also produce the team-recorded test clips promised in the project proposal.

## 2 · Bill of materials

The recommended build costs about ₹16,500 with a Pi 5 with 2 GB, or about ₹22,000 with 4 GB. Prices were checked on
14 December 2026; Pi prices rose several times in 2026 and some items were sold out. **Ask the college lab first:** a
lent Pi and camera reduce the cost to the strap, cable and power bank.

| Part | Why it is needed | Price (₹) | Where |
|---|---|---|---|
| Raspberry Pi 5, 2 GB (recommended) | Capture, blur check and privacy masking. The Pi runs headless, so 2 GB is enough | 7,869 (sold out when checked) | Robocraze |
| or Raspberry Pi 5, 4 GB | Same, with more headroom | 13,455 | Robocraze |
| Camera Module 3 Wide (120°) | Wide view so that the hands and the object are both in frame | 4,379 | Robocraze |
| Pi 5 camera cable, 22-pin to 15-pin, 500 mm | The Pi 5 has a small camera connector; 500 mm reaches from the forehead to the back of the strap | 372 (sold out when checked) | Robocraze |
| Active Cooler for Pi 5 | Stops the Pi from slowing down when the detectors run non-stop | about 600–800 | ThinkRobotics guide |
| microSD card, 64 GB (A1 or A2) | Raspberry Pi OS, the models and recorded sessions | about 500–900 | ThinkRobotics guide |
| USB-C power bank, 20,000 mAh, 5 V / 3 A output | Powers the headset while walking | about 1,500–2,500 (not checked) | any electronics shop |
| Head strap (GoPro style), zip ties, foam tape | Camera on the forehead, Pi on the back strap | about 400–700 (not checked) | electronics or sports shop |
| Official 27 W USB-C power supply (optional) | Bench power at the desk; a laptop USB-C charger also works | 1,655 | Robocraze |

**No AI accelerator is needed:** at two frames per second the Pi 5 CPU should be fast enough for the small
detectors, if the time budget of section 5 holds. If the camera cable is sold out, Evelta and Hubtronics list the
same cable. Order from two shops if the delivery dates differ.

The printed parts and the small hardware of each CAD design are listed in `Hardware/CAD/v2_product/bom.csv` and
`Hardware/CAD/v3_compact/bom.csv`.

## 3 · Build and set up the Pi

The headset is a head strap with the camera at the forehead and the Pi on the back strap, powered from a power bank
in a pocket. No soldering is needed.

1. **Flash the card.** Raspberry Pi Imager with Raspberry Pi OS Lite (64-bit). In the settings, set a hostname
   (`egoguard`), a username and password, your Wi-Fi, and turn on SSH. Lite has no desktop, which saves memory and
   power.
2. **Fit the cooler and the camera cable.** Press the Active Cooler onto the Pi 5 and plug in its fan lead. Open the
   camera connector latch, insert the 22-pin end with the contacts facing the board, close the latch. The 15-pin end
   goes into the camera.
3. **First boot and camera test.** Power the Pi from the laptop charger, then from a terminal:
   `ssh <username>@egoguard.local`, `rpicam-hello --timeout 5000`, `rpicam-still -o test.jpg`. A picture means the
   camera and cable work.
4. **Install the software** (commands below), then copy the `Codes` folder with `scp` or a USB stick.
5. **Mount it.** Camera at the centre of the forehead, tilted about 20° down so that hands at chest height are in
   view (check with a test picture while sitting at a table). Pi with its cooler on the back strap, held with zip
   ties. Run the cable along the side strap with foam tape so that it cannot bend sharply; the flat cable cracks
   if folded.
6. **Power.** USB-C from the power bank to the Pi. With a normal power bank the Pi warns that the USB ports are
   limited to 600 mA; that is fine because nothing is plugged into them.
7. **Network.** The Pi and the laptop must be on the same Wi-Fi. College Wi-Fi often blocks device-to-device
   traffic, so use a phone hotspot that both join.

**Software on the Pi** (Raspberry Pi OS 64-bit, in the Pi's terminal):

```bash
sudo apt update && sudo apt install -y python3-picamera2 python3-opencv python3-pandas python3-matplotlib
python3 -m venv --system-site-packages ~/egoguard && source ~/egoguard/bin/activate
pip install onnxruntime mediapipe jupyterlab
pip install --no-deps rapidocr-onnxruntime && pip install pyclipper shapely pyyaml six tqdm
jupyter lab --ip 0.0.0.0 --no-browser      # then open http://egoguard.local:8888 on the laptop
```

`--system-site-packages` lets the virtual environment use the camera library from Raspberry Pi OS.
`--no-deps` stops pip from installing a second OpenCV on top of the system one. If `mediapipe` does not install
for your Pi's Python version, skip it: notebook 08 switches to OpenCV's face detector.

The Pi needs these files from a machine that has run notebook 00: `Codes/notebooks/`, `Codes/cache/thresholds.json`
(optional), and from `Codes/models/`: `yolo11n_320.onnx`, `blaze_face_short_range.tflite` and
`hand_landmarker.task`. The text detector of RapidOCR is installed with the package. No PyTorch is needed on the
Pi. If MediaPipe is missing, notebook 08 downloads the small YuNet face detector from the OpenCV model zoo the
first time (or copy `face_detection_yunet_2023mar.onnx` into `Codes/models/`).

## 4 · Run the headset

**Without hardware (loopback).** Notebook 09 builds a two-minute video from four held-out test clips and starts
notebook 08 on it as if it were the camera, on the same laptop. This tests the whole chain (masking, the Wi-Fi
messages, live selection, HUD, questions) before the parts arrive. It is the default (`EGO_LOOPBACK=1`).

**With the headset.** The environment variables are read when a notebook starts, so set them when Jupyter is
launched (or restart the kernel after changing them).

1. On the laptop, start Jupyter with `EGO_LOOPBACK=0` and run notebook 09. It waits for frames and prints the HUD
   address, `http://<laptop>.local:8765/hud`.
2. On the Pi, from `Codes/notebooks`:
   `EGO_MAC_URL=http://<laptop>.local:8765 jupyter lab --ip 0.0.0.0 --no-browser`. Open
   `http://egoguard.local:8888` in the laptop's browser and run notebook 08. `EGO_SOURCE=camera` is the default;
   `EGO_SECONDS` sets the length of one recording (default 120 s).
3. Open the HUD page on a phone held at eye level; it stands in for the glasses display.
4. Stop notebook 08 with the stop button; everything recorded so far is kept. Notebook 09 closes the last window
   60 s after the last frame arrives.

**What crosses the Wi-Fi.** One JSON message per frame: the masked JPEG as text (base64) and the numbers the laptop
needs (time, Laplacian variance, FFT ratio, dark and bright share, global and residual motion, counts of faces,
screens and text lines, masked area, eligibility, and the privacy boxes). The raw frame is deleted on the Pi right
after masking, and the masked frames are also saved on the Pi in `data/own/headset_<date>_<time>/`.

**Scoring a session.** Add the interactions you performed to `data/own/events.csv` (columns
`video,object,action,start,end`) and score the session like a Charades-Ego test clip.

## 5 · Time budget on the Pi

At 2 fps the Pi has 500 ms per frame. The text detector is the slowest step, which is why it runs on every second
frame and its boxes are carried forward. Notebook 08 measures each step on the device and saves a latency chart, so
the first run on the Pi tells whether 2 fps can be kept.

For comparison, the loopback test on a 4-core x86 laptop needed about 93 ms per frame for the headset side. A Pi 5
is slower than a laptop CPU; whether everything fits into 500 ms is exactly what the first run on the Pi must
show.

If the total is above 500 ms, in this order: `EGO_OCR_EVERY=3`, a lower frame rate, or YOLO at 256 px.

## 6 · Test checklist

| Checkpoint | Must work |
|---|---|
| End of week 2 | The Pi masks frames and sends them to the laptop at 2 fps (loopback video as source) |
| End of week 3 | Live end-to-end demo: camera on the strap, HUD on a phone over a hotspot |
| End of week 5 | 60-minute battery and heat test: `vcgencmd get_throttled` stays at `0x0`; full rehearsal with someone who has not seen the system |

Before the first live session, check: camera view with `rpicam-still -o test.jpg` (hands at chest height in the
lower half of the picture), masks appear on the HUD, the memory fills at about 10 % of the frames, a question about
an object seen is answered with a frame and a time, and a question about an object never shown gets "not sure".

## 7 · CAD designs

Three parametric designs are in `Hardware/CAD/`. Each has STL files for printing, STEP files for editing, renders
and a bill of materials.

| | v1 · head strap | v2 · product version | v3 · compact glasses |
|---|---|---|---|
| Folder | `Hardware/CAD/exports/` | `Hardware/CAD/v2_product/` | `Hardware/CAD/v3_compact/` |
| Made by | `egoguard_glasses.py` + `render.py` (build123d) | `Codes/10_glasses_cad_model.ipynb` (CadQuery) | `Codes/11_glasses_compact_cad.ipynb` (CadQuery) |
| Printed parts | 7: frame front, camera pod and cover, two temples, Pi pod base and lid | Frame, camera bezel, privacy shutter, brow cover, temple covers, two temples, Pi pod base and lid | Frame, camera back cover, flex covers, two temples, neck pod base and lid |
| Camera | Camera Module 3 Wide in a pod on the brow | The same, in a pod on the brow, behind a bezel with a physical sliding shutter and a recording LED | Spy-style camera with an 8.5 mm head in the middle of the bridge |
| Cable | Ribbon inside the right temple | Ribbon hidden in a groove in the brow and the right temple | Thin flex hidden in the top bar and the right temple |
| Pi 5 | Pod on a 25 mm back strap | Pod on the back of the head with a cooling grille and service openings | Neck pod on a cord, or clipped to a collar or shirt pocket |
| Hinges | M2 screws as hinge pins | Fixed temples (the ribbon cannot crease) | Folding barrel hinges with a steel pin in a brass tube |

<p align="center">
  <img src="../Hardware/CAD/v3_compact/renders/01_hero.png" alt="Compact glasses, version 3" width="410">
  <img src="../Hardware/CAD/v3_compact/renders/08_exploded.png" alt="Compact glasses, exploded view" width="410">
</p>
<p align="center"><sub>Version 3 compact glasses: hero view and exploded view (renders of the CAD model).</sub></p>

**Rebuild v1** after changing a size:

```bash
cd Hardware/CAD
python egoguard_glasses.py && python render.py     # needs build123d, trimesh, matplotlib
```

All main sizes are at the top of `egoguard_glasses.py`. The script writes STEP and STL files of every printed part,
an assembly STEP and a coloured GLB into `exports/`.

**Rebuild v2 or v3:** run notebook 10 or 11 from the `Codes` folder. It rebuilds every part from one parameter table,
checks that no part passes through another (and, for v3, that the temples clear each other when folded), estimates
the weight, renders the pictures and exports STL (in print orientation), STEP, DXF for the lenses and a bill of
materials. Both notebooks need `cadquery` and `vtk` (`pip install cadquery vtk`).

**Printing and fitting (v1).** PETG or PLA, 0.2 mm layers, 3 walls, 25 % infill; the seven parts need under 120 g of
filament. Use PETG, not PLA, for anything that holds the Pi: it can reach 60–70 °C. The dimensions come from
published drawings and were **not measured on real parts**. Check with calipers before printing and change the value
at the top of the script:

- Camera Module 3 Wide: M2 hole spacing (21 × 12.5 mm) and the lens position (9.5 mm below the top edge).
- Pi 5: the USB-C position (11.2 mm from the board end) and where the camera connector sits under the lid's slot.
- Head fit: `EYE_DX` (34 mm, i.e. 68 mm between the lens centres) and `TEMPLE_L` (162 mm).
- The camera cable crosses the right hinge: leave a 15 mm loop there and never fold it sharply.

The full print settings and bought parts of v2 and v3 are in their `bom.csv` files; the assembly steps are in the
last section of notebooks 10 and 11.

**3D viewer.** `Shared Files/EgoGuard-AR glasses CAD/index.html` and `Hardware/CAD/viewer/index.html` are
standalone pages (rotate, zoom, hide parts). They load a 3D library from the internet and the model over HTTP, so
serve the folder instead of opening the file directly:

```bash
cd "Shared Files/EgoGuard-AR glasses CAD" && python -m http.server 8000    # open http://localhost:8000
```

## 8 · Risks and fallbacks

| Risk | Early warning | Fallback |
|---|---|---|
| Parts sold out or late | No delivery date by 20 December | Order from a second shop, borrow a Pi from the college lab, or record with a phone on the head strap and run loopback mode on that video |
| Pi too slow for 2 fps | Latency chart of notebook 08 above 500 ms | Text detector every third frame, 1.5 fps, or YOLO at 256 px |
| `mediapipe` does not install on the Pi | pip error during setup | Built-in fallback to OpenCV YuNet or the Haar cascade |
| College Wi-Fi blocks Pi-to-laptop traffic | Notebook 08 shows failed sends | Phone hotspot for both devices; the Pi also saves every masked frame locally |
| Camera cable cracks | Camera not detected (`rpicam-hello` fails) | Spare cable, foam tape as strain relief, no sharp folds |
| Pi overheats and slows down | `vcgencmd get_throttled` is not `0x0` | Active Cooler; keep the Pi uncovered on the strap |
| Power bank cuts out | Pi reboots during a walk | 60-minute battery test in week 5; carry the bank in a pocket, not on the strap |
| Filming people without consent | – | Only people who agreed; fake documents and dummy screens; show only masked frames |
| Bystanders are not recognised by the short-range face model | Missed faces in the session frames | Swap in a stronger detector (SCRFD or EgoBlur) on the laptop side of the study, and report the limitation |

## 9 · Consent and care

- Record only people who agreed to be filmed, and tell them what is stored.
- Use fake documents and dummy screens for privacy tests; never real ID cards, receipts or unlocked phones.
- Show only masked frames in demos, screenshots and videos.
- The camera cable is fragile: no sharp folds, strain relief with foam tape.
- Keep the Pi uncovered; it gets warm when the detectors run continuously.
