"""
motorized_frame.py — Universal Square Motorized Outer Frame Chassis ([0, CELL_SIZE] x [0, CELL_SIZE])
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
    PADDLE_THICKNESS,
    DRIVE_SHAFT_DIAMETER,
    BEARING_ROTATING_CLEARANCE,
    TPU_BUMPER_DEPTH,
    EXPORT_DIR,
    export_stem,
)

def construct_motorized_frame():
    """
    Constructs the Universal Square Active Motorized Frame ([0, CELL_SIZE] x [0, CELL_SIZE]).
    Features:
      1. Strict square outer footprint (246x246mm on 256mm bed, 170x170mm on 180mm bed) with zero overhangs.
      2. Uniform 8.0mm perimeter walls (dovetails removed to match universal square follower_frame).
      3. Complete continuous inner enclosure wall sealing the motor compartment (X in [0, 72.0mm]).
      4. Hinge/axle centerline at X = HINGE_INSET_X (24.0mm), Z = PIVOT_Z (15.0mm), matching P5/P6 identically.
      5. Solid front mounting towers with 4x M3 through-holes spaced per MG996R motor specs.
      6. 100% Flat Base Plane at Z=0.0mm.
    """
    import params
    w = params.CELL_SIZE
    h = params.CELL_SIZE
    t = params.BASE_PANEL_THICKNESS
    x_hinge = params.HINGE_INSET_X  # 24.0mm fixed universal hinge centerline inside cell
    rail_w = 15.0
    wall_t = 8.0
    low_wall_h = 8.1  # Uniform wall height matching the axle-side 180° fold relief
    bottom_thick = 3.0
    pivot_z = PIVOT_Z        # 15.0mm

    knuckle_r = (DRIVE_SHAFT_DIAMETER / 2.0) + 3.0  # 9.4mm radius
    knuckle_len = 15.0
    # MG996R Motor Module Fixed Hardware Zone (anchored at top edge Y = h):
    k_top_start_y = h - 77.0
    k_top_len = 15.0  # Knuckle barrel spans Y in [h - 77.0, h - 62.0]
    # 1. Base 4-Wall Perimeter Frame (strict square [0, w] x [0, h] x [0, t])
    outer_box = Part.makeBox(w, h, t)
    shaft_r = DRIVE_SHAFT_DIAMETER / 2.0  # 6.4mm
    sweep_z_min = pivot_z - shaft_r       # 8.60mm (clears top-mounted blade at 180° fold in X < x_hinge)

    # Bottom 360° Knuckle Barrel (Y in [0, 15mm])
    k_bot = Part.makeCylinder(knuckle_r, knuckle_len, App.Vector(x_hinge, 0, pivot_z), App.Vector(0, 1, 0))
    # Top Knuckle Barrel at Y in [h - 77.0, h - 62.0mm] (surrounding servo adapter journal)
    k_top = Part.makeCylinder(knuckle_r, k_top_len, App.Vector(x_hinge, k_top_start_y, pivot_z), App.Vector(0, 1, 0))
    # Middle Semi-Circular Support Cradle Wall between knuckles (strictly below Z = 8.60mm in X < x_hinge)
    cradle_outer = Part.makeCylinder(knuckle_r, k_top_start_y - knuckle_len, App.Vector(x_hinge, knuckle_len, pivot_z), App.Vector(0, 1, 0))
    cradle_trim_top = Part.makeBox(knuckle_r * 4.0, h, knuckle_r * 2.0)
    cradle_trim_top.translate(App.Vector(x_hinge - knuckle_r * 2.0, 0, sweep_z_min))
    cradle_support = cradle_outer.cut(cradle_trim_top)

    bore_r = (DRIVE_SHAFT_DIAMETER / 2.0) + BEARING_ROTATING_CLEARANCE # 6.85mm

    # Continuous Solid Base Plate under entire motor zone and knuckle (X in [0.0, 72.0mm], Y in [h-77, h], Z in [0.0, 3.0mm])
    module_base_floor = Part.makeBox(72.0, h - k_top_start_y, bottom_thick)
    module_base_floor.translate(App.Vector(x_hinge - 24.0, k_top_start_y, 0.0))

    # Knuckle Solid Vertical Pedestal anchoring knuckle to base floor
    knuckle_pedestal = Part.makeBox(knuckle_r * 2.0, 15.0, pivot_z)
    knuckle_pedestal.translate(App.Vector(x_hinge - knuckle_r, k_top_start_y, 0.0))

    # Solid Housing Perimeter at Y in [h - 46.8, h] (X in [0.0, 72.0mm], Z in [0.0, 27.2mm])
    t_servo = 27.2
    towers_start_y = h - 46.8
    bay_start_y = towers_start_y
    bay_len = h - bay_start_y # 46.8mm
    housing_box = Part.makeBox(72.0, bay_len, t_servo)
    housing_box.translate(App.Vector(x_hinge - 24.0, bay_start_y, 0.0))

    frame = outer_box.fuse([k_bot, k_top, cradle_support, module_base_floor, knuckle_pedestal, housing_box]).removeSplitter()

    # 2. Main Open Cavity, Bores, and Cradle Trough

    # Semi-Circular Cradle Trough between knuckles (supports half-cylinder axle from below)
    cradle_trough = Part.makeCylinder(bore_r, k_top_start_y - knuckle_len + 0.1, App.Vector(x_hinge, knuckle_len - 0.1, pivot_z), App.Vector(0, 1, 0))

    # Unified L-Shaped Main Cavity with Uniform 8.0mm Perimeter Walls (no right corner bumps)
    cav_pts = [
        App.Vector(wall_t, rail_w, 0),
        App.Vector(x_hinge + knuckle_r, rail_w, 0),
        App.Vector(x_hinge + knuckle_r, wall_t, 0),
        App.Vector(w - wall_t, wall_t, 0),
        App.Vector(w - wall_t, h - wall_t, 0),
        App.Vector(x_hinge + 48.0, h - wall_t, 0),
        App.Vector(x_hinge + 48.0, k_top_start_y, 0),
        App.Vector(wall_t, k_top_start_y, 0),
        App.Vector(wall_t, rail_w, 0),
    ]
    cav_wire = Part.makePolygon(cav_pts)
    cav_face = Part.Face(cav_wire)
    cav_main = cav_face.extrude(App.Vector(0, 0, t + 2.0))
    cav_main.translate(App.Vector(0, 0, -1.0))
    try:
        c_edges = [
            e for e in cav_main.Edges
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001
            and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.001
            and not (abs(e.BoundBox.XMin - (x_hinge + knuckle_r)) < 0.1 and abs(e.BoundBox.YMin - rail_w) < 0.1)
        ]
        if c_edges:
            cav_main = cav_main.makeFillet(2.5, c_edges)
    except Exception:
        pass

    # Front-Right Screw Access Pocket
    cut_screw_access_right = Part.makeBox(48.0 - knuckle_r, towers_start_y - k_top_start_y, 30.0)
    cut_screw_access_right.translate(App.Vector(x_hinge + knuckle_r, k_top_start_y, bottom_thick))

    # Front-Left Screw Access Pocket (starts behind top knuckle so left wall stays tied solidly into knuckle ring)
    cut_screw_access_left = Part.makeBox(13.5, towers_start_y - (k_top_start_y + k_top_len), 30.0)
    cut_screw_access_left.translate(App.Vector(x_hinge - 24.5, k_top_start_y + k_top_len, bottom_thick))

    # Solid Z=0..8.1mm reinforcement webs tying both 360° knuckle rings continuously into the perimeter walls
    web_bot = Part.makeBox(x_hinge + knuckle_r, knuckle_len, low_wall_h, App.Vector(0.0, 0.0, 0.0))
    web_top = Part.makeBox(x_hinge - knuckle_r + 0.5, k_top_len, low_wall_h, App.Vector(0.0, k_top_start_y, 0.0))
    frame = frame.fuse([web_bot, web_top]).removeSplitter()

    # Lower all 4 perimeter walls between corner pillars / motor bay down to uniform low_wall_h (8.1mm)
    low_cut_h = t + 6.0 - low_wall_h
    hinge_180_relief = Part.makeBox(x_hinge + 1.0, k_top_start_y - knuckle_len, low_cut_h)
    hinge_180_relief.translate(App.Vector(-1.0, knuckle_len, low_wall_h))
    # Also lower the left end stub beside the bottom knuckle (X < 14.6, Y in [0, 15]) so the flap folds a full 180°
    knuckle_end_relief = Part.makeBox((x_hinge - knuckle_r) + 1.0, knuckle_len + 1.0, low_cut_h)
    knuckle_end_relief.translate(App.Vector(-1.0, -1.0, low_wall_h))

    relief_right = Part.makeBox(wall_t + 5.0, h - 2 * rail_w, low_cut_h)
    relief_right.translate(App.Vector(w - wall_t - 4.0, rail_w, low_wall_h))

    relief_front = Part.makeBox(w - (x_hinge + knuckle_r) - rail_w, wall_t + 5.0, low_cut_h)
    relief_front.translate(App.Vector(x_hinge + knuckle_r, -1.0, low_wall_h))

    relief_back = Part.makeBox(w - (x_hinge + 48.0) - rail_w, wall_t + 5.0, low_cut_h)
    relief_back.translate(App.Vector(x_hinge + 48.0, h - wall_t - 4.0, low_wall_h))

    for cav in [cav_main, cradle_trough, hinge_180_relief, knuckle_end_relief, relief_right, relief_front, relief_back, cut_screw_access_right, cut_screw_access_left]:
        frame = frame.cut(cav).removeSplitter()

    # Remove the leftover outer_box wall stub beside the top-left screw access pocket above Z=8.1mm
    left_stub_cut = Part.makeBox(13.5, towers_start_y - k_top_start_y, low_cut_h, App.Vector(-1.0, k_top_start_y, low_wall_h))
    frame = frame.cut(left_stub_cut).removeSplitter()

    # Trim sharp square vertical corners of knuckle_pedestal beside both barrels above Z=8.1mm
    def _clear_barrel_box(y0, y1, z_floor):
        big = Part.makeBox(knuckle_r * 4.0, y1 - y0, knuckle_r * 3.0, App.Vector(x_hinge - knuckle_r * 2.0, y0, z_floor))
        cyl = Part.makeCylinder(knuckle_r, y1 - y0 + 0.4, App.Vector(x_hinge, y0 - 0.2, pivot_z), App.Vector(0, 1, 0))
        return big.cut(cyl)

    frame = frame.cut(_clear_barrel_box(k_top_start_y, k_top_start_y + k_top_len, bottom_thick)).removeSplitter()

    # Symmetrical straight vertical pedestals under both 360° rings (zero overhang, dead-flat, strongest print)
    full_ped_bot = Part.makeBox(knuckle_r * 2.0, knuckle_len, pivot_z - low_wall_h, App.Vector(x_hinge - knuckle_r, 0.0, low_wall_h))
    full_ped_top = Part.makeBox(knuckle_r * 2.0, 7.5, pivot_z - bottom_thick, App.Vector(x_hinge - knuckle_r, k_top_start_y, bottom_thick))
    web_bot_fill = Part.makeBox(knuckle_r * 2.0, knuckle_len, low_wall_h, App.Vector(x_hinge - knuckle_r, 0.0, 0.0))
    web_top_fill = Part.makeBox(x_hinge + knuckle_r, 7.5, low_wall_h, App.Vector(0.0, k_top_start_y, 0.0))
    gussets = [
        web_bot_fill,
        web_top_fill,
        full_ped_bot,
        full_ped_top,
    ]
    frame = frame.fuse(gussets).removeSplitter()

    # Trim rear 7.5mm of k_top assembly flush with adapter_pocket (Y = k_top_start_y + 7.5mm) — dead-flat, zero bump
    _ktop_trim = Part.makeBox(x_hinge + knuckle_r + 12.0, k_top_len - 7.5 + 0.5, t + 10.0, App.Vector(-1.0, k_top_start_y + 7.5, bottom_thick))
    frame = frame.cut(_ktop_trim).removeSplitter()

    # Remove leftover outer_box square shoulders beside k_bot above Z=pivot_z (15.0mm) — matches k_top cleanly
    _kbot_clean = Part.makeBox(knuckle_r * 2.0 + 4.0, knuckle_len + 0.4, t + 6.0, App.Vector(x_hinge - knuckle_r - 2.0, -0.2, pivot_z))
    _kbot_keep = Part.makeCylinder(knuckle_r, knuckle_len + 0.8, App.Vector(x_hinge, -0.4, pivot_z), App.Vector(0, 1, 0))
    frame = frame.cut(_kbot_clean.cut(_kbot_keep)).removeSplitter()

    # Trim inner R=2.5mm corner-fillet tab beside k_bot cleanly down to small wall height (Z=low_wall_h)
    _fillet_tab_bot = Part.makeBox(4.0, rail_w + 1.0, t + 6.0, App.Vector(x_hinge + knuckle_r, -0.5, low_wall_h))
    frame = frame.cut(_fillet_tab_bot).removeSplitter()

    # 3. Hinge Bearing Bores & Knuckle Bore
    bot_bore = Part.makeCylinder(bore_r, knuckle_len + 0.2, App.Vector(x_hinge, -0.1, pivot_z), App.Vector(0, 1, 0))
    top_bore = Part.makeCylinder(bore_r, 8.2, App.Vector(x_hinge, k_top_start_y - 0.1, pivot_z), App.Vector(0, 1, 0))

    # Adapter & Horn Clearance Pocket
    adapter_pocket = Part.makeBox(26.0, towers_start_y - (k_top_start_y + 7.5), 30.0)
    adapter_pocket.translate(App.Vector(x_hinge - 13.0, k_top_start_y + 7.5, bottom_thick))

    # 100% Planar bottom trim at Z=0.0mm across entire module footprint
    trim_bot_flat = Part.makeBox(w + 100.0, h + 100.0, 20.0)
    trim_bot_flat.translate(App.Vector(-50.0, -50.0, -20.0))

    for b in [bot_bore, top_bore, adapter_pocket, trim_bot_flat]:
        frame = frame.cut(b).removeSplitter()

    # 4. Top Drop-In Servo Bay Cavity with Solid Resting Base Floor at Z = 5.25mm
    z_motor_rest = 5.25  # EXACT bottom plane of MG996R servo motor when spline is aligned at Z = 15.00mm
    towers_t = 5.0       # 5.0mm thick mounting tower posts

    # A) Body pass-through between towers
    pocket_towers_pass = Part.makeBox(41.0, towers_t, 30.0)
    pocket_towers_pass.translate(App.Vector(x_hinge - 10.25, towers_start_y, z_motor_rest))

    # B) Open-Rear Slide-In Motor Bay behind towers
    pocket_bay_wide = Part.makeBox(56.3, (h + 0.5) - (towers_start_y + towers_t), 30.0)
    pocket_bay_wide.translate(App.Vector(x_hinge - 17.8, towers_start_y + towers_t, z_motor_rest))

    # Top Lid Seating Rebate (1.4mm depth at Z in [25.8, 27.5mm])
    pocket_rebate = Part.makeBox(61.4, (h + 0.5) - bay_start_y, 2.0)
    pocket_rebate.translate(App.Vector(x_hinge - 20.9, bay_start_y, 25.8))

    # 4x Horizontal M3 Screw Clearance Holes (Ø3.4mm) passing cleanly through the 5.0mm solid towers along Y-axis
    screw_r = 1.7
    z_sc1 = pivot_z - 5.25 # 9.75mm
    z_sc2 = pivot_z + 5.25 # 20.25mm
    screw_holes = [
        Part.makeCylinder(screw_r, 8.0, App.Vector(x_hinge + 34.95, towers_start_y - 1.0, z_sc1), App.Vector(0, 1, 0)),
        Part.makeCylinder(screw_r, 8.0, App.Vector(x_hinge + 34.95, towers_start_y - 1.0, z_sc2), App.Vector(0, 1, 0)),
        Part.makeCylinder(screw_r, 8.0, App.Vector(x_hinge - 14.45, towers_start_y - 1.0, z_sc1), App.Vector(0, 1, 0)),
        Part.makeCylinder(screw_r, 8.0, App.Vector(x_hinge - 14.45, towers_start_y - 1.0, z_sc2), App.Vector(0, 1, 0)),
    ]

    # Direct internal motor wire conduit straight into L-shaped motor-bypass tunnel (clears P4 rear_lip at Y=h-6.0)
    import params as _pw_m
    wire_port_w = 12.0                      # Y in [h-24.0, h-12.0] -> 6.0mm clear of P4 rear_lip
    wire_port_h = 5.3                       # Z in [1.4, 6.7] -> full height of L-bypass 11.0x5.3mm bore
    pocket_wire_right = Part.makeBox(18.0, wire_port_w, wire_port_h)
    pocket_wire_right.translate(App.Vector(x_hinge + 35.0, (h - 18.0) - (wire_port_w / 2.0), _pw_m.AXLE_TUNNEL_Z0))
    wr_edges = [
        e for e in pocket_wire_right.Edges
        if abs(e.Length - 18.0) < 1e-3 and abs(e.tangentAt(0).x) > 0.99
    ]
    if len(wr_edges) == 4:
        pocket_wire_right = pocket_wire_right.makeFillet(1.0, wr_edges)

    # Side Snap Barb Catch Undercuts in Frame Sidewalls
    snap_y = h - 30.0
    chan_l = Part.makeBox(2.5, 10.0, 8.0)
    chan_l.translate(App.Vector(x_hinge - 17.4, snap_y, 18.0))
    undercut_l = Part.makeBox(3.5, 10.0, 4.0)
    undercut_l.translate(App.Vector(x_hinge - 20.5, snap_y, 18.0))
    catch_snap_left = chan_l.fuse(undercut_l).removeSplitter()

    chan_r = Part.makeBox(2.5, 10.0, 8.0)
    chan_r.translate(App.Vector(x_hinge + 38.0, snap_y, 18.0))
    undercut_r = Part.makeBox(3.5, 10.0, 4.0)
    undercut_r.translate(App.Vector(x_hinge + 40.0, snap_y, 18.0))
    catch_snap_right = chan_r.fuse(undercut_r).removeSplitter()

    cutters = [pocket_towers_pass, pocket_bay_wide, pocket_rebate, pocket_wire_right, catch_snap_left, catch_snap_right] + screw_holes
    # 2x Blind Rear Cover Alignment Holes in bay floor
    for px in [-6.0, 26.7]:
        cutters.append(Part.makeCylinder(2.25, 3.75, App.Vector(x_hinge + px, h - 4.0, 1.60)))
    for c in cutters:
        frame = frame.cut(c).removeSplitter()

    # Re-apply bottom trim to guarantee 100% planar base at Z=0.0mm
    frame = frame.cut(trim_bot_flat).removeSplitter()

    # 5. Silent-Flip TPU Landing Bumper Slots (1.5mm recessed cleanly inside uniform 8.0mm right wall)
    tpu_cutters = []
    tpu_w = 4.0
    tpu_l = 9.0
    tpu_h = TPU_BUMPER_DEPTH # 1.5mm
    for py in [rail_w / 2.0, h - (rail_w / 2.0)]:
        b = Part.makeBox(tpu_w, tpu_l, tpu_h + 0.1)
        b.translate(App.Vector(w - (wall_t / 2.0) - (tpu_w / 2.0), py - (tpu_l / 2.0), t - tpu_h))
        tpu_cutters.append(b)

    frame = frame.cut(Part.makeCompound(tpu_cutters)).removeSplitter()

    # 6. Smooth rounded outer vertical corner fillets (R=3.0mm on all 4 outer square corners)
    corner_trims = []
    for cx, cy, bx, by in [
        (w - 3.0, 3.0,     w - 3.0, 0.0),
        (w - 3.0, h - 3.0, w - 3.0, h - 3.0),
        (3.0,     3.0,     0.0,     0.0),
        (3.0,     h - 3.0, 0.0,     h - 3.0),
    ]:
        cb = Part.makeBox(3.0, 3.0, t_servo + 2.0)
        cb.translate(App.Vector(bx, by, -1.0))
        cc = Part.makeCylinder(3.0, t_servo + 2.0, App.Vector(cx, cy, -1.0))
        corner_trims.append(cb.cut(cc))

    # 6b. Closed rectangular slide stations for twin-pin telescoping P8 fold hinge (all 4 walls at midpoints)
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
        # Left wall boss stays unfilleted so it merges dead-flat with the X=0..15mm axle-side tunnel wall
        Part.makeBox(_sd, _slw, low_wall_h).translate(App.Vector(0.0, _yc - _slw / 2.0, 0.0)),
        _rounded_boss(w - _sd, _yc - _slw / 2.0, _sd, _slw, low_wall_h),
        _rounded_boss(_xc - _slw / 2.0, 0.0, _slw, _sd, low_wall_h),
        _rounded_boss(_xc - _slw / 2.0, h - _sd, _slw, _sd, low_wall_h),
    ]
    frame = frame.fuse(_boss_list).removeSplitter()
    # Left wall: 15.0mm sleeve tunnel + wider under-axle pocket (X=15..36mm) so snap hooks catch behind X=15.0mm
    # Plus symmetric FULL-IN detent notches (1.0mm deep inside ±Y sleeve walls at d=12.3mm -> 1.5mm latched gap)
    _det_d = (8.10 / 2.0 - _p.FOLD_HINGE_LATCH_GAP / 2.0) + _p.FOLD_HINGE_DETENT_X  # 12.30mm from outer face
    _det_w = _p.FOLD_HINGE_DETENT_W  # 3.40mm along sliding axis
    _det_sw = _sw + (2.0 * _p.FOLD_HINGE_DETENT_D)  # 32.00mm across both sleeve walls
    _dovetail_cuts = [
        Part.makeBox(_sd + 0.2, _sw, _sh).translate(App.Vector(-0.1, _yc - _sw / 2.0, _z0)),
        Part.makeBox(21.0, _sw + 8.0, _sh).translate(App.Vector(_sd, _yc - (_sw + 8.0) / 2.0, _z0)),
        Part.makeBox(_sd + 2.0, _sw, _sh).translate(App.Vector(w - _sd - 1.9, _yc - _sw / 2.0, _z0)),
        Part.makeBox(_sw, _sd + 2.0, _sh).translate(App.Vector(_xc - _sw / 2.0, -0.1, _z0)),
        Part.makeBox(_sw, _sd + 2.0, _sh).translate(App.Vector(_xc - _sw / 2.0, h - _sd - 1.9, _z0)),
        # FULL-IN detent notches (all 4 walls at d = 12.30mm from outer face)
        Part.makeBox(_det_w, _det_sw, _sh).translate(App.Vector(_det_d - _det_w / 2.0, _yc - _det_sw / 2.0, _z0)),
        Part.makeBox(_det_w, _det_sw, _sh).translate(App.Vector(w - _det_d - _det_w / 2.0, _yc - _det_sw / 2.0, _z0)),
        Part.makeBox(_det_sw, _det_w, _sh).translate(App.Vector(_xc - _det_sw / 2.0, _det_d - _det_w / 2.0, _z0)),
        Part.makeBox(_det_sw, _det_w, _sh).translate(App.Vector(_xc - _det_sw / 2.0, h - _det_d - _det_w / 2.0, _z0)),
    ]

    # 7. Bore Entry Chamfers (0.8mm x 45°) — keep symmetrical straight vertical pedestals untouched!
    chamfer_cutters = []

    # Bottom Knuckle Bore Entry Chamfer (0.8mm x 45°)
    cone_bot_bore = Part.makeCone(bore_r + 0.8, bore_r, 0.85, App.Vector(x_hinge, -0.05, pivot_z), App.Vector(0, 1, 0))
    chamfer_cutters.append(cone_bot_bore)

    # Top Knuckle Output Bore Entry Chamfer (0.8mm x 45°)
    cone_top_bore = Part.makeCone(bore_r + 0.85, bore_r - 0.05, 0.90, App.Vector(x_hinge, k_top_start_y - 0.05, pivot_z), App.Vector(0, 1, 0))
    chamfer_cutters.append(cone_top_bore)

    for cutter in corner_trims + chamfer_cutters + _dovetail_cuts:
        frame = frame.cut(cutter).removeSplitter()

    # 7b. Split mid-span axle saddle support (Option 3: low-friction anti-sag cradle clear of P8 left pocket)
    _saddle_w = 16.0
    _p8_half = (_sw + 8.0) / 2.0 + 3.0  # clear of wider under-axle P8 snap pocket
    _sad_z_top = sweep_z_min - 0.05     # 8.55mm — strictly clears 180° blade sweep (8.60mm)
    _sad_gaps = [(knuckle_len, _yc - _p8_half)]
    if k_top_start_y - (_yc + _p8_half) >= _saddle_w + 16.0:
        _sad_gaps.append((_yc + _p8_half, k_top_start_y))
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

    # Re-apply bottom trim to ensure 100% planar base at Z=0.0mm
    frame = frame.cut(trim_bot_flat).removeSplitter()

    # 8. Flush Wall-Top Push-Through Wire Tunnel (Z=8.1..16.0mm, above P8 hinges, skips axle wall X=0)
    #    8.0mm flush width, 5.2x6.5mm self-supporting peaked-roof bore (fits 3+ MG996R extended wire sets),
    #    continuous through right corners, with symmetric transfer/access openings on every tunneled wall.
    import params as _pw
    _tw_w   = _pw.WIRE_TUNNEL_WIDTH    # 8.0mm
    _tw_t   = _pw.WIRE_TUNNEL_WALL     # 1.4mm
    _tw_bw  = _pw.WIRE_TUNNEL_BORE_W   # 5.2mm
    _tw_bh  = _pw.WIRE_TUNNEL_BORE_H   # 6.5mm
    _tw_z0  = _pw.WIRE_TUNNEL_Z0       # 8.1mm
    _tw_z1  = _pw.WIRE_TUNNEL_TOP_Z    # 16.0mm
    _tp_w   = _pw.WIRE_TUNNEL_PORT_W   # 12.0mm
    _tp_h   = _pw.WIRE_TUNNEL_PORT_H   # 5.0mm
    _tw_h   = _tw_z1 - _tw_z0          # 7.9mm rail height

    # Raise outer wall segments (Front, Right, Back — skipping X=0 axle wall) to Z=16.0mm
    _x_front_start = x_hinge + knuckle_r  # Clears bottom knuckle & X=0 180° fold wall
    _x_back_start  = x_hinge + 48.0       # Right next to motor bay / pocket_wire_right (72.0mm)
    _rail_front = Part.makeBox((w - rail_w) - _x_front_start, _tw_w, _tw_h, App.Vector(_x_front_start, 0.0, _tw_z0))
    _rail_right = Part.makeBox(_tw_w, h - 2.0 * rail_w, _tw_h, App.Vector(w - _tw_w, rail_w, _tw_z0))
    _rail_back  = Part.makeBox((w - rail_w) - _x_back_start, _tw_w, _tw_h, App.Vector(_x_back_start, h - _tw_w, _tw_z0))
    frame = frame.fuse([_rail_front, _rail_right, _rail_back]).removeSplitter()

    def _peaked_bore_x(x0, x1, y_center):
        """Self-supporting 45° peaked-roof tunnel bore running along X (zero internal supports)."""
        hb = _tw_bw / 2.0
        z_bot = _tw_z0
        z_top = z_bot + _tw_bh           # 14.6mm
        peak_h = hb - 0.8                # 1.8mm rise -> 1.6mm flat top bridge
        z_sh = z_top - peak_h            # 12.8mm shoulder
        pts = [
            App.Vector(x0, y_center - hb, z_bot),
            App.Vector(x0, y_center + hb, z_bot),
            App.Vector(x0, y_center + hb, z_sh),
            App.Vector(x0, y_center + 0.8, z_top),
            App.Vector(x0, y_center - 0.8, z_top),
            App.Vector(x0, y_center - hb, z_sh),
            App.Vector(x0, y_center - hb, z_bot),
        ]
        return Part.Face(Part.makePolygon(pts)).extrude(App.Vector(x1 - x0, 0.0, 0.0))

    def _peaked_bore_y(y0, y1, x_center):
        """Self-supporting 45° peaked-roof tunnel bore running along Y (zero internal supports)."""
        hb = _tw_bw / 2.0
        z_bot = _tw_z0
        z_top = z_bot + _tw_bh           # 14.6mm
        peak_h = hb - 0.8
        z_sh = z_top - peak_h
        pts = [
            App.Vector(x_center - hb, y0, z_bot),
            App.Vector(x_center + hb, y0, z_bot),
            App.Vector(x_center + hb, y0, z_sh),
            App.Vector(x_center + 0.8, y0, z_top),
            App.Vector(x_center - 0.8, y0, z_top),
            App.Vector(x_center - hb, y0, z_sh),
            App.Vector(x_center - hb, y0, z_bot),
        ]
        return Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0.0, y1 - y0, 0.0))

    _yr_f = _tw_w / 2.0         # 4.0mm
    _yr_b = h - (_tw_w / 2.0)   # h - 4.0mm
    _xr_r = w - (_tw_w / 2.0)   # w - 4.0mm
    _tw_cuts = [
        # Continuous bores turning 90° right through the two right corner pillars (below Z=17.9mm TPU slots)
        _peaked_bore_x(_x_front_start - 0.5, _xr_r + _tw_bw / 2.0, _yr_f),
        _peaked_bore_y(_yr_f - _tw_bw / 2.0, _yr_b + _tw_bw / 2.0, _xr_r),
        _peaked_bore_x(_x_back_start - 0.5,  _xr_r + _tw_bw / 2.0, _yr_b),
    ]

    # Universal ±24.0mm low P8-flanking ports (8.0x5.3mm, Z=1.4..6.7mm, 42.4mm²) + internal drop chutes
    # from the Z=8.1..16.9mm tunnel bore on all 3 non-axle walls (matches X=0 Port A/B & P7).
    _lz0 = _pw.AXLE_TUNNEL_Z0  # 1.4mm (flush with X=0 & L-bypass tunnel floor)
    _lh  = _pw.AXLE_TUNNEL_Z1 - _pw.AXLE_TUNNEL_Z0  # 5.3mm
    for _sign in (-1.0, 1.0):
        _py = (h / 2.0) + (_sign * 24.0)
        _px = (w / 2.0) + (_sign * 24.0)
        # Right wall (X = w)
        _tw_cuts.append(Part.makeBox(_tw_w + 1.0, 8.0, _lh, App.Vector(w - _tw_w - 0.5, _py - 4.0, _lz0)))
        _tw_cuts.append(Part.makeBox(_tw_bw, 8.0, 9.2, App.Vector(_xr_r - _tw_bw / 2.0, _py - 4.0, _lz0)))
        # Front wall (Y = 0)
        _tw_cuts.append(Part.makeBox(8.0, _tw_w + 1.0, _lh, App.Vector(_px - 4.0, -0.5, _lz0)))
        _tw_cuts.append(Part.makeBox(8.0, _tw_bw, 9.2, App.Vector(_px - 4.0, _yr_f - _tw_bw / 2.0, _lz0)))
        # Back wall (Y = h) — skips motor bay zone on 180mm bed if needed
        if _px - 4.0 >= _x_back_start:
            _tw_cuts.append(Part.makeBox(8.0, _tw_w + 1.0, _lh, App.Vector(_px - 4.0, h - _tw_w - 0.5, _lz0)))
            _tw_cuts.append(Part.makeBox(8.0, _tw_bw, 9.2, App.Vector(_px - 4.0, _yr_b - _tw_bw / 2.0, _lz0)))

    frame = frame.cut(Part.makeCompound(_tw_cuts)).removeSplitter()

    # 8b. Axle-Side (X=0) Low Flush Wire Tunnel (Z=0..8.1mm, X=0..15.0mm aligned with P8 boss)
    #     Broad 11.0x5.3mm bore with 45° upper chamfers (support-free), stopping cleanly at knuckles & P8 boss.
    _ad   = _pw.AXLE_TUNNEL_DEPTH  # 15.0mm (flush with P8 boss)
    _aw   = _pw.AXLE_TUNNEL_WALL   # 2.0mm
    _az0  = _pw.AXLE_TUNNEL_Z0     # 1.4mm
    _az1  = _pw.AXLE_TUNNEL_Z1     # 6.7mm
    _ax0  = _aw                    # 2.0mm
    _ax1  = _ad - _aw              # 13.0mm
    _p8_y0 = _yc - (_slw / 2.0)
    _p8_y1 = _yc + (_slw / 2.0)
    _ax_segs = [(knuckle_len, _p8_y0)]
    if k_top_start_y - _p8_y1 >= 16.0:
        _ax_segs.append((_p8_y1, k_top_start_y))

    _ax_blocks = [Part.makeBox(_ad, _y1 - _y0, low_wall_h, App.Vector(0.0, _y0, 0.0)) for _y0, _y1 in _ax_segs]
    frame = frame.fuse(_ax_blocks).removeSplitter()

    def _axle_bore_y(y0, y1):
        ch = 1.6  # 45° upper corner relief -> compact flat bridge, zero supports
        pts = [
            App.Vector(_ax0, y0, _az0),
            App.Vector(_ax1, y0, _az0),
            App.Vector(_ax1, y0, _az1 - ch),
            App.Vector(_ax1 - ch, y0, _az1),
            App.Vector(_ax0 + ch, y0, _az1),
            App.Vector(_ax0, y0, _az1 - ch),
            App.Vector(_ax0, y0, _az0),
        ]
        return Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0.0, y1 - y0, 0.0))

    _ax_cuts = []
    for _y0, _y1 in _ax_segs:
        _ax_cuts.append(_axle_bore_y(_y0 - 0.5, _y1 + 0.5))  # Open ends at knuckle & P8 seam edge
    # Continuous under-knuckle corner ducts (11.5x4.8mm, Z=1.4..6.2mm, ~55.2mm²; 1.95mm solid below bore Z>=8.15mm)
    _uk_z0, _uk_z1 = 1.4, 6.2
    _uk_h = _uk_z1 - _uk_z0
    # Bottom-Left corner duct + vertical ramp into Front wall tunnel + inner-only transition window
    _ax_cuts.append(Part.makeBox(_ax1 - _ax0, 15.5 - 1.5, _uk_h, App.Vector(_ax0, 1.5, _uk_z0)))
    _ax_cuts.append(Part.makeBox((_x_front_start + 8.0) - _ax0, 11.5, _uk_h, App.Vector(_ax0, 1.5, _uk_z0)))
    _ax_cuts.append(Part.makeBox(7.6, _tw_bw, 10.6, App.Vector(_x_front_start, _yr_f - _tw_bw / 2.0, _uk_z0)))
    _ax_cuts.append(Part.makeBox(6.0, 4.0, 4.8, App.Vector(_x_front_start + 0.5, _tw_w - 2.5, 1.6)))
    # Top-Left L-shaped motor-bypass tunnel (reuses empty apron in front of & right of module_base_floor)
    # Matches X=0 axle-side low tunnel cross-section: 15.0mm wide (11.0x5.3mm bore, ~55mm²).
    if k_top_start_y - _p8_y1 >= 16.0:
        _mb_w = _ad                                 # 15.0mm (matches AXLE_TUNNEL_DEPTH)
        _mb_t = _aw                                 # 2.0mm walls -> 11.0mm bore width
        _mb_y0 = k_top_start_y - _mb_w              # 154.0mm @ 256mm bed
        _mb_x1 = _x_back_start + _mb_w              # 87.0mm
        _mb_leg_f = Part.makeBox(_mb_x1, _mb_w, low_wall_h, App.Vector(0.0, _mb_y0, 0.0))
        _mb_leg_r = Part.makeBox(_mb_w, h - _mb_y0, low_wall_h, App.Vector(_x_back_start, _mb_y0, 0.0))
        frame = frame.fuse([_mb_leg_f, _mb_leg_r]).removeSplitter()

        # Connect Top-Left axle tunnel cleanly into horizontal bypass leg
        _ax_cuts.append(_axle_bore_y(_p8_y1 - 0.5, _mb_y0 + _mb_t + 7.5))
        # Horizontal bore in front of module_base_floor (X=2..81, Y=160..167, Z=1.4..6.7 w/ 45° top chamfers)
        _ch = 1.4
        _f_y0, _f_y1 = _mb_y0 + _mb_t, k_top_start_y - _mb_t
        _f_pts = [
            App.Vector(_ax0, _f_y0, _az0),
            App.Vector(_ax0, _f_y1, _az0),
            App.Vector(_ax0, _f_y1, _az1 - _ch),
            App.Vector(_ax0, _f_y1 - _ch, _az1),
            App.Vector(_ax0, _f_y0 + _ch, _az1),
            App.Vector(_ax0, _f_y0, _az1 - _ch),
            App.Vector(_ax0, _f_y0, _az0),
        ]
        _ax_cuts.append(Part.Face(Part.makePolygon(_f_pts)).extrude(App.Vector((_mb_x1 - _mb_t) - _ax0, 0.0, 0.0)))
        # Vertical bore along right side of motor bay (X=74..81, Y=160..h-1.4, Z=1.4..6.7 w/ 45° top chamfers)
        _r_x0, _r_x1 = _x_back_start + _mb_t, _mb_x1 - _mb_t
        _r_pts = [
            App.Vector(_r_x0, _f_y0, _az0),
            App.Vector(_r_x1, _f_y0, _az0),
            App.Vector(_r_x1, _f_y0, _az1 - _ch),
            App.Vector(_r_x1 - _ch, _f_y0, _az1),
            App.Vector(_r_x0 + _ch, _f_y0, _az1),
            App.Vector(_r_x0, _f_y0, _az1 - _ch),
            App.Vector(_r_x0, _f_y0, _az0),
        ]
        _ax_cuts.append(Part.Face(Part.makePolygon(_r_pts)).extrude(App.Vector(0.0, (h - _tw_t) - _f_y0, 0.0)))
        # Vertical ramp shaft straight up into Back wall tunnel (Z=1.4..12.5mm)
        _ax_cuts.append(Part.makeBox(_r_x1 - _r_x0, _tw_bw, 11.1, App.Vector(_r_x0, _yr_b - _tw_bw / 2.0, _az0)))
        # Inner corner access window at the 90° bend (7.0x4.6mm) for effortless wire pulling
        _ax_cuts.append(Part.makeBox(_mb_t + 1.5, _f_y1 - _f_y0, 4.6, App.Vector(_mb_x1 - _mb_t - 0.5, _f_y0, _az0 + 0.3)))
    # Port A & Port B (8.0x5.3mm, Z=1.4..6.7mm, 42.4mm²) flanking P8 boss at Y = _yc ± 24.0mm
    _ax_cuts.append(Part.makeBox(_ax0 + 2.0, 8.0, _lh, App.Vector(-0.5, _yc - 28.0, _az0)))
    if k_top_start_y - _p8_y1 >= 16.0:
        _ax_cuts.append(Part.makeBox(_ax0 + 2.0, 8.0, _lh, App.Vector(-0.5, _yc + 20.0, _az0)))
    frame = frame.cut(Part.makeCompound(_ax_cuts)).removeSplitter()

    # 9. Smooth 0.5mm top reveal chamfers on perimeter wall & pillar top edges
    try:
        top_edges = [
            e for e in frame.Edges
            if e.Length > 10.0
            and (
                (abs(e.BoundBox.ZMin - low_wall_h) < 0.05 and abs(e.BoundBox.ZMax - low_wall_h) < 0.05)
                or (abs(e.BoundBox.ZMin - t) < 0.05 and abs(e.BoundBox.ZMax - t) < 0.05)
                or (abs(e.BoundBox.ZMin - t_servo) < 0.05 and abs(e.BoundBox.ZMax - t_servo) < 0.05)
            )
        ]
        if top_edges:
            cand = frame.makeChamfer(0.5, top_edges)
            if cand.isValid() and len(cand.Solids) == 1:
                frame = cand.removeSplitter()
    except Exception:
        pass

    # 10. Elephant's Foot Relief Chamfer (0.4mm) along outer bottom bed edges
    try:
        import params as _p_ef
        base_edges = [
            e for e in frame.Edges
            if abs(e.BoundBox.ZMin) < 0.001 and abs(e.BoundBox.ZMax) < 0.001 and e.Length > 10.0
        ]
        if base_edges:
            cand = frame.makeChamfer(_p_ef.ELEPHANTS_FOOT_CHAMFER, base_edges)
            if cand.isValid() and len(cand.Solids) == 1:
                frame = cand.removeSplitter()
    except Exception:
        pass

    # Export STEP and STL (skip when imported by interactive GUI macro)
    if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
        stem = export_stem("motorized_frame")
        step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
        stl_path  = os.path.join(EXPORT_DIR, f"{stem}.stl")
        os.makedirs(EXPORT_DIR, exist_ok=True)
        frame.exportStep(step_path)
        frame.exportStl(stl_path)
        print(f"Exported to {step_path} and {stl_path}")
    return frame

def main():
    doc = App.newDocument("MotorizedFrame")
    shape = construct_motorized_frame()
    feature = doc.addObject("Part::Feature", "MotorizedFrame")
    feature.Shape = shape

main()
