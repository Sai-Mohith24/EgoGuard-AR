"""Renders PNG views of the assembly and writes a coloured GLB for the 3D viewer.
Run after egoguard_glasses.py:  python render.py"""
from pathlib import Path
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

EXP = Path(__file__).with_name("exports")
REN = Path(__file__).with_name("renders"); REN.mkdir(exist_ok=True)
COL = {"01": "#24262b", "02": "#24262b", "03": "#3d4249", "04": "#2e3137", "05": "#2e3137",
       "06": "#2e3137", "07": "#d96b1f", "ref_pi5_board": "#1a7333", "ref_pi5_active_cooler": "#b4b8bf",
       "ref_pi5_ports": "#cfd0d4", "ref_camera_board": "#1a7333", "ref_camera_lens": "#0d0d0d",
       "ref_lens": "#8fc0f2", "ref_strap": "#4d525c", "ref_cable": "#d9a633"}

def colour(name):
    for k, v in COL.items():
        if name.startswith(k):
            return v
    return "#888888"

meshes = {p.stem: trimesh.load(p) for p in sorted(EXP.glob("*.stl"))}

scene = trimesh.Scene()
for name, m in meshes.items():
    m = m.copy()
    rgb = [int(colour(name)[i:i + 2], 16) for i in (1, 3, 5)]
    alpha = 110 if name.startswith("ref_lens") else 255
    m.visual = trimesh.visual.ColorVisuals(m, face_colors=rgb + [alpha])
    # GLB / three.js are Y-up: rotate our Z-up model
    m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    scene.add_geometry(m, node_name=name, geom_name=name)
scene.export(EXP / "egoguard_glasses.glb")

LIGHT = np.array([0.4, 0.6, 0.8]); LIGHT /= np.linalg.norm(LIGHT)

def draw(ax, names, elev, azim, title):
    for name in names:
        m = meshes[name]
        base = np.array(matplotlib.colors.to_rgb(colour(name)))
        shade = 0.45 + 0.55 * np.clip(np.abs(m.face_normals @ LIGHT), 0, 1)
        fc = np.clip(base[None] * shade[:, None] + 0.12 * shade[:, None], 0, 1)
        alpha = 0.35 if name.startswith("ref_lens") else 1.0
        pc = Poly3DCollection(m.vertices[m.faces], facecolors=np.c_[fc, np.full(len(fc), alpha)], linewidths=0)
        ax.add_collection3d(pc)
    pts = np.vstack([meshes[n].vertices for n in names])
    c, r = (pts.max(0) + pts.min(0)) / 2, (pts.max(0) - pts.min(0)).max() / 2 * 0.62
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(title, fontsize=11)

ALL = list(meshes)
FRONT_ONLY = [n for n in ALL if not (n.startswith("06") or n.startswith("07") or n.startswith("ref_pi5") or n in ("ref_strap",))]
views = [("assembly_three_quarter", ALL, 22, 35, "EgoGuard-AR glasses: full assembly"),
         ("assembly_side", ALL, 0, 0, "Side view (camera tilted 20 degrees down)"),
         ("assembly_top", ALL, 89, -90, "Top view"),
         ("glasses_front", FRONT_ONLY, 10, 62, "Front: camera pod on the brow"),
         ("pi_pod", [n for n in ALL if n.startswith(("06", "07", "ref_pi5"))], 30, 120, "Rear pod: Raspberry Pi 5 + Active Cooler")]
for fname, names, el, az, title in views:
    fig = plt.figure(figsize=(7, 6), dpi=150); ax = fig.add_subplot(projection="3d")
    draw(ax, names, el, az, title); fig.tight_layout(); fig.savefig(REN / f"{fname}.png"); plt.close(fig)
    print("wrote", fname)

# exploded sheet of the printed parts
printed = [n for n in ALL if n[:2].isdigit()]
fig = plt.figure(figsize=(14, 8), dpi=130)
for i, name in enumerate(printed):
    ax = fig.add_subplot(2, 4, i + 1, projection="3d")
    draw(ax, [name], 25, -60, name)
fig.suptitle("Printed parts (PLA/PETG, 0.2 mm layers)"); fig.tight_layout(); fig.savefig(REN / "printed_parts.png"); plt.close(fig)
print("wrote printed_parts")
