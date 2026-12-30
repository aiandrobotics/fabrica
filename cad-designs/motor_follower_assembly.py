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
    h = params.CELL_SIZE
    x_hinge = params.HINGE_INSET_X
    gap = MODULE_GAP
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

    # --- Follower Module (Y in [0, h]) ---
    fol_frame = construct_follower_frame()
    fol_flap = construct_follower_flap()
    add_part("FollowerFrame", fol_frame, (0.18, 0.80, 0.44))
    add_part("FollowerFlap", fol_flap, (0.90, 0.49, 0.13))

    # --- End Pivot Pin at bottom free port (Y = 0) ---
    pin = construct_end_pivot_pin()
    pin.translate(App.Vector(x_hinge, 0.0, 0.0))
    add_part("EndPivotPin", pin, (0.10, 0.74, 0.61))

    # --- Drive Coupler centered in inter-module gap (Y = h + gap/2) ---
    coupler = construct_drive_coupler()
    coupler.translate(App.Vector(x_hinge, h + (gap / 2.0), 0.0))
    add_part("DriveCoupler", coupler, (0.60, 0.35, 0.71))

    # --- Motorized Module (Y in [h + gap, 2*h + gap]) ---
    mot_frame = construct_motorized_frame()
    mot_frame.translate(App.Vector(0.0, mot_y0, 0.0))
    mot_flap = construct_motorized_flap()
    mot_flap.translate(App.Vector(0.0, mot_y0, 0.0))
    adapter = construct_motorized_servo_adapter()
    adapter.translate(App.Vector(x_hinge, mot_y0 + dy_motor, 0.0))
    cover = construct_motorized_servo_cover()
    cover.translate(App.Vector(x_hinge, mot_y0 + dy_motor, 0.0))
    servo = construct_servo_cad_reference()
    servo.translate(App.Vector(x_hinge, mot_y0 + dy_motor, 0.0))

    add_part("MotorizedFrame", mot_frame, (0.95, 0.78, 0.20))
    add_part("MotorizedFlap", mot_flap, (0.85, 0.20, 0.20))
    add_part("ServoDriveAdapter", adapter, (0.90, 0.50, 0.15))
    add_part("MotorizedServoCover", cover, (0.50, 0.25, 0.60))
    add_part("ServoMotor", servo, (0.20, 0.80, 0.90))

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


export_part()
