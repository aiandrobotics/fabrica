"""
assembly.py — Full-Scale 12-Module (3x4 Grid) Universal Garment Folding Robot
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Standard 3x4 Grid Layout (3 columns x 4 rows, 680mm x 910mm at SCALE=1.0):
  Facing the front Interface Module (Row 1 = top/collar at +Y, Row 4 = bottom/hem at Y=0):
    Row 1 (Y = 3*pitch_y):
      - R1C1: Follower  (Ch 1, rot 180°)  |  R1C2: Motorized (Ch 4, rot +90° CCW)  |  R1C3: Motorized (Ch 3, rot 0°)
    Row 2 (Y = 2*pitch_y):
      - R2C1: Motorized (Ch 1, rot 180°)  |  R2C2: Motorized (Ch 5, rot +90° CCW)  |  R2C3: Follower  (Ch 3, rot 0°)
    Row 3 (Y = 1*pitch_y):
      - R3C1: Follower  (Ch 0, rot 180°)  |  R3C2: Base Module (P7, stationary)    |  R3C3: Motorized (Ch 2, rot 0°)
    Row 4 (Y = 0):
      - R4C1: Motorized (Ch 0, rot 180°)  |  R4C2: Motorized (Ch 6, rot -90° CW)   |  R4C3: Follower  (Ch 2, rot 0°)

Hardware Summary:
  - 7x Motorized Modules (P1/P2/P3/P4 + MG996R servo reference)
  - 4x Follower Modules (P5/P6)
  - 1x Stationary Base Module (P7)
  - 4x Drive Couplers (P9) bridging each wing Motorized/Follower pair
  - 7x End Pivot Pins (P10) at uncoupled free hinge ports (R1C1, R3C1, R2C3, R4C3, R1C2, R2C2, R4C2)
  - 6x Sliding Dovetail Bridge Joiners (P8) on the 6 wing row seams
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

from motorized_frame import construct_motorized_frame
from motorized_flap import construct_motorized_flap
from motorized_servo_adapter import construct_motorized_servo_adapter
from motorized_servo_cover import construct_motorized_servo_cover
from follower_frame import construct_follower_frame
from follower_flap import construct_follower_flap
from base_module import construct_base_module
from frame_joiner import construct_frame_joiner
from drive_coupler import construct_drive_coupler
from end_pivot_pin import construct_end_pivot_pin


def construct_servo_cad_reference(h=220.0):
    """Loads and positions the real MG996R STEP solid reference model in horizontal orientation."""
    step_file = os.path.join(SCRIPT_DIR, "3d-print", "MG996R.step")

    raw_servo = Part.Shape()
    if os.path.exists(step_file):
        raw_servo.read(step_file)
        p1 = App.Placement(App.Vector(-30.25, -9.75, 0.0), App.Rotation(0, 0, 0, 1))
        r1 = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(1, 0, 0), 90))
        r2 = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 1, 0), 180))
        p2 = App.Placement(App.Vector(0.0, 182.0, PIVOT_Z), App.Rotation(0, 0, 0, 1))

        full_placement = p2.multiply(r2).multiply(r1).multiply(p1)
        servo_solid = raw_servo.copy()
        servo_solid.Placement = full_placement
        return servo_solid
    else:
        body = Part.makeBox(36.0, 40.5, 16.8)
        body.translate(App.Vector(4.5, h - 47.5, -2.0))
        return body


def build_universal_folding_robot_assembly():
    """Constructs the full 12-module (3x4 grid) universal garment folding robot assembly."""
    for doc_name in list(App.listDocuments().keys()):
        App.closeDocument(doc_name)
    doc = App.newDocument("UniversalFoldingRobotAssembly")

    import params
    w = params.PANEL_WIDTH
    h = params.PANEL_HEIGHT
    gap = MODULE_GAP         # 10.0mm
    pitch_x = w + gap        # 230.0mm
    pitch_y = h + gap        # 230.0mm
    bottom_thick = 3.0

    # Master shapes list for STEP/STL compound export
    export_shapes = []

    def add_shape(name, shape, color):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shape
        if hasattr(obj, "ViewObject") and obj.ViewObject:
            obj.ViewObject.ShapeColor = color
        export_shapes.append(shape)
        return obj

    def place_in_cell(shape, col, row_idx, rot_deg=0.0):
        """Rotates a local [0..w, 0..h] module around its center and places it in grid cell (col, row_idx).
        col: 0 (C1 Left), 1 (C2 Center), 2 (C3 Right)
        row_idx: 0 (R4 Bottom/Hem), 1 (R3), 2 (R2), 3 (R1 Top/Collar)
        """
        s = shape.copy()
        if rot_deg != 0.0:
            s.rotate(App.Vector(w / 2.0, h / 2.0, 0.0), App.Vector(0, 0, 1), rot_deg)
        s.translate(App.Vector(col * pitch_x, row_idx * pitch_y, 0.0))
        return s

    # Pre-build base prototypes once for speed
    proto_mot_frame   = construct_motorized_frame()
    proto_mot_flap    = construct_motorized_flap()
    proto_mot_adapter = construct_motorized_servo_adapter()
    proto_mot_cover   = construct_motorized_servo_cover()
    proto_servo       = construct_servo_cad_reference(h)
    proto_fol_frame   = construct_follower_frame()
    proto_fol_flap    = construct_follower_flap()
    proto_base        = construct_base_module()
    proto_joiner      = construct_frame_joiner()
    proto_coupler     = construct_drive_coupler()
    proto_pin         = construct_end_pivot_pin()

    def add_motorized_module(tag, col, row_idx, rot_deg, with_end_pin=False):
        add_shape(f"{tag}_Motorized_Frame", place_in_cell(proto_mot_frame, col, row_idx, rot_deg), (0.20, 0.55, 0.40))
        add_shape(f"{tag}_Motorized_Flap",  place_in_cell(proto_mot_flap, col, row_idx, rot_deg), (0.85, 0.50, 0.20))
        add_shape(f"{tag}_Servo_Adapter",   place_in_cell(proto_mot_adapter, col, row_idx, rot_deg), (0.75, 0.25, 0.75))
        add_shape(f"{tag}_Servo_Cover",     place_in_cell(proto_mot_cover, col, row_idx, rot_deg), (0.75, 0.25, 0.35))
        add_shape(f"{tag}_Servo_Motor",     place_in_cell(proto_servo, col, row_idx, rot_deg), (0.20, 0.75, 0.85))
        if with_end_pin:
            add_shape(f"{tag}_End_Pivot_Pin", place_in_cell(proto_pin, col, row_idx, rot_deg), (0.10, 0.74, 0.61))

    def add_follower_module(tag, col, row_idx, rot_deg, with_end_pin=True):
        add_shape(f"{tag}_Follower_Frame", place_in_cell(proto_fol_frame, col, row_idx, rot_deg), (0.20, 0.55, 0.40))
        add_shape(f"{tag}_Follower_Flap",  place_in_cell(proto_fol_flap, col, row_idx, rot_deg), (0.85, 0.50, 0.20))
        if with_end_pin:
            add_shape(f"{tag}_End_Pivot_Pin", place_in_cell(proto_pin, col, row_idx, rot_deg), (0.10, 0.74, 0.61))

    def add_coupler(name, hinge_x, seam_y):
        c = proto_coupler.copy()
        c.translate(App.Vector(hinge_x, seam_y, 0.0))
        add_shape(name, c, (0.90, 0.85, 0.20))

    def add_joiner(name, pos_x, pos_y, rotate_deg=0.0):
        j = proto_joiner.copy()
        if rotate_deg != 0.0:
            j.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), rotate_deg)
        j.translate(App.Vector(pos_x, pos_y, bottom_thick))
        add_shape(name, j, (0.20, 0.40, 0.85))

    # ==========================================================
    # 1. LEFT FOLDING WING (Col 1, X in [0, 220], hinge at X=w)
    #    All modules rotated 180° -> fold right onto Col 2
    # ==========================================================
    add_follower_module("R1C1",  col=0, row_idx=3, rot_deg=180.0, with_end_pin=True)   # Ch 1 follower
    add_motorized_module("R2C1", col=0, row_idx=2, rot_deg=180.0, with_end_pin=False)  # Ch 1 motor
    add_follower_module("R3C1",  col=0, row_idx=1, rot_deg=180.0, with_end_pin=True)   # Ch 0 follower
    add_motorized_module("R4C1", col=0, row_idx=0, rot_deg=180.0, with_end_pin=False)  # Ch 0 motor

    add_coupler("Coupler_Left_Top",    w, (2 * pitch_y) + h + (gap / 2.0))  # R1C1 <-> R2C1
    add_coupler("Coupler_Left_Bottom", w, h + (gap / 2.0))                  # R3C1 <-> R4C1

    # ==========================================================
    # 2. CENTER COLUMN (Col 2, X in [230, 450])
    # ==========================================================
    add_motorized_module("R1C2", col=1, row_idx=3, rot_deg=90.0, with_end_pin=True)   # Ch 4 top/collar, folds down
    add_motorized_module("R2C2", col=1, row_idx=2, rot_deg=90.0, with_end_pin=True)   # Ch 5 mid-center, folds down
    add_shape("R3C2_Base_Module", place_in_cell(proto_base, col=1, row_idx=1, rot_deg=0.0), (0.30, 0.45, 0.60))  # Stationary P7
    add_motorized_module("R4C2", col=1, row_idx=0, rot_deg=-90.0, with_end_pin=True)  # Ch 6 bottom/hem, folds up

    # ==========================================================
    # 3. RIGHT FOLDING WING (Col 3, X in [460, 680], hinge at X=2*pitch_x)
    #    All modules unrotated (0°) -> fold left onto Col 2
    # ==========================================================
    add_motorized_module("R1C3", col=2, row_idx=3, rot_deg=0.0, with_end_pin=False)   # Ch 3 motor
    add_follower_module("R2C3",  col=2, row_idx=2, rot_deg=0.0, with_end_pin=True)    # Ch 3 follower
    add_motorized_module("R3C3", col=2, row_idx=1, rot_deg=0.0, with_end_pin=False)   # Ch 2 motor
    add_follower_module("R4C3",  col=2, row_idx=0, rot_deg=0.0, with_end_pin=True)    # Ch 2 follower

    add_coupler("Coupler_Right_Top",    2 * pitch_x, (2 * pitch_y) + h + (gap / 2.0))  # R1C3 <-> R2C3
    add_coupler("Coupler_Right_Bottom", 2 * pitch_x, h + (gap / 2.0))                  # R3C3 <-> R4C3

    # ==========================================================
    # 4. INTER-MODULE FRAME DOVETAIL JOINERS (6x Joiners)
    #    Horizontal row seams on Left & Right wings (non-hinge rails)
    # ==========================================================
    for row_idx, label in [(0, "R3_R4"), (1, "R2_R3"), (2, "R1_R2")]:
        seam_y = (row_idx * pitch_y) + h + (gap / 2.0)
        add_joiner(f"Joiner_Left_{label}",  w / 2.0, seam_y, rotate_deg=0.0)
        add_joiner(f"Joiner_Right_{label}", (2 * pitch_x) + (w / 2.0), seam_y, rotate_deg=0.0)

    # ==========================================================
    # 5. STEP and STL Export
    # ==========================================================
    comp = Part.makeCompound(export_shapes)
    os.makedirs(EXPORT_DIR, exist_ok=True)

    step_path = os.path.join(EXPORT_DIR, "assembly.step")
    stl_path  = os.path.join(EXPORT_DIR, "assembly.stl")
    comp.exportStep(step_path)
    comp.exportStl(stl_path)
    print(f"Successfully exported 3x4 assembly ({len(export_shapes)} solids): {os.path.basename(step_path)} and {os.path.basename(stl_path)}")

    return doc


def export_part():
    """Exports assembly STEP and STL files."""
    build_universal_folding_robot_assembly()


build_universal_folding_robot_assembly()
