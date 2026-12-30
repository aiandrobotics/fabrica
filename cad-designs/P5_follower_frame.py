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

    frame = outer_box.fuse([k_bot, k_top, cradle_support]).removeSplitter()

    # 3. Open Interior Cavities, Bores, and Continuous Cradle Trough

    # A. 360° Knuckle Bearing Bores (Top & Bottom closed 360° journals)
    top_bore = Part.makeCylinder(bore_r, knuckle_len + 0.2, App.Vector(x_hinge, h - knuckle_len - 0.1, pivot_z), App.Vector(0, 1, 0))
    bot_bore = Part.makeCylinder(bore_r, knuckle_len + 0.2, App.Vector(x_hinge, -0.1, pivot_z), App.Vector(0, 1, 0))

    # B. Semi-Circular Cradle Trough (uniform Ø13.7mm from knuckle to knuckle)
    cradle_trough = Part.makeCylinder(bore_r, h - 2 * knuckle_len + 0.2, App.Vector(x_hinge, knuckle_len - 0.1, pivot_z), App.Vector(0, 1, 0))

    # B2. Lower all 4 perimeter walls between corner pillars down to uniform low_wall_h (8.1mm)
    #     Keeps full 19.4mm height on the 4 corner pillars (15x15mm on right, knuckle blocks on left).
    low_cut_h = t + 6.0 - low_wall_h
    hinge_180_relief = Part.makeBox(x_hinge + 1.0, h - 2 * knuckle_len, low_cut_h)
    hinge_180_relief.translate(App.Vector(-1.0, knuckle_len, low_wall_h))

    relief_right = Part.makeBox(wall_t + 2.0, h - 2 * rail_w, low_cut_h)
    relief_right.translate(App.Vector(w - wall_t - 1.0, rail_w, low_wall_h))

    relief_front = Part.makeBox(w - (x_hinge + knuckle_r) - rail_w, wall_t + 2.0, low_cut_h)
    relief_front.translate(App.Vector(x_hinge + knuckle_r, -1.0, low_wall_h))

    relief_back = Part.makeBox(w - (x_hinge + knuckle_r) - rail_w, wall_t + 2.0, low_cut_h)
    relief_back.translate(App.Vector(x_hinge + knuckle_r, h - wall_t - 1.0, low_wall_h))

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
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001 and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.001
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
        hinge_180_relief, relief_right, relief_front, relief_back,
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

    # 6. Outer Knuckle Circular Rim & Bore Entry Chamfers (centered at x_hinge)
    chamfer_cutters = []
    c_rim = 1.0  # 1.0mm 45° outer rim chamfer

    # Bottom Knuckle (Y = 0) Outer Rim Chamfer (strictly bounded by cylinder of radius knuckle_r)
    cyl_bot_bound = Part.makeCylinder(knuckle_r + 0.1, c_rim + 0.05, App.Vector(x_hinge, -0.05, pivot_z), App.Vector(0, 1, 0))
    cone_bot_keep = Part.makeCone(knuckle_r - c_rim, knuckle_r, c_rim + 0.05, App.Vector(x_hinge, -0.05, pivot_z), App.Vector(0, 1, 0))
    chamfer_cutters.append(cyl_bot_bound.cut(cone_bot_keep))

    # Bottom Knuckle Bore Entry Chamfer (0.8mm x 45°)
    cone_bot_bore = Part.makeCone(bore_r + 0.8, bore_r, 0.85, App.Vector(x_hinge, -0.05, pivot_z), App.Vector(0, 1, 0))
    chamfer_cutters.append(cone_bot_bore)

    # Top Knuckle (Y = H) Outer Rim Chamfer (strictly bounded by cylinder of radius knuckle_r)
    cyl_top_bound = Part.makeCylinder(knuckle_r + 0.1, c_rim + 0.05, App.Vector(x_hinge, h + 0.05, pivot_z), App.Vector(0, -1, 0))
    cone_top_keep = Part.makeCone(knuckle_r - c_rim, knuckle_r, c_rim + 0.05, App.Vector(x_hinge, h + 0.05, pivot_z), App.Vector(0, -1, 0))
    chamfer_cutters.append(cyl_top_bound.cut(cone_top_keep))

    # Top Knuckle Bore Entry Chamfer (0.8mm x 45°)
    cone_top_bore = Part.makeCone(bore_r + 0.8, bore_r, 0.85, App.Vector(x_hinge, h + 0.05, pivot_z), App.Vector(0, -1, 0))
    chamfer_cutters.append(cone_top_bore)

    for cutter in corner_trims + chamfer_cutters:
        frame = frame.cut(cutter).removeSplitter()

    # Re-apply bores to ensure 100% open bore channels
    frame = frame.cut(bot_bore).removeSplitter()
    frame = frame.cut(top_bore).removeSplitter()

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

    # Export STEP and STL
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

