"""
motorized_assembly.py — Multi-Body Motorized Sub-Assembly with Horizontal Direct-Drive Servo
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.
"""

import os
import sys
import FreeCAD as App
import Part

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from params import (
    PIVOT_Z,
    EXPORT_DIR,
)

from P1_motorized_frame import construct_motorized_frame
from P2_motorized_flap import construct_motorized_flap
from P3_motorized_servo_adapter import construct_motorized_servo_adapter
from P4_motorized_servo_cover import construct_motorized_servo_cover
from P10_end_pivot_pin import construct_end_pivot_pin

def construct_servo_cad_reference():
    """
    Loads and positions the real MG996R STEP solid reference model in horizontal orientation.
    Spline output aligns directly with flap hinge axis at (X=0, Z=PIVOT_Z) in canonical 220mm coords.
    """
    step_file = os.path.join(SCRIPT_DIR, "3d-print", "MG996R.step")

    raw_servo = Part.Shape()
    if os.path.exists(step_file):
        raw_servo.read(step_file)
        p1 = App.Placement(App.Vector(-30.25, -9.75, 0.0), App.Rotation(0,0,0,1))
        r1 = App.Placement(App.Vector(0,0,0), App.Rotation(App.Vector(1,0,0), 90))
        r2 = App.Placement(App.Vector(0,0,0), App.Rotation(App.Vector(0,1,0), 180))
        p2 = App.Placement(App.Vector(0.0, 182.0, PIVOT_Z), App.Rotation(0,0,0,1))

        full_placement = p2.multiply(r2).multiply(r1).multiply(p1)
        servo_solid = raw_servo.copy()
        servo_solid.Placement = full_placement
        return servo_solid
    else:
        # Fallback to parametric box if file missing
        body = Part.makeBox(36.0, 40.5, 16.8)
        body.translate(App.Vector(4.5, 220.0 - 47.5, -2.0))
        return body

def build_motorized_assembly():
    """
    Assembles the Universal Square Active Motorized Module ([0, CELL_SIZE] x [0, CELL_SIZE]):
    1. Motorized Frame (Gold/Amber)
    2. Full-Size Active Flap (Crimson Red)
    3. Modular Circular Servo Horn Drive Adapter (Orange)
    4. Flush Slide-In Servo Cover (Purple/Slate)
    5. Captive Inner-Flanged Shoulder Pivot Pin (Cyan) at bottom port (Y=0)
    6. MG996R Horizontal Servo Motor Solid (Cyan)
    """
    for doc_name in list(App.listDocuments().keys()):
        App.closeDocument(doc_name)
    doc = App.newDocument("MotorizedAssembly")

    import params
    h = params.CELL_SIZE
    x_hinge = params.HINGE_INSET_X
    dy_motor = h - 220.0  # Offset canonical Y=220 motor hardware to cell back edge

    # 1. Base Motorized Chassis Frame
    frame_shape = construct_motorized_frame()
    frame_obj = doc.addObject("Part::Feature", "MotorizedFrame")
    frame_obj.Shape = frame_shape
    if hasattr(frame_obj, "ViewObject") and frame_obj.ViewObject:
        frame_obj.ViewObject.ShapeColor = (0.95, 0.78, 0.20)

    # 2. Active Folding Flap (Red)
    flap_shape = construct_motorized_flap()
    flap_obj = doc.addObject("Part::Feature", "MotorizedFlap")
    flap_obj.Shape = flap_shape
    if hasattr(flap_obj, "ViewObject") and flap_obj.ViewObject:
        flap_obj.ViewObject.ShapeColor = (0.85, 0.20, 0.20)

    # 3. Modular Circular Servo Horn Drive Adapter (Orange)
    adapter_shape = construct_motorized_servo_adapter()
    adapter_shape.translate(App.Vector(x_hinge, dy_motor, 0.0))
    adapter_obj = doc.addObject("Part::Feature", "ServoDriveAdapter")
    adapter_obj.Shape = adapter_shape
    if hasattr(adapter_obj, "ViewObject") and adapter_obj.ViewObject:
        adapter_obj.ViewObject.ShapeColor = (0.90, 0.50, 0.15)

    # 4. Flush Low-Profile Servo Cover (Purple/Slate)
    cover_shape = construct_motorized_servo_cover()
    cover_shape.translate(App.Vector(x_hinge, dy_motor, 0.0))
    cover_obj = doc.addObject("Part::Feature", "MotorizedServoCover")
    cover_obj.Shape = cover_shape
    if hasattr(cover_obj, "ViewObject") and cover_obj.ViewObject:
        cover_obj.ViewObject.ShapeColor = (0.50, 0.25, 0.60)

    # 5. Captive Inner-Flanged Shoulder Pivot Pin (Color: Cyan #1abc9c at bottom Y=0)
    pin_shape = construct_end_pivot_pin()
    pin_shape.translate(App.Vector(x_hinge, 0.0, 0.0))
    pin_obj = doc.addObject("Part::Feature", "EndPivotPin")
    pin_obj.Shape = pin_shape
    if hasattr(pin_obj, "ViewObject") and pin_obj.ViewObject:
        pin_obj.ViewObject.ShapeColor = (0.1, 0.74, 0.61)

    # 6. ServoMotor Reference Solid (Cyan)
    servo_shape = construct_servo_cad_reference()
    servo_shape.translate(App.Vector(x_hinge, dy_motor, 0.0))
    servo_obj = doc.addObject("Part::Feature", "ServoMotor")
    servo_obj.Shape = servo_shape
    if hasattr(servo_obj, "ViewObject") and servo_obj.ViewObject:
        servo_obj.ViewObject.ShapeColor = (0.20, 0.80, 0.90)

    # Compound and Export Assembly
    comp = Part.makeCompound([
        frame_shape,
        flap_shape,
        adapter_shape,
        cover_shape,
        pin_shape,
        servo_shape
    ])
    step_path = os.path.join(EXPORT_DIR, "motorized_assembly.step")
    stl_path  = os.path.join(EXPORT_DIR, "motorized_assembly.stl")
    os.makedirs(EXPORT_DIR, exist_ok=True)
    comp.exportStep(step_path)
    comp.exportStl(stl_path)
    print(f"Successfully exported {os.path.basename(step_path)} and {os.path.basename(stl_path)}")
    return doc

def export_part():
    """Exports assembly STEP and STL files."""
    build_motorized_assembly()

export_part()

