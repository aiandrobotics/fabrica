"""
follower_frame.py — Passive Follower Frame with Dual 360° Bearing Knuckles & Uniform Cradle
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
    TPU_BUMPER_DEPTH,
    ELEPHANTS_FOOT_CHAMFER,
    PIVOT_Z,
    PADDLE_THICKNESS,
    DRIVE_SHAFT_DIAMETER,
    BEARING_ROTATING_CLEARANCE,
    EXPORT_DIR,
    export_stem,
)

def construct_follower_frame():
    """
    Constructs the Universal Square Passive Follower Frame ([0, CELL_SIZE] x [0, CELL_SIZE]).
    Features:
    1. Strict square outer footprint (246x246mm on 256mm bed, 170x170mm on 180mm bed) with zero overhangs.
    2. Uniform 8.0mm perimeter walls on all 4 outer sides (X=0, X=cell, Y=0, Y=cell).
    3. Dual 360° closed bearing knuckles (Ø13.7mm bore) centered at X = HINGE_INSET_X (24.0mm), Z = PIVOT_Z (15.0mm),
       matching the future motorized frame hinge axis identically.
    4. 180° flap folding kinematic relief along X in [0, HINGE_INSET_X] between knuckles (Z = 8.1mm).
    5. Silent-flip TPU bumper slots (1.5mm depth) recessed into the right landing rail.
    6. 0.4mm bottom Elephant's Foot relief chamfers.
    """
    import params
    w = params.CELL_SIZE
    h = params.CELL_SIZE
    t = params.BASE_PANEL_THICKNESS
    x_hinge = params.HINGE_INSET_X  # 24.0mm fixed universal hinge centerline inside cell
    rail_w = 15.0
    wall_t = 8.0
    low_wall_h = 8.1  # Uniform wall height matching the axle-side 180° fold relief

    # 1. Main outer shell block (strict square [0, w] x [0, h] x [0, t])
    outer_box = Part.makeBox(w, h, t)

    # 2. End 360° Knuckle Rings & Middle Semi-Circular Support Cradle Wall (centered at x_hinge)
    knuckle_r = (DRIVE_SHAFT_DIAMETER / 2.0) + 3.0  # 9.4mm outer radius
    knuckle_len = rail_w
    pivot_z = PIVOT_Z  # 15.00mm (exact top deck hinge line)
    shaft_r = DRIVE_SHAFT_DIAMETER / 2.0  # 6.4mm
    sweep_z_min = pivot_z - shaft_r       # 8.60mm (clears top-mounted blade at 180° fold in X < x_hinge)

    # Bottom 360° Knuckle Barrel (Y in [0, 15mm])
    k_bot = Part.makeCylinder(knuckle_r, knuckle_len, App.Vector(x_hinge, 0, pivot_z), App.Vector(0, 1, 0))
    # Top 360° Knuckle Barrel (Y in [h - 15mm, h])
    k_top = Part.makeCylinder(knuckle_r, knuckle_len, App.Vector(x_hinge, h - knuckle_len, pivot_z), App.Vector(0, 1, 0))

    # Middle Semi-Circular Support Cradle Wall between knuckles (strictly below Z = 8.60mm in X < x_hinge)
    cradle_outer = Part.makeCylinder(knuckle_r, h - 2 * knuckle_len, App.Vector(x_hinge, knuckle_len, pivot_z), App.Vector(0, 1, 0))
    cradle_trim_top = Part.makeBox(knuckle_r * 4.0, h, knuckle_r * 2.0)
    cradle_trim_top.translate(App.Vector(x_hinge - knuckle_r * 2.0, 0, sweep_z_min))
    cradle_support = cradle_outer.cut(cradle_trim_top)

    bore_r = (DRIVE_SHAFT_DIAMETER / 2.0) + BEARING_ROTATING_CLEARANCE  # 6.85mm radius (Ø13.7mm)

    # Solid Z=0..8.1mm reinforcement webs tying both 360° knuckle rings continuously into perimeter walls
    web_bot = Part.makeBox(x_hinge + knuckle_r, knuckle_len, low_wall_h, App.Vector(0.0, 0.0, 0.0))
    web_top = Part.makeBox(x_hinge + knuckle_r, knuckle_len, low_wall_h, App.Vector(0.0, h - knuckle_len, 0.0))
    frame = outer_box.fuse([k_bot, k_top, cradle_support, web_bot, web_top]).removeSplitter()

    # 3. Open Interior Cavities, Bores, and Continuous Cradle Trough

    # A. 360° Knuckle Bearing Bores (Top & Bottom closed 360° journals)
    top_bore = Part.makeCylinder(bore_r, knuckle_len + 0.2, App.Vector(x_hinge, h - knuckle_len - 0.1, pivot_z), App.Vector(0, 1, 0))
    bot_bore = Part.makeCylinder(bore_r, knuckle_len + 0.2, App.Vector(x_hinge, -0.1, pivot_z), App.Vector(0, 1, 0))

    # B. Semi-Circular Cradle Trough (uniform Ø13.7mm from knuckle to knuckle)
    cradle_trough = Part.makeCylinder(bore_r, h - 2 * knuckle_len + 0.2, App.Vector(x_hinge, knuckle_len - 0.1, pivot_z), App.Vector(0, 1, 0))

    # B2. Lower all 4 perimeter walls between corner pillars down to uniform low_wall_h (8.1mm)
    #     Keeps full 19.4mm height on the right corner pillars and Ø18.8mm knuckle barrels on the left.
    low_cut_h = t + 6.0 - low_wall_h
    hinge_180_relief = Part.makeBox(x_hinge + 1.0, h - 2 * knuckle_len, low_cut_h)
    hinge_180_relief.translate(App.Vector(-1.0, knuckle_len, low_wall_h))
    # Also lower the left end stubs beside both knuckles (X < 14.6) so the flap folds a full 180° with 0 overlap
    knuckle_end_relief = Part.makeBox((x_hinge - knuckle_r) + 1.0, h + 2.0, low_cut_h)
    knuckle_end_relief.translate(App.Vector(-1.0, -1.0, low_wall_h))

    relief_right = Part.makeBox(wall_t + 5.0, h - 2 * rail_w, low_cut_h)
    relief_right.translate(App.Vector(w - wall_t - 4.0, rail_w, low_wall_h))

    relief_front = Part.makeBox(w - (x_hinge + knuckle_r) - rail_w, wall_t + 5.0, low_cut_h)
    relief_front.translate(App.Vector(x_hinge + knuckle_r, -1.0, low_wall_h))

    relief_back = Part.makeBox(w - (x_hinge + knuckle_r) - rail_w, wall_t + 5.0, low_cut_h)
    relief_back.translate(App.Vector(x_hinge + knuckle_r, h - wall_t - 4.0, low_wall_h))

    # C. Main Center Cavity Window with Uniform 8.0mm Perimeter Walls on all 4 sides
    cav_pts = [
        App.Vector(wall_t, rail_w, 0),
        App.Vector(x_hinge + knuckle_r, rail_w, 0),
        App.Vector(x_hinge + knuckle_r, wall_t, 0),
        App.Vector(w - rail_w, wall_t, 0),
        App.Vector(w - rail_w, rail_w, 0),
        App.Vector(w - wall_t, rail_w, 0),
        App.Vector(w - wall_t, h - rail_w, 0),
        App.Vector(w - rail_w, h - rail_w, 0),
        App.Vector(w - rail_w, h - wall_t, 0),
        App.Vector(x_hinge + knuckle_r, h - wall_t, 0),
        App.Vector(x_hinge + knuckle_r, h - rail_w, 0),
        App.Vector(wall_t, h - rail_w, 0),
        App.Vector(wall_t, rail_w, 0),
    ]
    cav_main = Part.Face(Part.makePolygon(cav_pts)).extrude(App.Vector(0, 0, t + 2.0))
    cav_main.translate(App.Vector(0, 0, -1.0))
    try:
        c_edges = [
            e for e in cav_main.Edges
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001
            and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.001
            and not (
                abs(e.BoundBox.XMin - (x_hinge + knuckle_r)) < 0.1
                and (abs(e.BoundBox.YMin - rail_w) < 0.1 or abs(e.BoundBox.YMin - (h - rail_w)) < 0.1)
            )
        ]
        if c_edges:
            cav_main = cav_main.makeFillet(2.5, c_edges)
    except Exception:
        pass

    # D. Knuckle planar bottom trim: 100% flat at Z=0.0mm
    trim_bot = Part.makeBox(w + 100.0, h + 100.0, 20.0)
    trim_bot.translate(App.Vector(-50.0, -50.0, -20.0))

    frame = frame.cut(Part.makeCompound([
        cav_main, cradle_trough, top_bore, bot_bore,
        hinge_180_relief, knuckle_end_relief, relief_right, relief_front, relief_back,
        trim_bot,
    ])).removeSplitter()

    # 4. TPU Silent-Flip Landing Bumper Slots (1.5mm recessed into the two right corner pillars)
    tpu_cutters = []
    tpu_w = 5.0
    tpu_l = 9.0
    tpu_h = TPU_BUMPER_DEPTH # 1.5mm
    for py in [rail_w / 2.0, h - (rail_w / 2.0)]:
        b = Part.makeBox(tpu_w, tpu_l, tpu_h + 0.1)
        b.translate(App.Vector(w - (rail_w / 2.0) - (tpu_w / 2.0), py - (tpu_l / 2.0), t - tpu_h))
        tpu_cutters.append(b)

    frame = frame.cut(Part.makeCompound(tpu_cutters)).removeSplitter()

    # 5. Smooth rounded outer vertical corner fillets (R=3.0mm on all 4 outer square corners)
    corner_trims = []
    for cx, cy, bx, by in [
        (w - 3.0, 3.0,     w - 3.0, 0.0),
        (w - 3.0, h - 3.0, w - 3.0, h - 3.0),
        (3.0,     3.0,     0.0,     0.0),
        (3.0,     h - 3.0, 0.0,     h - 3.0),
    ]:
        cb = Part.makeBox(3.0, 3.0, t + 2.0)
        cb.translate(App.Vector(bx, by, -1.0))
        cc = Part.makeCylinder(3.0, t + 2.0, App.Vector(cx, cy, -1.0))
        corner_trims.append(cb.cut(cc))

    # 5b. Closed rectangular slide stations for twin-pin telescoping P8 fold hinge (all 4 walls at midpoints)
    import params as _p
    _sw       = _p.FOLD_HINGE_SLOT_W
    _sh       = _p.FOLD_HINGE_SLOT_H
    _sd       = _p.FOLD_HINGE_SLEEVE_D
    _slw      = _p.FOLD_HINGE_SLEEVE_W
    _z0       = (low_wall_h - _sh) / 2.0  # 0.80mm solid floor, 0.80mm solid ceiling
    _xc       = w / 2.0
    _yc       = h / 2.0
    def _rounded_boss(bx, by, bw, bd, bh, r=2.0):
        b = Part.makeBox(bw, bd, bh).translate(App.Vector(bx, by, 0.0))
        try:
            ve = [e for e in b.Edges if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001 and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.001]
            if ve:
                b = b.makeFillet(r, ve)
        except Exception:
            pass
        return b

    _boss_list = [
        _rounded_boss(0.0, _yc - _slw / 2.0, _sd, _slw, low_wall_h),
        _rounded_boss(w - _sd, _yc - _slw / 2.0, _sd, _slw, low_wall_h),
        _rounded_boss(_xc - _slw / 2.0, 0.0, _slw, _sd, low_wall_h),
        _rounded_boss(_xc - _slw / 2.0, h - _sd, _slw, _sd, low_wall_h),
    ]
    frame = frame.fuse(_boss_list).removeSplitter()
    # Left wall: 15.0mm sleeve tunnel + wider under-axle pocket (X=15..36mm) so snap hooks catch behind X=15.0mm
    _dovetail_cuts = [
        Part.makeBox(_sd + 0.2, _sw, _sh).translate(App.Vector(-0.1, _yc - _sw / 2.0, _z0)),
        Part.makeBox(21.0, _sw + 8.0, _sh).translate(App.Vector(_sd, _yc - (_sw + 8.0) / 2.0, _z0)),
        Part.makeBox(_sd + 2.0, _sw, _sh).translate(App.Vector(w - _sd - 1.9, _yc - _sw / 2.0, _z0)),
        Part.makeBox(_sw, _sd + 2.0, _sh).translate(App.Vector(_xc - _sw / 2.0, -0.1, _z0)),
        Part.makeBox(_sw, _sd + 2.0, _sh).translate(App.Vector(_xc - _sw / 2.0, h - _sd - 1.9, _z0)),
    ]

    # 6. Bore Entry Chamfers (0.8mm x 45°) — keep symmetrical straight vertical pedestals untouched!
    chamfer_cutters = []

    def _knuckle_rim_fillet(y_face, dir_y, r_fillet=2.0):
        outer_r = knuckle_r + 6.0
        cut_cyl = Part.makeCylinder(outer_r, r_fillet + 0.1, App.Vector(x_hinge, y_face - 0.05 * dir_y, pivot_z), App.Vector(0, dir_y, 0))
        r_c = knuckle_r - r_fillet
        y_c = y_face + r_fillet * dir_y
        p1 = App.Vector(x_hinge + r_c, y_face, pivot_z)
        p2 = App.Vector(x_hinge + knuckle_r, y_c, pivot_z)
        import math as _m
        ang_mid = 0.7853981633974483
        pm = App.Vector(x_hinge + r_c + r_fillet * _m.cos(ang_mid), y_c - r_fillet * _m.sin(ang_mid) * dir_y, pivot_z)
        prof_wire = Part.Wire([
            Part.makeLine(App.Vector(x_hinge, y_face - 0.05 * dir_y, pivot_z), App.Vector(x_hinge + r_c, y_face - 0.05 * dir_y, pivot_z)),
            Part.makeLine(App.Vector(x_hinge + r_c, y_face - 0.05 * dir_y, pivot_z), p1),
            Part.Edge(Part.Arc(p1, pm, p2)),
            Part.makeLine(p2, App.Vector(x_hinge + knuckle_r, y_c + 0.1 * dir_y, pivot_z)),
            Part.makeLine(App.Vector(x_hinge + knuckle_r, y_c + 0.1 * dir_y, pivot_z), App.Vector(x_hinge, y_c + 0.1 * dir_y, pivot_z)),
            Part.makeLine(App.Vector(x_hinge, y_c + 0.1 * dir_y, pivot_z), App.Vector(x_hinge, y_face - 0.05 * dir_y, pivot_z)),
        ])
        keep_rev = Part.Face(prof_wire).revolve(App.Vector(x_hinge, y_face, pivot_z), App.Vector(0, 1, 0), 360)
        return cut_cyl.cut(keep_rev)

    # Clean flat gusset-to-ring faces let the 360° knuckles flow smoothly into the walls.
    # Both outer and inner 360° knuckle bores stay clean straight cylinders (no clipped half-cone chamfer).

    for cutter in corner_trims + chamfer_cutters + _dovetail_cuts:
        frame = frame.cut(cutter).removeSplitter()

    # Smooth CONCAVE quarter-circle fillets (cast pillow-block style) flowing from the 360° rings into front/back walls
    def _concave_fillet_right(y0, glen, z_base, r_fil=7.0):
        box = Part.makeBox(knuckle_r + r_fil + 0.5, glen, r_fil, App.Vector(x_hinge, y0, z_base))
        cut_cyl = Part.makeCylinder(r_fil, glen + 0.4, App.Vector(x_hinge + knuckle_r + r_fil - 0.2, y0 - 0.2, z_base + r_fil), App.Vector(0, 1, 0))
        return box.cut(cut_cyl)

    # Symmetrical straight vertical pedestals under both 360° rings (zero overhang, dead-flat, strongest print)
    full_ped_bot = Part.makeBox(knuckle_r * 2.0, knuckle_len, pivot_z - low_wall_h, App.Vector(x_hinge - knuckle_r, 0.0, low_wall_h))
    full_ped_top = Part.makeBox(knuckle_r * 2.0, knuckle_len, pivot_z - low_wall_h, App.Vector(x_hinge - knuckle_r, h - knuckle_len, low_wall_h))
    web_bot_fill = Part.makeBox(knuckle_r * 2.0, knuckle_len, low_wall_h, App.Vector(x_hinge - knuckle_r, 0.0, 0.0))
    web_top_fill = Part.makeBox(knuckle_r * 2.0, knuckle_len, low_wall_h, App.Vector(x_hinge - knuckle_r, h - knuckle_len, 0.0))
    gussets = [
        web_bot_fill,
        web_top_fill,
        full_ped_bot,
        full_ped_top,
    ]
    frame = frame.fuse(gussets).removeSplitter()

    # Remove leftover outer_box square shoulders beside k_bot and k_top above Z=pivot_z (15.0mm)
    for _y0 in (-0.2, h - knuckle_len - 0.2):
        _k_clean = Part.makeBox(knuckle_r * 2.0 + 4.0, knuckle_len + 0.4, t + 6.0, App.Vector(x_hinge - knuckle_r - 2.0, _y0, pivot_z))
        _k_keep = Part.makeCylinder(knuckle_r, knuckle_len + 0.8, App.Vector(x_hinge, _y0 - 0.2, pivot_z), App.Vector(0, 1, 0))
        frame = frame.cut(_k_clean.cut(_k_keep)).removeSplitter()

    # Trim inner R=2.5mm corner-fillet tabs beside k_bot and k_top cleanly down to small wall height (Z=low_wall_h)
    for _fy0 in (-0.5, h - rail_w - 0.5):
        _fillet_tab = Part.makeBox(4.0, rail_w + 1.0, t + 6.0, App.Vector(x_hinge + knuckle_r, _fy0, low_wall_h))
        frame = frame.cut(_fillet_tab).removeSplitter()

    # 7b. Split mid-span axle saddle supports (Option 3: 2x low-friction anti-sag cradles clear of P8 left pocket)
    _saddle_w = 16.0
    _p8_half = (_sw + 8.0) / 2.0 + 3.0  # clear of wider under-axle P8 snap pocket
    _sad_z_top = sweep_z_min - 0.05     # 8.55mm — strictly clears 180° blade sweep (8.60mm)
    _sad_gaps = [
        (knuckle_len, _yc - _p8_half),
        (_yc + _p8_half, h - knuckle_len),
    ]
    _saddles = []
    for _g0, _g1 in _sad_gaps:
        if _g1 - _g0 >= _saddle_w + 8.0:
            _sy = ((_g0 + _g1) - _saddle_w) / 2.0
            # Smooth continuous profile: flush with left wall (Z=8.10mm) at X=8.0, gently rising to Z=8.55mm at cradle
            _s_pts = [
                App.Vector(0.0, _sy, 0.0),
                App.Vector(x_hinge + knuckle_r, _sy, 0.0),
                App.Vector(x_hinge + knuckle_r, _sy, _sad_z_top),
                App.Vector(x_hinge - 2.3, _sy, _sad_z_top),
                App.Vector(wall_t, _sy, low_wall_h),
                App.Vector(0.0, _sy, low_wall_h),
                App.Vector(0.0, _sy, 0.0),
            ]
            _sb = Part.Face(Part.makePolygon(_s_pts)).extrude(App.Vector(0.0, _saddle_w, 0.0))
            _s_bore = Part.makeCylinder(bore_r, _saddle_w + 0.4, App.Vector(x_hinge, _sy - 0.2, pivot_z), App.Vector(0, 1, 0))
            _saddles.append(_sb.cut(_s_bore))
    if _saddles:
        frame = frame.fuse(_saddles).removeSplitter()

    # Re-apply bores to ensure 100% open bore channels
    frame = frame.cut(bot_bore).removeSplitter()
    frame = frame.cut(top_bore).removeSplitter()

    # 9b. Smooth 0.5mm top reveal chamfers on perimeter wall & corner pillar top edges
    try:
        top_edges = [
            e for e in frame.Edges
            if e.Length > 10.0
            and (
                (abs(e.BoundBox.ZMin - low_wall_h) < 0.05 and abs(e.BoundBox.ZMax - low_wall_h) < 0.05)
                or (abs(e.BoundBox.ZMin - t) < 0.05 and abs(e.BoundBox.ZMax - t) < 0.05)
            )
        ]
        if top_edges:
            cand = frame.makeChamfer(0.5, top_edges)
            if cand.isValid() and len(cand.Solids) == 1:
                frame = cand.removeSplitter()
    except Exception:
        pass

    # 10. Elephant's Foot Relief Chamfer along outer bottom bed edges
    try:
        base_edges = [
            e for e in frame.Edges
            if abs(e.BoundBox.ZMin) < 0.001 and abs(e.BoundBox.ZMax) < 0.001 and e.Length > 10.0
        ]
        if base_edges:
            frame = frame.makeChamfer(ELEPHANTS_FOOT_CHAMFER, base_edges)
            frame = frame.removeSplitter()
    except Exception:
        pass

    # Export STEP and STL (skip when imported by interactive GUI macro)
    if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
        stem = export_stem("follower_frame")
        step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
        stl_path  = os.path.join(EXPORT_DIR, f"{stem}.stl")
        os.makedirs(EXPORT_DIR, exist_ok=True)
        for path in (step_path, stl_path):
            if os.path.exists(path):
                os.remove(path)

        frame.exportStep(step_path)
        frame.exportStl(stl_path)
        print(f"Exported to {step_path} and {stl_path}")
    return frame

def main():
    doc = App.ActiveDocument or App.newDocument("FollowerFrame")
    shape = construct_follower_frame()
    feature = doc.addObject("Part::Feature", "FollowerFrame")
    feature.Shape = shape

def export_part():
    main()

export_part()

