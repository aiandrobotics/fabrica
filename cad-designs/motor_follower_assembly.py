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
    FOLD_HINGE_LATCH_GAP,
    PIVOT_Z,
    EXPORT_DIR,
)
from step_loader import load_part_step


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
    gap = FOLD_HINGE_LATCH_GAP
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

    # Load pre-exported STEP prototypes
    base_fol_frame = load_part_step("follower_frame")
    base_fol_flap  = load_part_step("follower_flap")
    base_pin       = load_part_step("end_pivot_pin")
    base_coupler   = load_part_step("drive_coupler")
    base_mot_frame = load_part_step("motorized_frame")
    base_mot_flap  = load_part_step("motorized_flap")
    base_adapter   = load_part_step("motorized_servo_adapter")
    base_cover     = load_part_step("motorized_servo_cover")
    base_servo     = construct_servo_cad_reference()

    # Follower Module (Y in [0, h])
    add_part("FollowerFrame", base_fol_frame.copy(), (0.18, 0.80, 0.44))
    add_part("FollowerFlap", base_fol_flap.copy(), (0.90, 0.49, 0.13))

    # End Pivot Pin at bottom free port (Y = 0)
    pin = base_pin.copy()
    pin.translate(App.Vector(x_hinge, 0.0, 0.0))
    add_part("EndPivotPin", pin, (0.10, 0.74, 0.61))

    # Drive Coupler centered in inter-module gap (Y = h + gap/2)
    coupler = base_coupler.copy()
    coupler.translate(App.Vector(x_hinge, h + (gap / 2.0), 0.0))
    add_part("DriveCoupler", coupler, (0.60, 0.35, 0.71))

    # Motorized Module (Y in [h + gap, 2*h + gap])
    mf = base_mot_frame.copy()
    mf.translate(App.Vector(0.0, mot_y0, 0.0))
    ml = base_mot_flap.copy()
    ml.translate(App.Vector(0.0, mot_y0, 0.0))
    ad = base_adapter.copy()
    ad.translate(App.Vector(x_hinge, mot_y0 + dy_motor, 0.0))
    cv = base_cover.copy()
    cv.translate(App.Vector(x_hinge, mot_y0 + dy_motor, 0.0))
    sv = base_servo.copy()
    sv.translate(App.Vector(x_hinge, mot_y0 + dy_motor, 0.0))

    add_part("MotorizedFrame", mf, (0.95, 0.78, 0.20))
    add_part("MotorizedFlap", ml, (0.85, 0.20, 0.20))
    add_part("ServoDriveAdapter", ad, (0.90, 0.50, 0.15))
    add_part("MotorizedServoCover", cv, (0.50, 0.25, 0.60))
    add_part("ServoMotor", sv, (0.20, 0.80, 0.90))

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
