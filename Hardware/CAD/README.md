# EgoGuard-AR glasses: CAD model

A parametric model of the whole headset. A glasses frame carries a camera pod on the brow, with the
camera tilted 20° down. The Camera Module 3 Wide cable runs inside the right temple. A Raspberry Pi 5
with its Active Cooler sits in a vented pod on a 25 mm back strap, powered from a USB-C power bank in
a pocket.

Headset bill of materials, build steps and the later designs (version 2 in `v2_product/`, version 3 in
`v3_compact/`) are described in [docs/HARDWARE.md](../../docs/HARDWARE.md).

3D viewer (private to you until you share it): https://claude.ai/artifact/BKjism31vRVofU9W9AJ7QU

## Files

| Path | What |
|---|---|
| `egoguard_glasses.py` | Parametric model (build123d). All main sizes are at the top |
| `render.py` | Writes `renders/*.png` and `exports/egoguard_glasses.glb` |
| `exports/01..07_*.stl` | The seven printed parts, ready for a slicer |
| `exports/01..07_*.step`, `00_assembly_egoguard_glasses.step` | Editable CAD (Fusion 360, Onshape, FreeCAD) |
| `exports/ref_*.stl` | Bought parts for the assembly view only (Pi 5, cooler, camera, lenses, strap, cable). Do not print them |
| `viewer/` | The 3D viewer page and model |

Rebuild after changing a size:

```bash
source ~/cad-venv/bin/activate
cd "Project files/Hardware/CAD"
python egoguard_glasses.py && python render.py
```

## Printed parts (PETG or PLA, 0.2 mm, 3 walls, 25 % infill)

| Part | Size (mm) | Print |
|---|---|---|
| 01 frame front | 140 x 17 x 46 | front face down |
| 02 camera pod | 32 x 26 x 36 | back down, supports for the lens window |
| 03 camera pod cover | 32 x 2 x 32 | flat |
| 04 right temple (cable channel) | 6 x 165 x 28 | on its side |
| 05 left temple | 6 x 165 x 28 | on its side |
| 06 Pi pod base | 109 x 12 x 64 | bottom down |
| 07 Pi pod lid | 93 x 18 x 64 | top down |

Total solid volume is 96 cm³, so it needs under 120 g of filament.

## Check before printing

These numbers come from the published drawings and were not measured on the real parts. Measure them
with calipers and change the value at the top of `egoguard_glasses.py` if one is off:

- Camera Module 3 Wide: M2 hole spacing (21 x 12.5 mm) and the lens position (9.5 mm below the top edge).
- Pi 5: the USB-C position (11.2 mm from the board end) and where the camera connector sits under the
  lid's cable slot (`pi_xy(45, 50)` in `pod_lid_local`).
- Head fit: `EYE_DX` (34 mm = 68 mm between the lens centres) and `TEMPLE_L` (162 mm).

The camera cable crosses the right hinge. Leave a 15 mm loop there, and never fold the cable sharply.
