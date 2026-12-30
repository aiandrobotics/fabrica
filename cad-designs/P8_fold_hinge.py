"""
fold_hinge.py — Universal Latch-On Column-Folding Hinge (fits ANY 8.0mm uniform frame wall)
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Clips onto the 8.0mm perimeter wall of P1 (Motorized), P5 (Follower), or P7 (Base)
across the 10.0mm MODULE_GAP with zero frame modifications required.

  - Flip UP (saddle on top edge):   folds adjacent column UP / top-to-top (e.g., C1 onto C2).
  - Flip DOWN (saddle under bottom): folds adjacent column DOWN / bottom-to-bottom (e.g., C3 under C2).

Uses a Ø4.0mm hinge pin (M4 bolt, steel rod, or printed pin).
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
    export_stem,
)

# Shared Hinge Dimensions (all fixed universal hardware — never scales)
WALL_T        = 8.0    # Uniform perimeter wall thickness of P1 / P5 / P7
WALL_CLEAR    = 0.20   # Sliding/press-fit clearance for 8.0mm wall
SLOT_W        = WALL_T + WALL_CLEAR  # 8.20mm internal U-channel slot
LEG_T         = 3.0    # Outer and inner clip leg thickness
BRIDGE_T      = 3.0    # Saddle bridge thickness across top of wall
LEG_DEPTH     = 7.5    # Matches uniform 8.1mm perimeter wall height (clears Z=0 table)

HINGE_LEN     = 28.0   # Total length along the frame edge (Y axis)
KNUCKLE_OUTER_R = 4.5  # Ø9.0mm barrel
PIN_BORE_R    = 2.1    # Ø4.2mm bore (fits M4 bolt / Ø4.0mm pin freely)
AXIAL_GAP     = 0.25   # Clearance between alternating knuckles

HALF_GAP      = MODULE_GAP / 2.0     # 5.0mm (outer wall sits at X = ±5.0mm)
KNUCKLE_Z     = BRIDGE_T + KNUCKLE_OUTER_R * 0.6  # Pin sits cleanly above saddle edge for full 180° fold


def _make_u_clip_leaf(side_sign, knuckle_ranges):
    """
    Builds one hinged U-channel latch leaf.
    side_sign: -1 for Left frame (wall inner edge at X <= -HALF_GAP),
               +1 for Right frame (wall inner edge at X >= +HALF_GAP).
    knuckle_ranges: list of (y0, y1) intervals along Y for this leaf's barrels.
    """
    # Coordinate frame:
    #   X = 0.0 is the center of the 10.0mm MODULE_GAP (hinge pin centerline)
    #   Z = 0.0 is the top face of the frame wall (saddle rests on Z = 0, legs reach Z = -LEG_DEPTH)
    #   Frame outer face sits at X = side_sign * HALF_GAP (±5.0mm)
    outer_face_x = side_sign * HALF_GAP

    # Outer leg (inside the 10.0mm gap, width = LEG_T = 3.0mm)
    if side_sign < 0:
        x_outer_leg = outer_face_x
        x_inner_leg = outer_face_x - SLOT_W - LEG_T
        x_bridge    = x_inner_leg
    else:
        x_outer_leg = outer_face_x - LEG_T
        x_inner_leg = outer_face_x + SLOT_W
        x_bridge    = x_outer_leg

    bridge_w = LEG_T + SLOT_W + LEG_T  # 14.2mm

    outer_leg = Part.makeBox(LEG_T, HINGE_LEN, LEG_DEPTH)
    outer_leg.translate(App.Vector(x_outer_leg, 0.0, -LEG_DEPTH))

    inner_leg = Part.makeBox(LEG_T, HINGE_LEN, LEG_DEPTH)
    inner_leg.translate(App.Vector(x_inner_leg, 0.0, -LEG_DEPTH))

    bridge = Part.makeBox(bridge_w, HINGE_LEN, BRIDGE_T)
    bridge.translate(App.Vector(x_bridge, 0.0, 0.0))

    # Small snap-in chamfer on bottom inside edge of inner leg (easy clip onto frame wall)
    chamf_h = 1.6
    chamf_x = (x_inner_leg + LEG_T - 0.8) if side_sign < 0 else x_inner_leg
    lead_in = Part.makeBox(0.8, HINGE_LEN + 0.2, chamf_h)
    lead_in.translate(App.Vector(chamf_x, -0.1, -LEG_DEPTH - 0.05))
    inner_leg = inner_leg.cut(lead_in).removeSplitter()

    # Subtle internal friction rib on inner face (0.3mm bump for rattle-free latch)
    rib_x = (x_inner_leg + LEG_T - 0.05) if side_sign < 0 else (x_inner_leg - 0.25)
    rib = Part.makeBox(0.30, HINGE_LEN - 4.0, 1.4)
    rib.translate(App.Vector(rib_x, 2.0, -LEG_DEPTH + 3.0))

    parts = [outer_leg, inner_leg, bridge, rib]

    # Alternating hinge knuckles connected cleanly to the outer leg/bridge
    for y0, y1 in knuckle_ranges:
        k_len = y1 - y0
        barrel = Part.makeCylinder(
            KNUCKLE_OUTER_R, k_len, App.Vector(0.0, y0, KNUCKLE_Z), App.Vector(0, 1, 0)
        )
        # Arm connecting the barrel (X=0, Z=KNUCKLE_Z) smoothly into the saddle bridge
        arm_x = -KNUCKLE_OUTER_R if side_sign > 0 else 0.0
        arm_w = HALF_GAP + KNUCKLE_OUTER_R if side_sign > 0 else HALF_GAP
        if side_sign < 0:
            arm_x = outer_face_x - LEG_T
            arm_w = LEG_T + HALF_GAP
        else:
            arm_x = 0.0
            arm_w = HALF_GAP
        arm = Part.makeBox(arm_w, k_len, KNUCKLE_Z)
        arm.translate(App.Vector(arm_x, y0, 0.0))
        parts.extend([barrel, arm])

    leaf = parts[0]
    for p in parts[1:]:
        leaf = leaf.fuse(p)
    leaf = leaf.removeSplitter()

    # Cut continuous Ø4.2mm pin bore along the hinge axis
    bore = Part.makeCylinder(
        PIN_BORE_R, HINGE_LEN + 2.0, App.Vector(0.0, -1.0, KNUCKLE_Z), App.Vector(0, 1, 0)
    )
    leaf = leaf.cut(bore).removeSplitter()

    # Cut M3 locking hole through the top of the saddle bridge (optional bolt retention)
    bolt_x = outer_face_x - (SLOT_W / 2.0) if side_sign < 0 else outer_face_x + (SLOT_W / 2.0)
    for by in (6.0, HINGE_LEN - 6.0):
        bolt_hole = Part.makeCylinder(1.6, BRIDGE_T + 1.0, App.Vector(bolt_x, by, -0.5))
        leaf = leaf.cut(bolt_hole).removeSplitter()

    return leaf


def construct_fold_hinge_leaf_a():
    """Outer-knuckle leaf (Left wall, X <= -5.0mm)."""
    k1_end = 7.0
    k2_start = HINGE_LEN - 7.0
    return _make_u_clip_leaf(-1, [(0.0, k1_end), (k2_start, HINGE_LEN)])


def construct_fold_hinge_leaf_b():
    """Center-knuckle leaf (Right wall, X >= +5.0mm)."""
    return _make_u_clip_leaf(+1, [(7.0 + AXIAL_GAP, HINGE_LEN - 7.0 - AXIAL_GAP)])


def construct_fold_hinge():
    """Builds and returns the assembled 2-leaf hinge compound (Leaf A + Leaf B)."""
    leaf_a = construct_fold_hinge_leaf_a()
    leaf_b = construct_fold_hinge_leaf_b()
    return Part.makeCompound([leaf_a, leaf_b])


def main():
    doc = App.ActiveDocument or App.newDocument("FoldHinge")
    leaf_a = construct_fold_hinge_leaf_a()
    leaf_b = construct_fold_hinge_leaf_b()

    obj_a = doc.addObject("Part::Feature", "FoldHinge_LeafA")
    obj_a.Shape = leaf_a
    if hasattr(obj_a, "ViewObject") and obj_a.ViewObject:
        obj_a.ViewObject.ShapeColor = (0.20, 0.55, 0.90)

    obj_b = doc.addObject("Part::Feature", "FoldHinge_LeafB")
    obj_b.Shape = leaf_b
    if hasattr(obj_b, "ViewObject") and obj_b.ViewObject:
        obj_b.ViewObject.ShapeColor = (0.95, 0.55, 0.15)

    doc.recompute()

    os.makedirs(EXPORT_DIR, exist_ok=True)
    comp = Part.makeCompound([leaf_a, leaf_b])
    stem = export_stem("fold_hinge")
    step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
    stl_path = os.path.join(EXPORT_DIR, f"{stem}.stl")
    for p in (step_path, stl_path):
        if os.path.exists(p):
            os.remove(p)
    comp.exportStep(step_path)
    comp.exportStl(stl_path)

    # Also export individual printable leaves
    for name, shape in ((f"{stem}_leaf_a", leaf_a), (f"{stem}_leaf_b", leaf_b)):
        sp = os.path.join(EXPORT_DIR, f"{name}.step")
        st = os.path.join(EXPORT_DIR, f"{name}.stl")
        for p in (sp, st):
            if os.path.exists(p):
                os.remove(p)
        shape.exportStep(sp)
        shape.exportStl(st)

    print(f"Exported {stem}, {stem}_leaf_a, and {stem}_leaf_b to {EXPORT_DIR}")


main()
