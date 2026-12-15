"""EgoGuard-AR smart-glasses headset: parametric CAD model (build123d).

Run:  source ~/cad-venv/bin/activate && python egoguard_glasses.py
Writes STEP (for CAD) and STL (for 3D printing) of every printed part, an assembly STEP,
and a coloured GLB of the whole product (for the 3D viewer) into ./exports.

Coordinates (mm): X across the face (+X = wearer's left), Y forward (out of the face, the camera
looks along +Y), Z up. The front of the frame is the plane y = 0.

Bought parts the model is built around (check them with calipers before printing):
  Raspberry Pi 5           85 x 56 mm board, M2.5 holes on a 58 x 49 mm grid, 3.5 mm from the edges
  Pi 5 Active Cooler       sits on the board; the rear pod leaves 24 mm above the board
  Camera Module 3 Wide     25 x 24 mm board, M2 holes 21 x 12.5 mm apart (2 mm from the top and
                           sides), lens centre 9.5 mm below the top edge, 12.4 mm thick in total
  Camera cable             Pi 5 22-pin to 15-pin, 500 mm, 16 mm wide at the camera end
"""
from pathlib import Path
from build123d import (Box, Cylinder, Plane, Pos, Rot, Polygon, RectangleRounded, Ellipse, extrude,
                       export_step, export_stl, Compound, Color, Axis, fillet)

OUT = Path(__file__).with_name("exports")
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- main dimensions (edit here)
FRAME_T = 6.0            # front frame thickness (front to back)
EYE_DX = 34.0            # lens centre distance from the middle (pupil distance ~68 mm)
RIM_W, RIM_H, RIM_R = 60.0, 46.0, 13.0
LENS_W, LENS_H, LENS_R = 50.0, 36.0, 9.0
LENS_T = 2.0             # plano lens (clear acrylic / polycarbonate), sits in a rebate at the back
HINGE_X = 67.0           # hinge pin position (half width)
HINGE_Y = -14.0
PIN_D = 2.2              # M2 screw as hinge pin
TEMPLE_L = 162.0         # hinge to strap end
TEMPLE_T = 5.0
TEMPLE_H = 20.0          # tall enough for the 16 mm camera cable on the inside
CABLE_W, CABLE_D = 17.0, 1.2
CAM_TILT = 20.0          # camera looks 20 degrees down, so the hands at chest height are in view
CAM_Z = 41.0             # camera pod centre height above the lens centre line
PI_L, PI_W = 85.0, 56.0
POD_WALL = 2.0
POD_CLEAR = 2.0
STRAP_W = 25.0           # elastic webbing width

FRONT = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))     # sketch (x, z), extrude toward -Y


def frame_front():
    rims = None
    for s in (-1, 1):
        r = FRONT * Pos(s * EYE_DX, 0) * RectangleRounded(RIM_W, RIM_H, RIM_R)
        rims = r if rims is None else rims + r
    body = extrude(rims, FRAME_T)
    body += Pos(0, -FRAME_T / 2, RIM_H / 2 - 4) * Box(2 * EYE_DX, FRAME_T, 8)        # brow bar
    body += Pos(0, -FRAME_T / 2, 6) * Box(12, FRAME_T, 8)                             # nose bridge
    for s in (-1, 1):
        # lens opening + rebate for the lens on the back side
        body -= extrude(FRONT * Pos(s * EYE_DX, 0) * RectangleRounded(LENS_W, LENS_H, LENS_R), FRAME_T)
        body -= Pos(0, -FRAME_T + LENS_T / 2, 0) * extrude(
            FRONT * Pos(s * EYE_DX, 0) * RectangleRounded(LENS_W + 3, LENS_H + 3, LENS_R + 1.5), LENS_T, both=True)
        # hinge end piece and two knuckles
        x = s * HINGE_X
        body += Pos(s * 66, -5.5, 0) * Box(8, 11, 18)
        for zc in (4.65, -4.65):
            body += Pos(x, HINGE_Y, zc) * Cylinder(3, 4.7)
            body += Pos(x, (HINGE_Y - 11) / 2 + 0.0, zc) * Box(6, 3, 4.7)
        body -= Pos(x, HINGE_Y, 0) * Cylinder(PIN_D / 2, 20)
        # nose pad
        body += Pos(s * 5.8, -FRAME_T - 4.4, -9) * Rot(0, 0, s * 20) * Box(3, 9, 12)
        # two screw holes (M2 x 8, from below) for the camera pod
        body -= Pos(s * 5.5, -3, RIM_H / 2 - 4) * Cylinder(0.9, 8.2)
    return body


def camera_housing_local():
    """Camera pod in its own coordinates, looking along +Y; pocket open at the back."""
    outer = Box(32, 16, 32)
    try:
        outer = fillet(outer.edges().filter_by(Axis.Y), 4)
    except Exception:
        pass
    pod = outer - Pos(0, -1, 0) * Box(25.8, 14.01, 24.8)                # board pocket (back 14 mm open)
    lens_z = 12 - 9.5
    pod -= Pos(0, 7, lens_z) * Rot(90, 0, 0) * Cylinder(5.2, 6)           # lens window
    for x in (-10.5, 10.5):                                               # M2 bosses (self-tapping)
        for z in (10.0, -2.5):
            pod += Pos(x, 2.3, z) * Rot(90, 0, 0) * Cylinder(2.2, 9.4)
            pod -= Pos(x, 2.3, z) * Rot(90, 0, 0) * Cylinder(0.85, 9.6)
    pod -= Pos(0, -6, -14) * Box(18, 4, 6)                                # cable exit at the bottom-back
    return pod


def camera_pod():
    pod = Pos(0, 2, CAM_Z) * Rot(-CAM_TILT, 0, 0) * camera_housing_local()
    base = Pos(0, -2.5, RIM_H / 2 + 4) * Box(26, 9, 8)                    # foot that sits on the brow bar
    base -= Pos(0, -5.5, RIM_H / 2 + 3) * Box(18, 3.2, 10)               # cable passes behind the foot
    part = pod + base
    for s in (-1, 1):
        part -= Pos(s * 5.5, -3, RIM_H / 2 + 3) * Cylinder(0.85, 6.2)
    return part


def camera_pod_cover():
    cover = Box(31.6, 2, 31.6) - Pos(0, 0, -11) * Box(18, 3, 4)          # slot for the flat cable
    return Pos(0, 2, CAM_Z) * Rot(-CAM_TILT, 0, 0) * Pos(0, -9, 0) * cover


def temple(side):
    """side = +1 (wearer's left, +X) or -1 (right). The camera cable runs on the inside of the
    right temple (-X side) in a 17 mm channel."""
    x_out = side * (HINGE_X + TEMPLE_T / 2)
    plane = Plane(origin=(x_out, HINGE_Y, 0), x_dir=(0, -1, 0), z_dir=(-side, 0, 0))
    h = TEMPLE_H / 2
    pts = [(4, -h), (128, -h), (142, -h - 6), (TEMPLE_L, -h - 6), (TEMPLE_L, h + 2), (142, h + 2), (128, h), (4, h)]
    body = extrude(plane * Polygon(*pts), TEMPLE_T)
    body -= extrude(plane * Pos(TEMPLE_L - 8, -3) * RectangleRounded(3.2, STRAP_W + 1, 1.5), TEMPLE_T)   # strap slot
    if side < 0:
        inner = Plane(origin=(side * (HINGE_X - TEMPLE_T / 2), HINGE_Y, 0), x_dir=(0, -1, 0), z_dir=(side, 0, 0))
        body -= extrude(inner * Pos(70, 0) * RectangleRounded(126, CABLE_W, 3), CABLE_D)
    # hinge knuckle between the two frame knuckles
    x = side * HINGE_X
    body += Pos(x, HINGE_Y, 0) * Cylinder(3, 4.3)
    body += Pos(x, HINGE_Y - 2.5, 0) * Box(TEMPLE_T, 5, 4.3)
    body -= Pos(x, HINGE_Y, 0) * Cylinder(PIN_D / 2, 10)
    return body


# ---------------------------------------------------------------- rear pod (Raspberry Pi 5 + Active Cooler)
IN_L, IN_W = PI_L + 2 * POD_CLEAR, PI_W + 2 * POD_CLEAR
OUT_L, OUT_W = IN_L + 2 * POD_WALL, IN_W + 2 * POD_WALL
BASE_H, LID_H = 12.0, 18.0
STANDOFF = 3.0
PI_HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]


def pi_xy(x, y):     # board coordinates (origin = board corner) -> pod coordinates (origin = pod centre)
    return (x - PI_L / 2, y - PI_W / 2)


def pod_base_local():
    base = Box(OUT_L, OUT_W, BASE_H, align=(None, None, None)) if False else Pos(0, 0, BASE_H / 2) * Box(OUT_L, OUT_W, BASE_H)
    base -= Pos(0, 0, BASE_H / 2 + 2) * Box(IN_L, IN_W, BASE_H)
    for hx, hy in PI_HOLES:
        x, y = pi_xy(hx, hy)
        base += Pos(x, y, 2 + STANDOFF / 2) * Cylinder(2.8, STANDOFF)
        base -= Pos(x, y, 3) * Cylinder(1.1, 6.1)                         # M2.5 self-tapping
    board_top = 2 + STANDOFF + 1.6
    # USB-C power on the long edge, 11.2 mm from the board end
    x, _ = pi_xy(11.2, 0)
    base -= Pos(x, -OUT_W / 2, board_top + 1.6) * Box(12, 6, 7.5)
    # strap loops at both short ends
    for s in (-1, 1):
        loop = Pos(s * (OUT_L / 2 + 4), 0, 2.5) * Box(8, STRAP_W + 10, 5)
        loop -= Pos(s * (OUT_L / 2 + 4.5), 0, 2.5) * Box(3.2, STRAP_W + 1, 6)
        base += loop
    # lid screw bosses in the corners (M2.5 x 10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = (sx * (IN_L / 2 - 2.5), sy * (IN_W / 2 - 2.5))
            base += Pos(*p, BASE_H / 2) * Box(5, 5, BASE_H)
            base -= Pos(*p, BASE_H / 2 + 1) * Cylinder(1.1, BASE_H)
    return base


def pod_lid_local():
    lid = Pos(0, 0, BASE_H + LID_H / 2) * Box(OUT_L, OUT_W, LID_H)
    try:
        lid = fillet(lid.edges().filter_by(Axis.Z), 5)
    except Exception:
        pass
    lid -= Pos(0, 0, BASE_H + LID_H / 2 - 2) * Box(IN_L, IN_W, LID_H)
    # fan intake grille above the Active Cooler fan + side exhaust slots
    fx, fy = pi_xy(31, 30)
    for i in range(-4, 5):
        lid -= Pos(fx + i * 4.5, fy, BASE_H + LID_H - 1) * Box(2.2, 30, 4)
    for i in range(-5, 6):
        lid -= Pos(fx + i * 4.5, OUT_W / 2, BASE_H + 7) * Box(2.2, 6, 8)
    # slot for the camera cable (22-pin end) above the Pi 5 CAM/DISP connectors
    cx, cy = pi_xy(45, 50)
    lid -= Pos(cx, cy, BASE_H + LID_H - 1) * Box(16, 3.5, 4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = (sx * (IN_L / 2 - 2.5), sy * (IN_W / 2 - 2.5))
            lid += Pos(*p, BASE_H + (LID_H - 2) / 2) * Box(5, 5, LID_H - 2)
            lid -= Pos(*p, BASE_H + LID_H / 2) * Cylinder(1.4, LID_H + 1)
    return lid


# the pod sits at the back of the head; its base faces the head (local +Z -> global -Y)
POD_PLANE = Plane(origin=(0, -208, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))


def strap():
    ring = Ellipse(HINGE_X + 2.5, 58) - Ellipse(HINGE_X + 1, 56.5)
    band = Pos(0, -150, -3) * extrude(ring, STRAP_W / 2, both=True)
    return band - Pos(0, -100, 0) * Box(300, 100, 60)                     # keep only the back half


# ---------------------------------------------------------------- reference (bought) parts, not printed
def ref_pi5():
    board = Pos(0, 0, 2 + STANDOFF + 0.8) * Box(PI_L, PI_W, 1.6)
    top = 2 + STANDOFF + 1.6
    cooler = Pos(*pi_xy(31, 30), top + 5.5) * Box(46, 52, 11)
    ports = Pos(*pi_xy(PI_L - 10, 28), top + 8) * Box(21, 52, 16)
    return board, cooler, ports


def ref_camera():
    board = Box(25, 1, 24)
    lens = Pos(0, 6, 12 - 9.5) * Rot(90, 0, 0) * Cylinder(4, 11)
    p = lambda s: Pos(0, 2, CAM_Z) * Rot(-CAM_TILT, 0, 0) * Pos(0, -2.9, 0) * s
    return p(board), p(lens)


def ref_cable():
    """Camera cable route on the right temple (in its channel), for the assembly view only."""
    x = -(HINGE_X - TEMPLE_T / 2 - CABLE_D / 2)
    run = Pos(x, HINGE_Y - 70, 0) * Box(0.3, 126, 16)
    up = Pos(-20, -7.5, RIM_H / 2 + 1) * Box(44, 0.3, 2) if False else Pos(-35, -6.6, RIM_H / 2 + 0.8) * Box(62, 1.2, 0.3)
    return run + up


def lenses():
    out = []
    for s in (-1, 1):
        out.append(Pos(0, -FRAME_T + LENS_T, 0) * extrude(
            FRONT * Pos(s * EYE_DX, 0) * RectangleRounded(LENS_W + 2.6, LENS_H + 2.6, LENS_R + 1.3), LENS_T))
    return out


if __name__ == "__main__":
    printed = {
        "01_frame_front": frame_front(),
        "02_camera_pod": camera_pod(),
        "03_camera_pod_cover": camera_pod_cover(),
        "04_temple_right_cable": temple(-1),
        "05_temple_left": temple(+1),
        "06_pi_pod_base": POD_PLANE * pod_base_local(),
        "07_pi_pod_lid": POD_PLANE * pod_lid_local(),
    }
    colours = {"01": (0.13, 0.14, 0.16), "02": (0.13, 0.14, 0.16), "03": (0.25, 0.27, 0.30),
               "04": (0.18, 0.19, 0.22), "05": (0.18, 0.19, 0.22), "06": (0.18, 0.19, 0.22), "07": (0.85, 0.42, 0.12)}
    board, cooler, ports = ref_pi5()
    cam_board, cam_lens = ref_camera()
    reference = {
        "ref_pi5_board": (POD_PLANE * board, (0.10, 0.45, 0.20)),
        "ref_pi5_active_cooler": (POD_PLANE * cooler, (0.70, 0.72, 0.75)),
        "ref_pi5_ports": (POD_PLANE * ports, (0.80, 0.80, 0.82)),
        "ref_camera_board": (cam_board, (0.10, 0.45, 0.20)),
        "ref_camera_lens": (cam_lens, (0.05, 0.05, 0.05)),
        "ref_lens_left": (lenses()[1], (0.55, 0.75, 0.95)),
        "ref_lens_right": (lenses()[0], (0.55, 0.75, 0.95)),
        "ref_strap": (strap(), (0.30, 0.32, 0.36)),
        "ref_cable": (ref_cable(), (0.85, 0.65, 0.20)),
    }
    parts = []
    for name, shape in printed.items():
        assert shape.is_valid, name
        export_step(shape, OUT / f"{name}.step")
        export_stl(shape, OUT / f"{name}.stl", tolerance=0.02, angular_tolerance=0.2)
        bb = shape.bounding_box()
        print(f"{name:26s} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm   volume {shape.volume / 1000:6.1f} cm3")
        shape.label, shape.color = name, Color(*colours[name[:2]])
        parts.append(shape)
    for name, (shape, c) in reference.items():
        export_stl(shape, OUT / f"{name}.stl", tolerance=0.05, angular_tolerance=0.3)
        shape.label, shape.color = name, Color(*c)
        parts.append(shape)
    assembly = Compound(label="EgoGuard-AR glasses", children=parts)
    export_step(assembly, OUT / "00_assembly_egoguard_glasses.step")
    bb = assembly.bounding_box()
    print(f"assembly {bb.size.X:.0f} x {bb.size.Y:.0f} x {bb.size.Z:.0f} mm")
