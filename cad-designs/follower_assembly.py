"""
follower_assembly.py — Passive Follower Module Sub-Assembly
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
    MODULE_GAP,
    EXPORT_DIR,
)
from P5_follower_frame import construct_follower_frame
from P6_follower_flap import construct_follower_flap
from P9_drive_coupler import construct_drive_coupler
from P10_end_pivot_pin import construct_end_pivot_pin

def build_follower_assembly():
    """
    Assembles the Universal Square Passive Follower Module ([0, CELL_SIZE] x [0, CELL_SIZE]):
    1. Follower Chassis Frame (Green #2ecc71).
    2. Modular Drop-In Follower Flap (Orange #e67e22) seated along hinge axis (X = HINGE_INSET_X).
    3. Outside-Headed Click-Lock End Pivot Pin (Cyan #1abc9c) at bottom hinge port (Y = 0).
    4. Modular Double-Male Drive Coupler Pin (Purple #9b59b6) at top hinge port (Y = h + MODULE_GAP/2).
    """
    for doc_name in list(App.listDocuments().keys()):
        App.closeDocument(doc_name)
    doc = App.newDocument("FollowerAssembly")
    import params
    h = params.CELL_SIZE
    x_hinge = params.HINGE_INSET_X

    # 1. Base Follower Chassis Frame (Color: Green #2ecc71)
    frame_shape = construct_follower_frame()
    frame_obj = doc.addObject("Part::Feature", "FollowerFrame")
    frame_obj.Shape = frame_shape
    if hasattr(frame_obj, "ViewObject") and frame_obj.ViewObject:
        frame_obj.ViewObject.ShapeColor = (0.18, 0.8, 0.44)

    # 2. Modular Drop-In Follower Flap (Color: Orange #e67e22)
    flap_shape = construct_follower_flap()
    flap_obj = doc.addObject("Part::Feature", "FollowerFlap")
    flap_obj.Shape = flap_shape
    flap_obj.Placement = App.Placement(
        App.Vector(0, 0, 0),
        App.Rotation(App.Vector(0, 0, 1), 0)
    )
    if hasattr(flap_obj, "ViewObject") and flap_obj.ViewObject:
        flap_obj.ViewObject.ShapeColor = (0.9, 0.49, 0.13)

    # 3. Outside-Headed Click-Lock End Pivot Pin (Color: Cyan #1abc9c at bottom Y=0)
    pin_shape = construct_end_pivot_pin()
    pin_shape.translate(App.Vector(x_hinge, 0, 0))
    pin_obj = doc.addObject("Part::Feature", "EndPivotPin")
    pin_obj.Shape = pin_shape
    if hasattr(pin_obj, "ViewObject") and pin_obj.ViewObject:
        pin_obj.ViewObject.ShapeColor = (0.1, 0.74, 0.61)

    # 4. Modular Double-Male Drive Coupler Pin (Color: Purple #9b59b6 at top seam)
    coupler_shape = construct_drive_coupler()
    coupler_shape.translate(App.Vector(x_hinge, h + (MODULE_GAP / 2.0), 0))
    coupler_obj = doc.addObject("Part::Feature", "DriveCoupler")
    coupler_obj.Shape = coupler_shape
    if hasattr(coupler_obj, "ViewObject") and coupler_obj.ViewObject:
        coupler_obj.ViewObject.ShapeColor = (0.6, 0.35, 0.71)

    doc.recompute()
    return doc

def export_part():
    """Exports STEP and STL files to EXPORT_DIR."""
    os.makedirs(EXPORT_DIR, exist_ok=True)
    doc = build_follower_assembly()

    step_path = os.path.join(EXPORT_DIR, "follower_assembly.step")
    stl_path  = os.path.join(EXPORT_DIR, "follower_assembly.stl")

    for path in (step_path, stl_path):
        if os.path.exists(path):
            os.remove(path)

    shapes = []
    for obj in doc.Objects:
        if hasattr(obj, "Shape"):
            s = obj.Shape.copy()
            if hasattr(obj, "Placement"):
                s.transformGeometry(obj.Placement.toMatrix())
            shapes.append(s)

    compound = Part.makeCompound(shapes)
    compound.exportStep(step_path)
    compound.exportStl(stl_path)
    print(f"Successfully exported {os.path.basename(step_path)} and {os.path.basename(stl_path)}")

export_part()



