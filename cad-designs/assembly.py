"""
assembly.py — Full-Scale 12-Module (3x4 Grid) Universal Garment Folding Robot
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Standard 3x4 Grid Layout (3 columns x 4 rows, universal CELL_SIZE=246mm @ 256mm bed):
  Facing the front Interface Module (Row 1 = top/collar at +Y, Row 4 = bottom/hem at Y=0):
    Row 1 (Y = 3*pitch_y):
      - R1C1: Follower  (Ch 1, rot 180°)  |  R1C2: Motorized (Ch 4, rot +90° CCW)  |  R1C3: Motorized (Ch 3, rot 0°)
    Row 2 (Y = 2*pitch_y):
      - R2C1: Motorized (Ch 1, rot 180°)  |  R2C2: Motorized (Ch 5, rot +90° CCW)  |  R2C3: Follower  (Ch 3, rot 0°)
    Row 3 (Y = 1*pitch_y):
      - R3C1: Follower  (Ch 0, rot 180°)  |  R3C2: Motorized (Ch 6, rot -90° CW)   |  R3C3: Motorized (Ch 2, rot 0°)
    Row 4 (Y = 0):
      - R4C1: Motorized (Ch 0, rot 180°)  |  R4C2: Base Module (P7, stationary)    |  R4C3: Follower  (Ch 2, rot 0°)

Hardware Summary:
  - 7x Motorized Modules (P1/P2/P3/P4 + MG996R servo reference)
  - 4x Follower Modules (P5/P6)
  - 1x Stationary Base Module (P7)
  - 4x Drive Couplers (P9) bridging each wing Motorized/Follower pair
  - 7x End Pivot Pins (P10) at uncoupled free hinge ports (R1C1, R3C1, R2C3, R4C3, R1C2, R2C2, R4C2)
  - 8x Flush Twin-Pin Telescoping Fold Hinges (P8) on all 8 column-to-column seams
       (4x DOWN L=8.1mm on C1_C2, 4x UP L=42.0mm on C2_C3, including P7 Base Module row)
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
from P7_base_module import construct_base_module
from P7b_base_electronics_cover import construct_base_electronics_cover
from P9_drive_coupler import construct_drive_coupler
from P10_end_pivot_pin import construct_end_pivot_pin
from P8_fold_hinge import construct_fold_hinge, LINK_LEN_UP, LINK_LEN_DOWN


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
    w = params.CELL_SIZE
    h = params.CELL_SIZE
    x_hinge = params.HINGE_INSET_X
    gap_y = 0.0      # Default flush attached grid (0.0mm gap between rows)
    gap_down = 0.0   # Default flush attached grid (0.0mm gap C1_C2; pull out to 15.1mm to fold)
    gap_up   = 0.0   # Default flush attached grid (0.0mm gap C2_C3; pull out to 49.0mm to fold)
    col_xs = [0.0, w + gap_down, w + gap_down + w + gap_up]
    pitch_y = h + gap_y

    # Master shapes list for STEP/STL compound export
    export_shapes = []

    def add_shape(name, shape, color):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shape
        if hasattr(obj, "ViewObject") and obj.ViewObject:
            obj.ViewObject.ShapeColor = color
        export_shapes.append(shape)
        return obj

    def place_in_cell(shape, col, row_idx, rot_deg=0.0, local_offset=(0.0, 0.0, 0.0)):
        """Applies optional local offset, rotates around cell center, and translates to grid cell (col, row_idx)."""
        s = shape.copy()
        if local_offset != (0.0, 0.0, 0.0):
            s.translate(App.Vector(*local_offset))
        if rot_deg != 0.0:
            s.rotate(App.Vector(w / 2.0, h / 2.0, 0.0), App.Vector(0, 0, 1), rot_deg)
        s.translate(App.Vector(col_xs[col], row_idx * pitch_y, 0.0))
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
    proto_base_cover  = construct_base_electronics_cover()
    proto_coupler     = construct_drive_coupler()
    proto_pin         = construct_end_pivot_pin()
    proto_hinge_up    = construct_fold_hinge(link_len=LINK_LEN_UP)
    proto_hinge_down  = construct_fold_hinge(link_len=LINK_LEN_DOWN)

    def add_motorized_module(tag, col, row_idx, rot_deg, with_end_pin=False):
        ad_off = (x_hinge, h - 220.0, 0.0)
        sv_off = (x_hinge, h - 220.0, 0.0)
        pin_off = (x_hinge, 0.0, 0.0)
        add_shape(f"{tag}_Motorized_Frame", place_in_cell(proto_mot_frame, col, row_idx, rot_deg), (0.20, 0.55, 0.40))
        add_shape(f"{tag}_Motorized_Flap",  place_in_cell(proto_mot_flap, col, row_idx, rot_deg), (0.85, 0.50, 0.20))
        add_shape(f"{tag}_Servo_Adapter",   place_in_cell(proto_mot_adapter, col, row_idx, rot_deg, ad_off), (0.75, 0.25, 0.75))
        add_shape(f"{tag}_Servo_Cover",     place_in_cell(proto_mot_cover, col, row_idx, rot_deg, ad_off), (0.75, 0.25, 0.35))
        add_shape(f"{tag}_Servo_Motor",     place_in_cell(proto_servo, col, row_idx, rot_deg, sv_off), (0.20, 0.75, 0.85))
        if with_end_pin:
            add_shape(f"{tag}_End_Pivot_Pin", place_in_cell(proto_pin, col, row_idx, rot_deg, pin_off), (0.10, 0.74, 0.61))

    def add_follower_module(tag, col, row_idx, rot_deg, with_end_pin=True):
        pin_off = (x_hinge, 0.0, 0.0)
        add_shape(f"{tag}_Follower_Frame", place_in_cell(proto_fol_frame, col, row_idx, rot_deg), (0.20, 0.55, 0.40))
        add_shape(f"{tag}_Follower_Flap",  place_in_cell(proto_fol_flap, col, row_idx, rot_deg), (0.85, 0.50, 0.20))
        if with_end_pin:
            add_shape(f"{tag}_End_Pivot_Pin", place_in_cell(proto_pin, col, row_idx, rot_deg, pin_off), (0.10, 0.74, 0.61))

    def add_coupler(name, hinge_x, seam_y):
        c = proto_coupler.copy()
        c.translate(App.Vector(hinge_x, seam_y, 0.0))
        add_shape(name, c, (0.90, 0.85, 0.20))

    # ==========================================================
    # 1. LEFT FOLDING WING (Col 1, rot 180° -> folds DOWN)
    # ==========================================================
    add_follower_module("R1C1",  col=0, row_idx=3, rot_deg=180.0, with_end_pin=True)   # Ch 1 follower
    add_motorized_module("R2C1", col=0, row_idx=2, rot_deg=180.0, with_end_pin=False)  # Ch 1 motor
    add_follower_module("R3C1",  col=0, row_idx=1, rot_deg=180.0, with_end_pin=True)   # Ch 0 follower
    add_motorized_module("R4C1", col=0, row_idx=0, rot_deg=180.0, with_end_pin=False)  # Ch 0 motor

    add_coupler("Coupler_Left_Top",    w - x_hinge, (2 * pitch_y) + h + (gap_y / 2.0))  # R1C1 <-> R2C1
    add_coupler("Coupler_Left_Bottom", w - x_hinge, h + (gap_y / 2.0))                  # R3C1 <-> R4C1

    # ==========================================================
    # 2. CENTER COLUMN (Col 2) — R4C2 Base Module (P7), R3C2 Motorized (Ch 6)
    # ==========================================================
    add_motorized_module("R1C2", col=1, row_idx=3, rot_deg=90.0, with_end_pin=True)   # Ch 4 top/collar
    add_motorized_module("R2C2", col=1, row_idx=2, rot_deg=90.0, with_end_pin=True)   # Ch 5 mid-center
    add_motorized_module("R3C2", col=1, row_idx=1, rot_deg=-90.0, with_end_pin=True)  # Ch 6 lower-center
    add_shape("R4C2_Base_Module", place_in_cell(proto_base, col=1, row_idx=0, rot_deg=0.0), (0.30, 0.45, 0.60))  # Stationary P7
    add_shape("R4C2_Base_Electronics_Cover", place_in_cell(proto_base_cover, col=1, row_idx=0, rot_deg=0.0), (0.18, 0.25, 0.35))  # Removable P7b cover

    # ==========================================================
    # 3. RIGHT FOLDING WING (Col 3, rot 0° -> folds UP)
    # ==========================================================
    add_motorized_module("R1C3", col=2, row_idx=3, rot_deg=0.0, with_end_pin=False)   # Ch 3 motor
    add_follower_module("R2C3",  col=2, row_idx=2, rot_deg=0.0, with_end_pin=True)    # Ch 3 follower
    add_motorized_module("R3C3", col=2, row_idx=1, rot_deg=0.0, with_end_pin=False)   # Ch 2 motor
    add_follower_module("R4C3",  col=2, row_idx=0, rot_deg=0.0, with_end_pin=True)    # Ch 2 follower

    add_coupler("Coupler_Right_Top",    col_xs[2] + x_hinge, (2 * pitch_y) + h + (gap_y / 2.0))  # R1C3 <-> R2C3
    add_coupler("Coupler_Right_Bottom", col_xs[2] + x_hinge, h + (gap_y / 2.0))                  # R3C3 <-> R4C3

    # ==========================================================
    # 3b. COLUMN-TO-COLUMN TWIN-PIN FOLD HINGES (P8)
    #     Left column (C1_C2) -> DOWN (L=8.1mm) | Right column (C2_C3) -> UP (L=42.0mm)
    # ==========================================================
    for seam_col_x, seam_tag, proto_hg in [
        (col_xs[1] - (gap_down / 2.0), "C1_C2", proto_hinge_down),
        (col_xs[2] - (gap_up / 2.0),   "C2_C3", proto_hinge_up),
    ]:
        for row_idx in (0, 1, 2, 3):
            hg = proto_hg.copy()
            hg.translate(App.Vector(seam_col_x, (row_idx * pitch_y) + (h / 2.0), 0.0))
            add_shape(f"FoldHinge_{seam_tag}_R{4 - row_idx}", hg, (0.20, 0.55, 0.90) if seam_tag == "C2_C3" else (0.20, 0.78, 0.55))

    # ==========================================================
    # 4. STEP and STL Export
    # ==========================================================
    if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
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
