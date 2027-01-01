"""
motorized_servo_adapter.py — Modular Circular Servo Horn Drive Adapter (Through-Socket + Arc Slots)
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Bolts directly onto a standard Ø20mm aluminum 25T round servo horn (Ø14mm PCD, M3 tapped holes),
with a central through-hole 6.50mm 45° diamond female square socket so the MG996R center horn screw
is fully accessible straight through the adapter during assembly.
Four ±9° counterbored arc slots (4.5mm deep) on the Ø14mm bolt circle allow fine stepless 0.0°
flap alignment using M3 × 10mm or M3 × 12mm screws.
"""

import os
import sys
import math
import FreeCAD as App
import Part

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from params import (
    PIVOT_Z,
    SQUARE_DRIVE_SIZE,
    EXPORT_DIR,
    export_stem,
)

def make_diamond_square_wire(size_af, center_x, center_z, y_pos):
    """Generates a 45°-rotated diamond square wire in the XZ plane."""
    r = (size_af / 2.0) * math.sqrt(2.0)
    pts = [
        App.Vector(center_x + r, y_pos, center_z),
        App.Vector(center_x,     y_pos, center_z + r),
        App.Vector(center_x - r, y_pos, center_z),
        App.Vector(center_x,     y_pos, center_z - r),
        App.Vector(center_x + r, y_pos, center_z),
    ]
    return Part.makePolygon(pts)

def make_arc_slot_cutter(pcd_r, slot_r, angle_center_deg, half_span_deg, y_start, length, pivot_z):
    """Builds a curved stadium/arc slot extruded along +Y in the XZ plane."""
    steps = 12
    a0 = math.radians(angle_center_deg - half_span_deg)
    a1 = math.radians(angle_center_deg + half_span_deg)

    # Outer arc (a0 -> a1) and inner arc (a1 -> a0)
    outer_pts = []
    inner_pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        ang = a0 + (a1 - a0) * t
        outer_pts.append(App.Vector((pcd_r + slot_r) * math.cos(ang), y_start, pivot_z + (pcd_r + slot_r) * math.sin(ang)))
        inner_pts.append(App.Vector((pcd_r - slot_r) * math.cos(ang), y_start, pivot_z + (pcd_r - slot_r) * math.sin(ang)))

    e_outer = Part.Arc(outer_pts[0], outer_pts[steps // 2], outer_pts[-1]).toShape()
    e_inner = Part.Arc(inner_pts[-1], inner_pts[steps // 2], inner_pts[0]).toShape()

    # Rounded end caps
    mid_end1 = App.Vector(
        pcd_r * math.cos(a1) + slot_r * (-math.sin(a1)),
        y_start,
        pivot_z + pcd_r * math.sin(a1) + slot_r * math.cos(a1),
    )
    mid_end0 = App.Vector(
        pcd_r * math.cos(a0) - slot_r * (-math.sin(a0)),
        y_start,
        pivot_z + pcd_r * math.sin(a0) - slot_r * math.cos(a0),
    )
    e_cap1 = Part.Arc(outer_pts[-1], mid_end1, inner_pts[-1]).toShape()
    e_cap0 = Part.Arc(inner_pts[0], mid_end0, outer_pts[0]).toShape()

    wire = Part.Wire([e_outer, e_cap1, e_inner, e_cap0])
    face = Part.Face(wire)
    return face.extrude(App.Vector(0, length, 0))

def construct_motorized_servo_adapter():
    """
    Constructs the 3D-printed Female Through-Socket Servo Horn Adapter (P3) for Ø20mm aluminum 25T round horns.
    Features:
      1. Ø22.0mm Circular Flange Disk (11.8mm thickness spanning Y=152.0 to 163.8mm, centered at Z_pivot=15.0mm),
         leaving 2.0mm axial gap to flap end (Y=150.0mm) and 1.5mm to frame knuckle pocket face (Y=150.5mm).
      2. Through-hole 6.50mm 45° diamond female square socket (full depth) so the MG996R center horn screw
         and screwdriver pass straight through from the front during assembly.
      3. Rear central boss / screw-head relief pocket (Ø8.0mm x 2.6mm deep at Y in [161.2, 163.8mm]),
         leaving 9.2mm of clean diamond socket engagement depth ahead of the screw head.
      4. 4x M3 counterbored curved arc slots (±9° sweep = 18° total on Ø14.0mm PCD): 3.4mm through-slot
         and 5.9mm × 4.5mm deep front counterbore (leaving 7.3mm clamping flange for M3 × 10–12mm screws).
      5. 0.6mm x 45° front socket entry bevel, outer rim chamfers, and a 12 o'clock (+Z) V-notch alignment tick
         visible from both the top pocket and front face for instant 0° orientation.
    """
    pivot_z = PIVOT_Z                          # 15.0mm
    disk_r = 11.0                              # Ø22.0mm circular flange (clears X=±13mm, Z=3mm frame pocket)
    y_front = 152.0                            # 2.0mm axial gap to flap end (Y=150.0mm), 1.5mm to frame pocket (150.5mm)
    y_rear = 163.8                             # Seats flush against MG996R round horn front face
    disk_t = y_rear - y_front                  # 11.8mm total thickness

    # 1. Main Circular Flange Disk (Y in [152.0, 163.8mm])
    adapter = Part.makeCylinder(disk_r, disk_t, App.Vector(0, y_front, pivot_z), App.Vector(0, 1, 0))

    # Outer front/rear edge chamfers (0.5mm x 45°)
    c_rim = 0.5
    front_bound = Part.makeCylinder(disk_r + 0.1, c_rim + 0.05, App.Vector(0, y_front - 0.05, pivot_z), App.Vector(0, 1, 0))
    front_keep = Part.makeCone(disk_r - c_rim, disk_r, c_rim + 0.05, App.Vector(0, y_front - 0.05, pivot_z), App.Vector(0, 1, 0))
    rear_bound = Part.makeCylinder(disk_r + 0.1, c_rim + 0.05, App.Vector(0, y_rear - c_rim, pivot_z), App.Vector(0, 1, 0))
    rear_keep = Part.makeCone(disk_r, disk_r - c_rim, c_rim + 0.05, App.Vector(0, y_rear - c_rim, pivot_z), App.Vector(0, 1, 0))
    adapter = adapter.cut(Part.makeCompound([front_bound.cut(front_keep), rear_bound.cut(rear_keep)])).removeSplitter()

    # 2. Central Through-Hole 6.50mm 45° Diamond Female Square Socket (access for MG996R center screw)
    sq_wire = make_diamond_square_wire(SQUARE_DRIVE_SIZE, 0, pivot_z, y_front - 0.2)
    sq_through = Part.Face(sq_wire).extrude(App.Vector(0, disk_t + 0.4, 0))

    # Front socket entry lead-in bevel (0.6mm x 45°)
    sq_bevel = Part.makeLoft([
        make_diamond_square_wire(SQUARE_DRIVE_SIZE + 1.2, 0, pivot_z, y_front - 0.1),
        make_diamond_square_wire(SQUARE_DRIVE_SIZE, 0, pivot_z, y_front + 0.6),
    ], True, True)

    # 3. Rear Central Horn Boss / Screw Head Relief Pocket (Ø8.0mm x 2.6mm deep at Y in [161.2, 163.8mm])
    center_relief = Part.makeCylinder(4.0, 2.8, App.Vector(0, y_rear - 2.6, pivot_z), App.Vector(0, 1, 0))

    # 4. 4x M3 Curved Arc Slots (±9° = 18° total adjustment on Ø14.0mm PCD) with front counterbores
    pcd_r = 7.0
    slot_r = 1.7          # 3.4mm slot width (M3 clearance for aluminum 25T horn)
    cbore_r = 2.95        # 5.9mm counterbore width (M3 socket/button head Ø5.5-5.7mm)
    cbore_depth = 4.5     # 4.5mm deep (7.3mm flange beneath screw head; use M3 × 10–12mm)
    half_span_deg = 9.0   # ±9° (18° total > 14.4° 25T spline tooth pitch)

    slot_cutters = []
    for i in range(4):
        ang_deg = 90.0 * i + 45.0
        slot_cutters.append(make_arc_slot_cutter(pcd_r, slot_r, ang_deg, half_span_deg, y_front - 0.2, disk_t + 0.4, pivot_z))
        slot_cutters.append(make_arc_slot_cutter(pcd_r, cbore_r, ang_deg, half_span_deg, y_front - 0.2, cbore_depth + 0.2, pivot_z))

    # 5. 12 o'clock (+Z) Alignment Tick (V-notch along outer rim + short radial front tick)
    tick_w = 1.2
    tick_d = 0.7
    rim_top_z = pivot_z + disk_r
    tick_v_pts = [
        App.Vector(-tick_w / 2.0, y_front - 0.1, rim_top_z + 0.1),
        App.Vector(tick_w / 2.0,  y_front - 0.1, rim_top_z + 0.1),
        App.Vector(0.0,           y_front - 0.1, rim_top_z - tick_d),
        App.Vector(-tick_w / 2.0, y_front - 0.1, rim_top_z + 0.1),
    ]
    tick_rim = Part.Face(Part.makePolygon(tick_v_pts)).extrude(App.Vector(0, disk_t + 0.2, 0))

    tick_front_pts = [
        App.Vector(-tick_w / 2.0, y_front - 0.1, rim_top_z + 0.1),
        App.Vector(tick_w / 2.0,  y_front - 0.1, rim_top_z + 0.1),
        App.Vector(0.0,           y_front - 0.1, rim_top_z - 3.2),
        App.Vector(-tick_w / 2.0, y_front - 0.1, rim_top_z + 0.1),
    ]
    tick_front = Part.Face(Part.makePolygon(tick_front_pts)).extrude(App.Vector(0, 0.7, 0))

    adapter = adapter.cut(Part.makeCompound([sq_through, sq_bevel, center_relief, tick_rim, tick_front] + slot_cutters)).removeSplitter()

    # Export STEP and STL (skip when imported by interactive GUI macro)
    if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
        stem = export_stem("motorized_servo_adapter")
        step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
        stl_path  = os.path.join(EXPORT_DIR, f"{stem}.stl")
        os.makedirs(EXPORT_DIR, exist_ok=True)
        adapter.exportStep(step_path)
        adapter.exportStl(stl_path)
        print(f"Exported to {step_path} and {stl_path}")
    return adapter

def main():
    doc = App.ActiveDocument or App.newDocument("MotorizedServoAdapter")
    shape = construct_motorized_servo_adapter()
    feature = doc.addObject("Part::Feature", "MotorizedServoAdapter")
    feature.Shape = shape

def export_part():
    main()

export_part()
