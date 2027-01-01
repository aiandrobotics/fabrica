"""
motor_follower_assembly.py — 1-to-1 Coupled Motorized + Follower Column Pair Assembly
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Layout (both modules strictly inside [0, CELL_SIZE] in X, collinear hinge at X = HINGE_INSET_X):
  - Follower Module (Row 0):   Y in [0, h]
  - Drive Coupler (P9):        centered in seam gap at Y = h + MODULE_GAP / 2
  - Motorized Module (Row 1):  Y in [h + MODULE_GAP, 2*h + MODULE_GAP]
  - End Pivot Pin (P10):       bottom free port at Y = 0
"""

import os
import sys
import FreeCAD as App
import Part

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from params import (
    MODULE_GAP,
    PIVOT_Z,
    FOLD_HINGE_PIN_CLEAR_OUT,
    EXPORT_DIR,
)
from P1_motorized_frame import construct_motorized_frame
from P2_motorized_flap import construct_motorized_flap
from P3_motorized_servo_adapter import construct_motorized_servo_adapter
from P4_motorized_servo_cover import construct_motorized_servo_cover
from P5_follower_frame import construct_follower_frame
from P6_follower_flap import construct_follower_flap
from P9_drive_coupler import construct_drive_coupler
from P10_end_pivot_pin import construct_end_pivot_pin
from P8_fold_hinge import construct_fold_hinge, LINK_LEN_UP, LINK_LEN_DOWN


def construct_servo_cad_reference():
    """Loads and positions the real MG996R STEP solid reference model in canonical coords."""
    step_file = os.path.join(SCRIPT_DIR, "3d-print", "MG996R.step")
    raw_servo = Part.Shape()
    if os.path.exists(step_file):
        raw_servo.read(step_file)
        p1 = App.Placement(App.Vector(-30.25, -9.75, 0.0), App.Rotation(0, 0, 0, 1))
        r1 = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(1, 0, 0), 90))
        r2 = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 1, 0), 180))
        p2 = App.Placement(App.Vector(0.0, 182.0, PIVOT_Z), App.Rotation(0, 0, 0, 1))
        servo_solid = raw_servo.copy()
        servo_solid.Placement = p2.multiply(r2).multiply(r1).multiply(p1)
        return servo_solid
    body = Part.makeBox(36.0, 40.5, 16.8)
    body.translate(App.Vector(4.5, 220.0 - 47.5, -2.0))
    return body


def build_motor_follower_assembly():
    """Assembles a 1-to-1 coupled Motorized + Follower column pair."""
    for doc_name in list(App.listDocuments().keys()):
        App.closeDocument(doc_name)
    doc = App.newDocument("MotorFollowerAssembly")

    import params
    w = params.CELL_SIZE
    h = params.CELL_SIZE
    x_hinge = params.HINGE_INSET_X
    gap = MODULE_GAP
    ext_gap_up = LINK_LEN_UP + (2.0 * FOLD_HINGE_PIN_CLEAR_OUT)      # 47.0mm (C1_C2 UP seam)
    ext_gap_down = LINK_LEN_DOWN + (2.0 * FOLD_HINGE_PIN_CLEAR_OUT)  # 19.0mm (C2_C3 DOWN seam)
    c1_x = 0.0
    c2_x = w + ext_gap_up
    c3_x = c2_x + w + ext_gap_down
    col_xs = [c1_x, c2_x, c3_x]
    mot_y0 = h + gap
    dy_motor = h - 220.0

    shapes = []

    def add_part(name, shape, color):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shape
        if hasattr(obj, "ViewObject") and obj.ViewObject:
            obj.ViewObject.ShapeColor = color
        shapes.append(shape)
        return obj

    # Base prototypes built once
    base_fol_frame = construct_follower_frame()
    base_fol_flap  = construct_follower_flap()
    base_pin       = construct_end_pivot_pin()
    base_coupler   = construct_drive_coupler()
    base_mot_frame = construct_motorized_frame()
    base_mot_flap  = construct_motorized_flap()
    base_adapter   = construct_motorized_servo_adapter()
    base_cover     = construct_motorized_servo_cover()
    base_servo     = construct_servo_cad_reference()
    base_hinge_up   = construct_fold_hinge(LINK_LEN_UP)
    base_hinge_down = construct_fold_hinge(LINK_LEN_DOWN)

    def add_column(col_idx):
        cx = col_xs[col_idx]
        tag = f"C{col_idx + 1}"

        # Follower Module (Y in [0, h])
        ff = base_fol_frame.copy()
        ff.translate(App.Vector(cx, 0.0, 0.0))
        fl = base_fol_flap.copy()
        fl.translate(App.Vector(cx, 0.0, 0.0))
        add_part(f"{tag}_FollowerFrame", ff, (0.18, 0.80, 0.44))
        add_part(f"{tag}_FollowerFlap", fl, (0.90, 0.49, 0.13))

        # End Pivot Pin at bottom free port (Y = 0)
        pin = base_pin.copy()
        pin.translate(App.Vector(cx + x_hinge, 0.0, 0.0))
        add_part(f"{tag}_EndPivotPin", pin, (0.10, 0.74, 0.61))

        # Drive Coupler centered in inter-module gap (Y = h + gap/2)
        coupler = base_coupler.copy()
        coupler.translate(App.Vector(cx + x_hinge, h + (gap / 2.0), 0.0))
        add_part(f"{tag}_DriveCoupler", coupler, (0.60, 0.35, 0.71))

        # Motorized Module (Y in [h + gap, 2*h + gap])
        mf = base_mot_frame.copy()
        mf.translate(App.Vector(cx, mot_y0, 0.0))
        ml = base_mot_flap.copy()
        ml.translate(App.Vector(cx, mot_y0, 0.0))
        ad = base_adapter.copy()
        ad.translate(App.Vector(cx + x_hinge, mot_y0 + dy_motor, 0.0))
        cv = base_cover.copy()
        cv.translate(App.Vector(cx + x_hinge, mot_y0 + dy_motor, 0.0))
        sv = base_servo.copy()
        sv.translate(App.Vector(cx + x_hinge, mot_y0 + dy_motor, 0.0))

        add_part(f"{tag}_MotorizedFrame", mf, (0.95, 0.78, 0.20))
        add_part(f"{tag}_MotorizedFlap", ml, (0.85, 0.20, 0.20))
        add_part(f"{tag}_ServoDriveAdapter", ad, (0.90, 0.50, 0.15))
        add_part(f"{tag}_MotorizedServoCover", cv, (0.50, 0.25, 0.60))
        add_part(f"{tag}_ServoMotor", sv, (0.20, 0.80, 0.90))

    # Build 3 side-by-side columns (C1, C2, C3) for full Z-fold top/bottom hinge testing
    add_column(0)
    add_column(1)
    add_column(2)

    # Column-to-column twin-pin telescoping hinges: UP (L=40mm) on C1_C2, DOWN (L=12mm) on C2_C3
    seams = [
        ("C1_C2", c2_x - (ext_gap_up / 2.0), base_hinge_up),
        ("C2_C3", c3_x - (ext_gap_down / 2.0), base_hinge_down),
    ]
    for seam_tag, seam_x, hg in seams:
        for row_tag, hy in [("Follower", h * 0.5), ("Motorized", mot_y0 + h * 0.5)]:
            subs = hg.SubShapes
            for part_tag, sub in [("L", subs[0]), ("Mid", subs[1]), ("R", subs[2])]:
                s = sub.copy()
                s.translate(App.Vector(seam_x, hy, 0.0))
                add_part(f"ColHinge_{seam_tag}_{row_tag}_{part_tag}", s, (0.20, 0.55, 0.90))

    doc.recompute()

    os.makedirs(EXPORT_DIR, exist_ok=True)
    step_path = os.path.join(EXPORT_DIR, "motor_follower_assembly.step")
    stl_path = os.path.join(EXPORT_DIR, "motor_follower_assembly.stl")
    for path in (step_path, stl_path):
        if os.path.exists(path):
            os.remove(path)

    compound = Part.makeCompound(shapes)
    compound.exportStep(step_path)
    compound.exportStl(stl_path)
    print(f"Successfully exported {os.path.basename(step_path)} and {os.path.basename(stl_path)}")
    return doc


def export_part():
    build_motor_follower_assembly()


if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
    export_part()
