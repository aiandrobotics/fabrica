"""
motorized_frame.py — Motorized Outer Frame Chassis with Solid Mounting Towers, Inner Enclosure Wall, and Rear Slide-in Servo Bay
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
    DOVETAIL_NECK_WIDTH,
    DOVETAIL_FLARE_WIDTH,
    DOVETAIL_DEPTH,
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
    Constructs the 4-sided outer perimeter chassis for the Active Motorized Module.
    Features:
      1. Complete continuous inner enclosure wall sealing the motor compartment from the central cavity.
      2. Solid front mounting towers with 4x M3 through-holes spaced per MG996R motor specs.
      3. Open rear slide-in slot allowing the horizontal MG996R servo to slide directly into place.
      4. 100% Flat Base Plane at Z=0.0mm matching the follower frame base.
      5. Hinge pivot axis at PIVOT_Z = 15.0mm identically matching all follower modules.
    """
    import params
    w = params.PANEL_WIDTH
    h = params.PANEL_HEIGHT
    t = params.BASE_PANEL_THICKNESS - params.PADDLE_THICKNESS  # 26.0mm landing deck so 2.0mm blade top is flush at 28.0mm
    rail_w = 15.0
    bottom_thick = 3.0
    pivot_z = PIVOT_Z        # 15.0mm

    knuckle_r = (DRIVE_SHAFT_DIAMETER / 2.0) + 3.0  # 9.4mm radius
    knuckle_len = 15.0
    # MG996R Motor Module Fixed Hardware Zone (anchored at top edge Y = h):
    # Total motor module length = 77.0mm (knuckle shifted -7mm for >=5mm adapter clearance with +2mm thicker flange)
    k_top_start_y = h - 77.0
    k_top_len = 15.0  # Knuckle barrel spans Y in [h - 77.0, h - 62.0]
    # 1. Base 4-Wall Perimeter Frame
    outer_box = Part.makeBox(w, h, t)
    shaft_r = DRIVE_SHAFT_DIAMETER / 2.0  # 6.4mm
    sweep_z_min = pivot_z - shaft_r       # 8.60mm (clears top-mounted blade at 180° fold in X < 0)

    # Bottom 360° Knuckle Barrel (Y in [0, 15mm])
    k_bot = Part.makeCylinder(knuckle_r, knuckle_len, App.Vector(0, 0, pivot_z), App.Vector(0, 1, 0))
    # Top Knuckle Barrel at Y in [h - 70.0, h - 55.0mm] (surrounding servo adapter journal)
    k_top = Part.makeCylinder(knuckle_r, k_top_len, App.Vector(0, k_top_start_y, pivot_z), App.Vector(0, 1, 0))
    # Middle Semi-Circular Support Cradle Wall between knuckles (strictly below Z = 12.60mm in X < 0)
    cradle_outer = Part.makeCylinder(knuckle_r, k_top_start_y - knuckle_len, App.Vector(0, knuckle_len, pivot_z), App.Vector(0, 1, 0))
    cradle_trim_top = Part.makeBox(knuckle_r * 4.0, h, knuckle_r * 2.0)
    cradle_trim_top.translate(App.Vector(-knuckle_r * 2.0, 0, sweep_z_min))
    cradle_support = cradle_outer.cut(cradle_trim_top)

    bore_r = (DRIVE_SHAFT_DIAMETER / 2.0) + BEARING_ROTATING_CLEARANCE # 6.85mm

    # FULL-LENGTH HINGE PEDESTAL under bottom knuckle & cradle from Y=0 to Y=k_top_start_y (X in [-knuckle_r, 0], Z in [0, pivot_z])
    hinge_pedestal = Part.makeBox(knuckle_r, k_top_start_y, pivot_z)
    hinge_pedestal.translate(App.Vector(-knuckle_r, 0, 0))

    # Continuous Solid Base Plate under entire motor zone and knuckle (X in [-24.0, 48.0mm], Y in [145.0, 220.0mm], Z in [0.0, 3.0mm])
    module_base_floor = Part.makeBox(72.0, h - k_top_start_y, bottom_thick)
    module_base_floor.translate(App.Vector(-24.0, k_top_start_y, 0.0))

    # Knuckle Solid Vertical Pedestal (X in [-knuckle_r, knuckle_r], Y in [150.0, 165.0mm], Z in [0.0, 15.0mm]) anchoring knuckle to base floor
    knuckle_pedestal = Part.makeBox(knuckle_r * 2.0, 15.0, pivot_z)
    knuckle_pedestal.translate(App.Vector(-knuckle_r, k_top_start_y, 0.0))

    # Solid Housing Perimeter at Y in [h - 46.8, h] (height Z=0.0 to 28.0mm, flush with v2 flat tabletop)
    t_servo = params.BASE_PANEL_THICKNESS
    towers_start_y = h - 46.8
    bay_start_y = towers_start_y
    bay_len = h - bay_start_y # 46.8mm
    housing_box = Part.makeBox(72.0, bay_len, t_servo)
    housing_box.translate(App.Vector(-24.0, bay_start_y, 0.0))

    frame = outer_box.fuse([k_bot, k_top, cradle_support, hinge_pedestal, module_base_floor, knuckle_pedestal, housing_box]).removeSplitter()

    # 2. Main Open Cavity, Bores, and Cradle Trough

    # Semi-Circular Cradle Trough between knuckles (supports half-cylinder axle from below)
    cradle_trough = Part.makeCylinder(bore_r, k_top_start_y - knuckle_len + 0.1, App.Vector(0, knuckle_len - 0.1, pivot_z), App.Vector(0, 1, 0))

    # Unified L-Shaped Main Cavity with Slimmed 8.0mm Rails (15.0mm reinforced bosses at the 3 dovetail midpoints)
    thin_rail = 8.0
    boss_half_w = 22.0
    cx_mid = w / 2.0
    cy_mid = h / 2.0
    cav_pts = [
        App.Vector(0, rail_w, 0),
        App.Vector(rail_w, rail_w, 0),
        App.Vector(rail_w, thin_rail, 0),
        App.Vector(cx_mid - boss_half_w, thin_rail, 0),
        App.Vector(cx_mid - boss_half_w, rail_w, 0),
        App.Vector(cx_mid + boss_half_w, rail_w, 0),
        App.Vector(cx_mid + boss_half_w, thin_rail, 0),
        App.Vector(w - thin_rail, thin_rail, 0),
        App.Vector(w - thin_rail, cy_mid - boss_half_w, 0),
        App.Vector(w - rail_w, cy_mid - boss_half_w, 0),
        App.Vector(w - rail_w, cy_mid + boss_half_w, 0),
        App.Vector(w - thin_rail, cy_mid + boss_half_w, 0),
        App.Vector(w - thin_rail, h - thin_rail, 0),
        App.Vector(cx_mid + boss_half_w, h - thin_rail, 0),
        App.Vector(cx_mid + boss_half_w, h - rail_w, 0),
        App.Vector(cx_mid - boss_half_w, h - rail_w, 0),
        App.Vector(cx_mid - boss_half_w, h - thin_rail, 0),
        App.Vector(48.0, h - thin_rail, 0),
        App.Vector(48.0, k_top_start_y, 0),
        App.Vector(0, k_top_start_y, 0),
        App.Vector(0, rail_w, 0),
    ]
    cav_wire = Part.makePolygon(cav_pts)
    cav_face = Part.Face(cav_wire)
    cav_main = cav_face.extrude(App.Vector(0, 0, t + 2.0))
    cav_main.translate(App.Vector(0, 0, -1.0))
    try:
        c_edges = [
            e for e in cav_main.Edges
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001 and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.001
            and e.BoundBox.XMin > 0.5
        ]
        if c_edges:
            cav_main = cav_main.makeFillet(2.5, c_edges)
    except Exception:
        pass

    # Front-Right Screw Access Pocket (flush with X = 48.0mm inner motor wall and knuckle_r = 9.5mm, spanning Y in [150.0, 173.2mm])
    cut_screw_access_right = Part.makeBox(48.0 - knuckle_r, towers_start_y - k_top_start_y, 30.0)
    cut_screw_access_right.translate(App.Vector(knuckle_r, k_top_start_y, bottom_thick))

    # Front-Left Screw Access Pocket (X in [-24.5, -11.0mm], Y in [150.0, 173.2mm], Z in [3.0, 30.0mm])
    cut_screw_access_left = Part.makeBox(13.5, towers_start_y - k_top_start_y, 30.0)
    cut_screw_access_left.translate(App.Vector(-24.5, k_top_start_y, bottom_thick))

    # 180° Flap Folding Kinematic Relief: In the active flap span Y in [15.0, 150.0mm],
    # reduce outer pedestal wall for X <= 0 down to Z = 8.1mm (0.5mm clearance below top-mounted blade at 180°)
    hinge_180_relief = Part.makeBox(knuckle_r + 5.0, k_top_start_y - knuckle_len + 0.2, (pivot_z + 1.0) - (pivot_z - shaft_r - 0.5))
    hinge_180_relief.translate(App.Vector(-knuckle_r - 5.0, knuckle_len - 0.1, pivot_z - shaft_r - 0.5))

    for cav in [cav_main, cradle_trough, hinge_180_relief, cut_screw_access_right, cut_screw_access_left]:
        frame = frame.cut(cav).removeSplitter()

    # 3. Hinge Bearing Bores & Knuckle Bore
    bot_bore = Part.makeCylinder(bore_r, knuckle_len + 0.2, App.Vector(0, -0.1, pivot_z), App.Vector(0, 1, 0))
    # Top knuckle bore spanning Y in [149.9, 158.1mm] (SOLID 360 degree closed cylinder barrel):
    top_bore = Part.makeCylinder(bore_r, 8.2, App.Vector(0, k_top_start_y - 0.1, pivot_z), App.Vector(0, 1, 0))
    
    # Adapter & Horn Clearance Pocket at Y in [157.5, 173.2mm] (X in [-13.0, 13.0mm], Z in [3.0, 33.0mm])
    adapter_pocket = Part.makeBox(26.0, towers_start_y - (k_top_start_y + 7.5), 30.0)
    adapter_pocket.translate(App.Vector(-13.0, k_top_start_y + 7.5, bottom_thick))

    # 100% Planar bottom trim at Z=0.0mm across entire module footprint (eliminates any rocking/wobbling on tables)
    trim_bot_flat = Part.makeBox(w + 100.0, h + 100.0, 20.0)
    trim_bot_flat.translate(App.Vector(-50.0, -50.0, -20.0))

    for b in [bot_bore, top_bore, adapter_pocket, trim_bot_flat]:
        frame = frame.cut(b).removeSplitter()

    # 4. Top Drop-In Servo Bay Cavity with Solid Resting Base Floor at Z = 5.25mm (where motor body directly sits), Solid Closed Rear Wall (5.5mm thick at Y = 214.5 to 220.0mm), and Solid Front Towers:
    z_motor_rest = 5.25  # EXACT bottom plane of MG996R servo motor when spline is aligned at Z = 15.00mm
    towers_t = 5.0       # 5.0mm thick mounting tower posts

    # A) Body pass-through between towers at Y in [173.2, 178.2mm] (X in [-10.25, 30.75mm], Z in [5.25, 30.0mm], 0.25mm FDM clearance per side)
    # Leaves solid left tower post at X in [-18.0, -10.25mm] and solid right tower post at X in [30.75, 38.5mm]
    pocket_towers_pass = Part.makeBox(41.0, towers_t, 30.0)
    pocket_towers_pass.translate(App.Vector(-10.25, towers_start_y, z_motor_rest))

    # B) Open-Rear Slide-In Motor Bay behind towers at Y in [178.2, 220.5mm] (X in [-17.8, 38.5mm], width = 56.3mm)
    pocket_bay_wide = Part.makeBox(56.3, (h + 0.5) - (towers_start_y + towers_t), 30.0)
    pocket_bay_wide.translate(App.Vector(-17.8, towers_start_y + towers_t, z_motor_rest))

    # Top Lid Seating Rebate (2.2mm depth at Z in [25.8, 28.5mm], X in [-20.9, 40.5mm], Y in [173.2, 220.5mm], leaving 3.10mm solid outer wall on left)
    pocket_rebate = Part.makeBox(61.4, (h + 0.5) - bay_start_y, 2.7)
    pocket_rebate.translate(App.Vector(-20.9, bay_start_y, 25.8))

    # 4x Horizontal M3 Screw Clearance Holes (Ø3.4mm) passing cleanly through the 5.0mm solid towers along Y-axis:
    screw_r = 1.7
    z_sc1 = pivot_z - 5.25 # 9.75mm
    z_sc2 = pivot_z + 5.25 # 20.25mm
    screw_holes = [
        Part.makeCylinder(screw_r, 8.0, App.Vector(34.95, towers_start_y - 1.0, z_sc1), App.Vector(0, 1, 0)),
        Part.makeCylinder(screw_r, 8.0, App.Vector(34.95, towers_start_y - 1.0, z_sc2), App.Vector(0, 1, 0)),
        Part.makeCylinder(screw_r, 8.0, App.Vector(-14.45, towers_start_y - 1.0, z_sc1), App.Vector(0, 1, 0)),
        Part.makeCylinder(screw_r, 8.0, App.Vector(-14.45, towers_start_y - 1.0, z_sc2), App.Vector(0, 1, 0)),
    ]

    # External motor wire exit conduit through OUTER RIGHT WALL of motor bay (X in [38.5, 48.0mm])
    # matching MG996R cable grommet & 3-pin Dupont connector (left wall closed)
    wire_port_w = 10.0
    wire_port_h = 8.6
    pocket_wire_right = Part.makeBox(14.0, wire_port_w, wire_port_h)
    pocket_wire_right.translate(App.Vector(35.0, (h - 14.5) - (wire_port_w / 2.0), pivot_z - (wire_port_h / 2.0)))
    wr_edges = [
        e for e in pocket_wire_right.Edges
        if abs(e.Length - 14.0) < 1e-3 and abs(e.tangentAt(0).x) > 0.99
    ]
    if len(wr_edges) == 4:
        pocket_wire_right = pocket_wire_right.makeFillet(1.5, wr_edges)

    # Side Snap Barb Catch Undercuts in Frame Sidewalls (Y in [h - 30.0, h - 20.0mm])
    snap_y = h - 30.0
    chan_l = Part.makeBox(2.5, 10.0, 8.0)
    chan_l.translate(App.Vector(-17.4, snap_y, 18.0))
    undercut_l = Part.makeBox(3.5, 10.0, 4.0)
    undercut_l.translate(App.Vector(-20.5, snap_y, 18.0))
    catch_snap_left = chan_l.fuse(undercut_l).removeSplitter()

    chan_r = Part.makeBox(2.5, 10.0, 8.0)
    chan_r.translate(App.Vector(38.0, snap_y, 18.0))
    undercut_r = Part.makeBox(3.5, 10.0, 4.0)
    undercut_r.translate(App.Vector(40.0, snap_y, 18.0))
    catch_snap_right = chan_r.fuse(undercut_r).removeSplitter()

    cutters = [pocket_towers_pass, pocket_bay_wide, pocket_rebate, pocket_wire_right, catch_snap_left, catch_snap_right] + screw_holes
    # 2x Blind Rear Cover Alignment Holes in bay floor (Ø4.5mm at Y=h - 4.0mm, leaving 1.75mm solid rear wall)
    for px in [-6.0, 26.7]:
        cutters.append(Part.makeCylinder(2.25, 3.75, App.Vector(px, h - 4.0, 1.60)))
    for c in cutters:
        frame = frame.cut(c).removeSplitter()

    # Re-apply bottom trim to guarantee 100% planar base at Z=0.0mm
    frame = frame.cut(trim_bot_flat).removeSplitter()

    # 5. Female Open-Top True Sliding Dovetail Joiner Sockets on Outer Rails (Front Y=0, Right X=W) matching Follower Frame
    dt_neck_w = DOVETAIL_NECK_WIDTH
    dt_flare_w = DOVETAIL_FLARE_WIDTH
    dt_depth = DOVETAIL_DEPTH
    dt_cut_h = t - bottom_thick + 0.5

    dt_pts = [
        App.Vector(-dt_neck_w / 2.0, -0.1, 0),
        App.Vector(dt_neck_w / 2.0, -0.1, 0),
        App.Vector(dt_flare_w / 2.0, dt_depth, 0),
        App.Vector(-dt_flare_w / 2.0, dt_depth, 0),
        App.Vector(-dt_neck_w / 2.0, -0.1, 0),
    ]
    dt_poly = Part.makePolygon(dt_pts)
    dt_face = Part.Face(dt_poly)
    dt_cutter = dt_face.extrude(App.Vector(0, 0, dt_cut_h))
    dt_cutter.translate(App.Vector(0, 0, bottom_thick))

    # Master bottom push-out finger access hole (Ø6.0mm through bottom floor)
    push_hole = Part.makeCylinder(3.0, bottom_thick + 1.0, App.Vector(0, dt_depth * 0.6, -0.5))

    # High-Capacity Wire Pass-Through Conduit (through back wall of dovetail directly into frame wiring cavity)
    wire_hole_w = 8.0
    wire_hole_h = 8.6
    wire_hole_d = rail_w + 2.0
    wire_conduit = Part.makeBox(wire_hole_w, wire_hole_d, wire_hole_h)
    wire_conduit.translate(App.Vector(-wire_hole_w / 2.0, 0.0, 9.0 - (wire_hole_h / 2.0)))
    try:
        w_edges = [
            e for e in wire_conduit.Edges
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001 and abs(e.BoundBox.ZMin - e.BoundBox.ZMax) < 0.001
        ]
        if w_edges:
            wire_conduit = wire_conduit.makeFillet(1.0, w_edges)
    except Exception:
        pass

    dt_cutter_complete = dt_cutter.fuse([push_hole, wire_conduit]).removeSplitter()

    # Front Wall (Y=0) -> cuts into +Y
    c_front = dt_cutter_complete.copy()
    c_front.translate(App.Vector(w / 2.0, 0, 0))

    # Back Wall (Y=H) -> cuts into -Y (53mm clear of servo housing at X <= 48mm; enables 3x4 & multi-row grids)
    c_back = dt_cutter_complete.copy()
    c_back.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 180)
    c_back.translate(App.Vector(w / 2.0, h, 0))

    # Right Wall (X=W) -> cuts into -X
    c_right = dt_cutter_complete.copy()
    c_right.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 90)
    c_right.translate(App.Vector(w, h / 2.0, 0))

    for dt in [c_front, c_back, c_right]:
        frame = frame.cut(dt).removeSplitter()

    # 6. Silent-Flip TPU Landing Bumper Slots (1.5mm recessed, centered on 8.0mm slimmed landing rail)
    tpu_cutters = []
    tpu_w = 5.0
    tpu_l = 14.0
    tpu_h = TPU_BUMPER_DEPTH # 1.5mm
    for py in [h * 0.25, h * 0.75]:
        b = Part.makeBox(tpu_w, tpu_l, tpu_h + 0.1)
        b.translate(App.Vector(w - (thin_rail / 2.0) - (tpu_w / 2.0), py - (tpu_l / 2.0), t - tpu_h))
        tpu_cutters.append(b)

    frame = frame.cut(Part.makeCompound(tpu_cutters)).removeSplitter()

    # 8. Smooth rounded outer vertical corner fillets (R=3.0mm on outer corners)
    corner_box1 = Part.makeBox(3.0, 3.0, t + 2.0)
    corner_box1.translate(App.Vector(w - 3.0, 0.0, -1.0))
    corner_cyl1 = Part.makeCylinder(3.0, t + 2.0, App.Vector(w - 3.0, 3.0, -1.0))
    corner_trim1 = corner_box1.cut(corner_cyl1)

    corner_box2 = Part.makeBox(3.0, 3.0, t + 2.0)
    corner_box2.translate(App.Vector(w - 3.0, h - 3.0, -1.0))
    corner_cyl2 = Part.makeCylinder(3.0, t + 2.0, App.Vector(w - 3.0, h - 3.0, -1.0))
    corner_trim2 = corner_box2.cut(corner_cyl2)

    # Motor bay outer corner fillet (X = -24.0, Y = 150.0)
    corner_box3 = Part.makeBox(3.0, 3.0, t + 2.0)
    corner_box3.translate(App.Vector(-24.0, k_top_start_y, -1.0))
    corner_cyl3 = Part.makeCylinder(3.0, t + 2.0, App.Vector(-21.0, k_top_start_y + 3.0, -1.0))
    corner_trim3 = corner_box3.cut(corner_cyl3)

    # 9. Outer Knuckle Circular Rim & Bore Entry Chamfers (CYLINDER-BOUNDED: strictly r <= knuckle_r)
    chamfer_cutters = []
    c_rim = 1.0  # 1.0mm 45° outer rim chamfer

    # Bottom Knuckle (Y = 0) Outer Rim Chamfer (strictly bounded by cylinder of radius knuckle_r)
    cyl_bot_bound = Part.makeCylinder(knuckle_r + 0.1, c_rim + 0.05, App.Vector(0, -0.05, pivot_z), App.Vector(0, 1, 0))
    cone_bot_keep = Part.makeCone(knuckle_r - c_rim, knuckle_r, c_rim + 0.05, App.Vector(0, -0.05, pivot_z), App.Vector(0, 1, 0))
    chamfer_cutters.append(cyl_bot_bound.cut(cone_bot_keep))

    # Bottom Knuckle Bore Entry Chamfer (0.8mm x 45°)
    cone_bot_bore = Part.makeCone(bore_r + 0.8, bore_r, 0.85, App.Vector(0, -0.05, pivot_z), App.Vector(0, 1, 0))
    chamfer_cutters.append(cone_bot_bore)

    # Top Knuckle (Y = 143.0mm) Output Bore Entry Chamfer (0.8mm x 45°, strictly crosses bore wall to avoid OCC sliver)
    cone_top_bore = Part.makeCone(bore_r + 0.85, bore_r - 0.05, 0.90, App.Vector(0, k_top_start_y - 0.05, pivot_z), App.Vector(0, 1, 0))
    chamfer_cutters.append(cone_top_bore)

    for cutter in [corner_trim1, corner_trim2, corner_trim3] + chamfer_cutters:
        frame = frame.cut(cutter).removeSplitter()

    # Re-apply bottom trim to ensure 100% planar base at Z=0.0mm (bores already cleanly cut above;
    # re-cutting top_bore after cone_top_bore creates a stray OCC solid inside the bore)
    frame = frame.cut(trim_bot_flat).removeSplitter()

    # Export STEP and STL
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
