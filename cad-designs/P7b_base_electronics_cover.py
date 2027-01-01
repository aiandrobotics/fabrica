"""
P7b_base_electronics_cover.py — Removable Snap-On Bottom Electronics Cover for P7 Base Module
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Print Orientation:
  - Flat bottom face (Z = 0) directly on build plate. Zero supports required.

Features:
  - Sits 100% flush (Z = 0.0..2.8mm) inside P7_base_module's bottom electronics enclosure.
  - 2x rear slide-in tongue tabs engage rear wall pockets (insert back first, snap front down).
  - 2x flexible side cantilever snap-latch arms with outward barb hooks lock inside P7 side pockets.
  - 4x universal 45° diagonal M2 corner slot standoffs for 90x70mm (up to 90x79mm) perfboard,
    with recessed underside M2 nut pockets so screws/nuts sit flush above the table.
  - 5x pill-shaped convection cooling vents beneath the perfboard.
"""

import os
import sys
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import FreeCAD as App
import Part
import params


def _rounded_box(w, d, h, r):
    r = min(r, w / 2.0 - 0.02, d / 2.0 - 0.02)
    k = 1.0 - math.sin(math.pi / 4.0)
    p1, p2 = App.Vector(r, 0, 0), App.Vector(w - r, 0, 0)
    p3, p4 = App.Vector(w, r, 0), App.Vector(w, d - r, 0)
    p5, p6 = App.Vector(w - r, d, 0), App.Vector(r, d, 0)
    p7, p8 = App.Vector(0, d - r, 0), App.Vector(0, r, 0)
    wire = Part.Wire([
        Part.makeLine(p1, p2),
        Part.Edge(Part.Arc(p2, App.Vector(w - r * k, r * k, 0), p3)),
        Part.makeLine(p3, p4),
        Part.Edge(Part.Arc(p4, App.Vector(w - r * k, d - r * k, 0), p5)),
        Part.makeLine(p5, p6),
        Part.Edge(Part.Arc(p6, App.Vector(r * k, d - r * k, 0), p7)),
        Part.makeLine(p7, p8),
        Part.Edge(Part.Arc(p8, App.Vector(r * k, r * k, 0), p1)),
    ])
    return Part.Face(wire).extrude(App.Vector(0, 0, h))


def _oriented_rounded_box_z(length, width, height, cx, cy, z_start, angle_deg):
    r = min(length, width) / 2.0 - 0.02
    box = _rounded_box(length, width, height, r)
    box.translate(App.Vector(-length / 2.0, -width / 2.0, z_start))
    if abs(angle_deg) > 1e-6:
        box.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), angle_deg)
    box.translate(App.Vector(cx, cy, 0.0))
    return box


def construct_base_electronics_cover():
    """
    Constructs the removable snap-on bottom cover plate positioned in P7_base_module coordinates
    (centered at X = CELL_SIZE/2, Y in [8.3, 97.7mm], Z in [0.0, 2.8mm]).
    """
    w = params.CELL_SIZE
    thin_rail = 8.0
    rail_w = 15.0
    enc_in_w = w - 2.0 * thin_rail  # Reuses existing outer frame walls (230mm @ 256mm, 154mm @ 180mm)
    enc_in_d = params.BASE_ENC_INNER_D
    clr = params.BASE_COVER_CLEAR        # 0.30mm per side
    cov_t = params.BASE_COVER_THICKNESS  # 2.80mm

    cov_w = enc_in_w - 2.0 * clr
    cov_d = enc_in_d - 2.0 * clr
    cx = w / 2.0
    x0 = cx - cov_w / 2.0
    x1 = cx + cov_w / 2.0
    y0 = 8.0 + clr
    y1 = y0 + cov_d
    pb_cy = (y0 + y1) / 2.0

    # 1. Main flat bottom plate (flush Z = 0.0..2.8mm) with corner notches clearing the 2 front 15x15mm pillars
    plate = _rounded_box(cov_w, cov_d, cov_t, 2.0)
    plate.translate(App.Vector(x0, y0, 0.0))
    notch_d = (rail_w + clr) - y0
    if notch_d > 0:
        corner_notches = [
            Part.makeBox((rail_w + clr) - x0 + 0.5, notch_d + 0.5, cov_t + 1.0, App.Vector(x0 - 0.5, y0 - 0.5, -0.5)),
            Part.makeBox(x1 - (w - rail_w - clr) + 0.5, notch_d + 0.5, cov_t + 1.0, App.Vector(w - rail_w - clr, y0 - 0.5, -0.5)),
        ]
        # On compact 180mm bed, also clear Left/Right P8 hinge bosses protruding into X=[8..15], [w-15..w-8]
        boss_y0 = (w / 2.0) - (params.FOLD_HINGE_SLEEVE_W / 2.0) - 1.5
        if boss_y0 < y1:
            corner_notches.extend([
                Part.makeBox((rail_w + clr) - x0 + 0.5, (y1 - boss_y0) + 0.5, cov_t + 1.0, App.Vector(x0 - 0.5, boss_y0, -0.5)),
                Part.makeBox(x1 - (w - rail_w - clr) + 0.5, (y1 - boss_y0) + 0.5, cov_t + 1.0, App.Vector(w - rail_w - clr, boss_y0, -0.5)),
            ])
        plate = plate.cut(Part.makeCompound(corner_notches)).removeSplitter()

    # 2. 4x Vertical Cantilever Snap-Fit Legs (same proven ramped-bead mechanism as P12_interface_panel)
    #    Prints vertically upward with zero supports; clicks into concealed 45° pockets in P7 Left/Right walls.
    def _snap_leg_x(cy, x_outer_face, z_base, width_y, leg_t, reach_z, bead_out, bead_z_bot, bead_h, direction):
        # direction = -1 for Left leg (bead protrudes -X), +1 for Right leg (bead protrudes +X)
        x_in = x_outer_face - leg_t * direction
        x_min = min(x_outer_face, x_in)
        leg = Part.makeBox(leg_t, width_y, reach_z + 0.5, App.Vector(x_min, cy - width_y / 2.0, z_base - 0.5))
        ramp_h = bead_out  # 45 deg top lead-in ramp for effortless hand snap-in
        x_tip = x_outer_face + bead_out * direction
        x_base = x_outer_face - 0.1 * direction
        pts = [
            App.Vector(x_base, cy - width_y / 2.0, bead_z_bot),
            App.Vector(x_tip,  cy - width_y / 2.0, bead_z_bot),
            App.Vector(x_tip,  cy - width_y / 2.0, bead_z_bot + bead_h),
            App.Vector(x_base, cy - width_y / 2.0, bead_z_bot + bead_h + ramp_h),
            App.Vector(x_base, cy - width_y / 2.0, bead_z_bot),
        ]
        bead = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, width_y, 0))
        return leg.fuse(bead).removeSplitter()

    leg_ys = [30.0, 72.0] if w >= 200.0 else [28.0, 52.0]
    snap_legs = []
    for ly in leg_ys:
        snap_legs.append(_snap_leg_x(
            cy=ly, x_outer_face=x0, z_base=cov_t,
            width_y=10.0, leg_t=1.6, reach_z=5.0,
            bead_out=1.0, bead_z_bot=4.6, bead_h=1.6, direction=-1
        ))
        snap_legs.append(_snap_leg_x(
            cy=ly, x_outer_face=x1, z_base=cov_t,
            width_y=10.0, leg_t=1.6, reach_z=5.0,
            bead_out=1.0, bead_z_bot=4.6, bead_h=1.6, direction=+1
        ))
    slit_cuts = []

    # 4. Universal 90x70mm (fits up to 90x79mm) Perfboard 4x Diagonal 45° M2 Standoffs
    pb_w = params.PERFBOARD_WIDTH   # 90.0mm
    pb_d = params.PERFBOARD_HEIGHT  # 70.0mm
    standoff_h = 3.2                # Board seats at Z = 6.0mm (11.4mm component clearance below Z = 17.4mm deck)
    board_seat_z = cov_t + standoff_h
    slot_w = params.PERFBOARD_SLOT_WIDTH
    slot_inset_min = params.PERFBOARD_SLOT_INSET_MIN
    slot_inset_max = params.PERFBOARD_SLOT_INSET_MAX
    pocket_w = params.PERFBOARD_NUT_POCKET_WIDTH
    pocket_margin = params.PERFBOARD_NUT_POCKET_MARGIN
    pocket_depth = 1.8
    bridge_h = 0.4

    slot_c2c = (slot_inset_max - slot_inset_min) * math.sqrt(2.0)
    slot_len = slot_c2c + slot_w
    pocket_len = slot_c2c + 2.0 * pocket_margin
    inset_mid = 0.5 * (slot_inset_min + slot_inset_max)
    pad_len = slot_len + 4.8
    pad_w = slot_w + 5.6

    pb_mounts = []
    m2_cuts = []
    for sx in (-1.0, 1.0):
        for sy_s in (-1.0, 1.0):
            corner_x = cx + sx * (pb_w / 2.0)
            corner_y = pb_cy + sy_s * (pb_d / 2.0)
            mid_x = corner_x - sx * inset_mid
            mid_y = corner_y - sy_s * inset_mid
            angle_deg = math.degrees(math.atan2(-sy_s, -sx))

            pb_mounts.append(_oriented_rounded_box_z(pad_len, pad_w, board_seat_z, mid_x, mid_y, 0.0, angle_deg))
            m2_cuts.append(_oriented_rounded_box_z(pocket_len, pocket_w, pocket_depth + 0.1, mid_x, mid_y, -0.1, angle_deg))
            m2_cuts.append(_oriented_rounded_box_z(pocket_len, slot_w, bridge_h + 0.2, mid_x, mid_y, pocket_depth - 0.1, angle_deg))
            m2_cuts.append(_oriented_rounded_box_z(
                slot_len, slot_w, board_seat_z - (pocket_depth + bridge_h) + 1.2,
                mid_x, mid_y, pocket_depth + bridge_h - 0.2, angle_deg
            ))

    # 2x center anti-flex edge pads
    for dy in (-pb_d / 2.0 + 3.0, pb_d / 2.0 - 3.0):
        pb_mounts.append(Part.makeCylinder(2.4, board_seat_z, App.Vector(cx, pb_cy + dy, 0.0)))

    # 5x pill-shaped passive cooling vents centered under perfboard
    vents = []
    for dy in (-18.0, -9.0, 0.0, 9.0, 18.0):
        v = _rounded_box(50.0, 2.8, cov_t + 2.0, 1.35)
        v.translate(App.Vector(cx - 25.0, pb_cy + dy - 1.4, -1.0))
        vents.append(v)

    cover = plate.fuse(snap_legs + pb_mounts).removeSplitter()
    cover = cover.cut(Part.makeCompound(slit_cuts + m2_cuts + vents)).removeSplitter()

    # 5. Elephant's Foot Relief Chamfer (0.4mm) along outer bottom bed edges for effortless snap-in fit
    try:
        base_edges = [
            e for e in cover.Edges
            if abs(e.BoundBox.ZMin) < 0.001 and abs(e.BoundBox.ZMax) < 0.001 and e.Length > 10.0
        ]
        if base_edges:
            cand = cover.makeChamfer(params.ELEPHANTS_FOOT_CHAMFER, base_edges)
            if cand.isValid() and len(cand.Solids) == 1:
                cover = cand.removeSplitter()
    except Exception:
        pass

    # Export STEP and STL (skip when imported by interactive GUI macro)
    if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
        stem = params.export_stem("base_electronics_cover")
        step_path = os.path.join(params.EXPORT_DIR, f"{stem}.step")
        stl_path = os.path.join(params.EXPORT_DIR, f"{stem}.stl")
        os.makedirs(params.EXPORT_DIR, exist_ok=True)
        cover.exportStep(step_path)
        cover.exportStl(stl_path)
        print(f"Exported to {step_path} and {stl_path}")
    return cover


def main():
    doc = App.ActiveDocument or App.newDocument("BaseElectronicsCover")
    shape = construct_base_electronics_cover()
    obj = doc.addObject("Part::Feature", "BaseElectronicsCover")
    obj.Shape = shape


if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
    main()
