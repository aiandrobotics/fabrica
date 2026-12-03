"""
Fabrica Cloth Folding Robot - Interface Case (Unified 90 x 70 mm Single-Perfboard Enclosure)
Part of Phase 5: Interface Module & Electronics Enclosure.

Features:
1. Compact ergonomic rectangular enclosure chassis (140.0 x 120.0 x 45.0mm)
   - Sleek R=8.0mm filleted vertical corners removing all sharp boxy edges
   - 45.0mm chassis height provides >25mm of generous overhead space for wire routing and 16mm panel buttons
2. Unified Single 90 x 70 mm Perfboard Bay (Power Section + ESP32-S3-DevKitC-1 Left + PCA9685 Right):
   - 5.0mm-tall corner support standoffs + perimeter retention cradle (90.8 x 70.8mm inner pocket, 0.4mm/side FDM clearance)
   - Zero drilling required: any standard 90 x 70 mm perfboard drops flat into the cradle and is held by the cradle + closed lid
   - Optional M3 corner standoff pilot holes at 84.0 x 64.0mm pitch
3. Direct Wall Snap-Lock Retention Windows (Zero Internal Boss Clutter):
   - 4x Retention windows cut directly through the front and rear perimeter walls (2 on Front, 2 on Rear @ X=35, 105mm)
4. 16 Discrete Motor Wire Slots (1 Slot Per Servo Motor):
   - 16x vertical wire ports (4.0mm wide x 16.0mm high, extending from Z=8.0mm to Z=24.0mm)
   - Solid 2.0mm structural pillars between adjacent slots (6.0mm pitch) on the right half of rear wall
5. Integrated External Male Sliding Dovetail Key with Standard Wire Raceway on Left End (@ X = 25.0mm):
   - Flared male sliding dovetail key matching frame_joiner geometry (11.6mm neck -> 17.6mm flare, 12mm height)
   - High-capacity internal wire raceway conduit (6.8 x 8.6mm with 1.0mm fillets)
6. Ports & Thermal Management:
   - High-current XT30 / JST-VH rectangular power-in slot (14.0 x 8.5mm) on Left Wall (X=0)
   - Wide dual USB-C programming / debug port cutout (30.0 x 10.0mm) on Front Wall (Y=0) aligned to ESP32-S3-DevKitC-1 (left half of perfboard)
   - Passive convection cooling slots directly below the 90 x 70 mm perfboard
   - Continuous 100% flush top perimeter rim
"""

import os
import sys
import math

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import FreeCAD as App
import Part
import params

def make_rounded_box(w, d, h, r):
    """
    Constructs a solid rectangular box with 4 rounded vertical corners of radius r.
    Origin at (0, 0, 0).
    """
    p1 = App.Vector(r, 0, 0)
    p2 = App.Vector(w - r, 0, 0)
    p3 = App.Vector(w, r, 0)
    p4 = App.Vector(w, d - r, 0)
    p5 = App.Vector(w - r, d, 0)
    p6 = App.Vector(r, d, 0)
    p7 = App.Vector(0, d - r, 0)
    p8 = App.Vector(0, r, 0)
    
    edge_bottom = Part.makeLine(p1, p2)
    arc_br = Part.Edge(Part.Arc(p2, App.Vector(w - r * (1.0 - math.sin(math.pi / 4.0)), r * (1.0 - math.sin(math.pi / 4.0)), 0), p3))
    edge_right = Part.makeLine(p3, p4)
    arc_tr = Part.Edge(Part.Arc(p4, App.Vector(w - r * (1.0 - math.sin(math.pi / 4.0)), d - r * (1.0 - math.sin(math.pi / 4.0)), 0), p5))
    edge_top = Part.makeLine(p5, p6)
    arc_tl = Part.Edge(Part.Arc(p6, App.Vector(r * (1.0 - math.sin(math.pi / 4.0)), d - r * (1.0 - math.sin(math.pi / 4.0)), 0), p7))
    edge_left = Part.makeLine(p7, p8)
    arc_bl = Part.Edge(Part.Arc(p8, App.Vector(r * (1.0 - math.sin(math.pi / 4.0)), r * (1.0 - math.sin(math.pi / 4.0)), 0), p1))
    
    wire = Part.Wire([edge_bottom, arc_br, edge_right, arc_tr, edge_top, arc_tl, edge_left, arc_bl])
    face = Part.Face(wire)
    return face.extrude(App.Vector(0, 0, h))

def construct_interface_case():
    """
    Constructs the compact monolithic 3D printable electronics chassis
    with sleek R=8.0mm filleted vertical corners, integrated dovetail key, and internal wire raceway.
    """
    w = params.INTERFACE_PANEL_WIDTH  # 140.0mm compact width
    d = params.INTERFACE_PANEL_HEIGHT  # 120.0mm
    h = 45.0  # 45.0mm spacious height for wiring
    wall_t = params.WALL_THICKNESS  # 3.0mm
    floor_t = 3.0  # 3.0mm solid bottom floor
    corner_r = 8.0  # 8.0mm sleek corner fillet radius
    
    # 1. Main outer rounded rectangular solid:
    outer_box = make_rounded_box(w, d, h, corner_r)
    
    # 2. Hollow internal cavity:
    inner_r = max(1.0, corner_r - wall_t)  # 5.0mm inner corner radius
    inner_cavity = make_rounded_box(w - 2 * wall_t, d - 2 * wall_t, h - floor_t + 2.0, inner_r)
    inner_cavity.translate(App.Vector(wall_t, wall_t, floor_t))
    case_body = outer_box.cut(inner_cavity).removeSplitter()
    
    # 3. Internal Electronics Mounting (Unified 90 x 70 mm Single Perfboard Cradle & Corner Standoffs):
    pb_w = params.PERFBOARD_WIDTH   # 90.0mm
    pb_d = params.PERFBOARD_HEIGHT  # 70.0mm
    pb_cx = 70.0                    # Centered horizontally in 140mm chassis (X in [25, 115])
    pb_cy = 55.0                    # Y in [20, 90] -> 17mm front USB clearance, 27mm rear servo plug clearance
    pb_clear = 0.4                  # 0.4mm per-side FDM drop-in clearance
    standoff_h = 5.0                # 5.0mm underside clearance for solder joints & bus wires (board sits at Z = 8.0mm)
    cradle_lip_h = 3.5              # 3.5mm perimeter retention lip above board bottom (Z = 8.0 to 11.5mm)
    cradle_wall = 2.0               # 2.0mm thick corner guide walls

    # 4 Corner Cylindrical Standoff Bosses (84.0 x 64.0mm pitch, 3mm inset from 90 x 70mm edges; M3 screws optional)
    pb_pitch_x = pb_w - 6.0  # 84.0mm
    pb_pitch_y = pb_d - 6.0  # 64.0mm
    pb_boss_r = 3.2
    pb_pilot_r = 1.3

    pb_bosses = []
    for dx in [-pb_pitch_x / 2.0, pb_pitch_x / 2.0]:
        for dy in [-pb_pitch_y / 2.0, pb_pitch_y / 2.0]:
            bx = pb_cx + dx
            by = pb_cy + dy
            boss = Part.makeCylinder(pb_boss_r, floor_t + standoff_h, App.Vector(bx, by, 0))
            pilot = Part.makeCylinder(pb_pilot_r, standoff_h + 1.0, App.Vector(bx, by, floor_t))
            pb_bosses.append(boss.cut(pilot))

    # 2 Center Edge Support Pillars (prevents board flex when plugging in USB-C or servo headers)
    for dy in [-pb_d / 2.0 + 3.0, pb_d / 2.0 - 3.0]:
        pb_bosses.append(Part.makeCylinder(2.5, floor_t + standoff_h, App.Vector(pb_cx, pb_cy + dy, 0)))

    # Perimeter Alignment Cradle around 90 x 70 mm board (notched at front USB & left power entry)
    inner_w = pb_w + 2.0 * pb_clear
    inner_d = pb_d + 2.0 * pb_clear
    cradle_outer = Part.makeBox(
        inner_w + 2.0 * cradle_wall,
        inner_d + 2.0 * cradle_wall,
        standoff_h + cradle_lip_h,
        App.Vector(pb_cx - inner_w / 2.0 - cradle_wall, pb_cy - inner_d / 2.0 - cradle_wall, floor_t)
    )
    cradle_inner = Part.makeBox(
        inner_w,
        inner_d,
        standoff_h + cradle_lip_h + 1.0,
        App.Vector(pb_cx - inner_w / 2.0, pb_cy - inner_d / 2.0, floor_t)
    )
    # Cut side/front openings in cradle walls so only 4 sturdy 14mm corner L-brackets remain (unobstructed wire access)
    cut_front_back = Part.makeBox(
        inner_w - 24.0,
        inner_d + 2.0 * cradle_wall + 2.0,
        standoff_h + cradle_lip_h + 2.0,
        App.Vector(pb_cx - (inner_w - 24.0) / 2.0, pb_cy - inner_d / 2.0 - cradle_wall - 1.0, floor_t - 0.5)
    )
    cut_left_right = Part.makeBox(
        inner_w + 2.0 * cradle_wall + 2.0,
        inner_d - 24.0,
        standoff_h + cradle_lip_h + 2.0,
        App.Vector(pb_cx - inner_w / 2.0 - cradle_wall - 1.0, pb_cy - (inner_d - 24.0) / 2.0, floor_t - 0.5)
    )
    pb_cradle = cradle_outer.cut(Part.makeCompound([cradle_inner, cut_front_back, cut_left_right])).removeSplitter()

    elec_mounts = pb_bosses + [pb_cradle]
    case_body = case_body.fuse(Part.makeCompound(elec_mounts)).removeSplitter()
    
    # 4. Integrated External Male Dovetail Key on Left End of Rear Wall (@ X = 25.0mm / behind PDB):
    dt_clearance = params.DOVETAIL_CLEARANCE  # 0.20mm
    gap = params.MODULE_GAP  # 20.0mm
    neck_w = params.DOVETAIL_NECK_WIDTH - (2.0 * dt_clearance)  # 11.60mm
    flare_w = params.DOVETAIL_FLARE_WIDTH - (2.0 * dt_clearance)  # 17.60mm
    dt_depth = params.DOVETAIL_DEPTH - dt_clearance  # 11.80mm
    dt_height = params.DOVETAIL_HEIGHT  # 12.0mm (Z in [3.0, 15.0mm])
    bridge_w = params.DOVETAIL_FLARE_WIDTH  # 18.0mm
    
    dt_x = 25.0  # Left end of rear wall, behind PDB where no motor wire holes exist
    y_seam = d  # 120.0mm
    y_frame_face = y_seam + gap  # 140.0mm
    y_tip = y_frame_face + dt_depth  # 151.80mm
    
    dt_pts = [
        App.Vector(dt_x - bridge_w / 2.0, y_seam - 1.0, 0),
        App.Vector(dt_x - bridge_w / 2.0, y_frame_face - 2.0, 0),
        App.Vector(dt_x - neck_w / 2.0, y_frame_face, 0),
        App.Vector(dt_x - flare_w / 2.0, y_tip, 0),
        App.Vector(dt_x + flare_w / 2.0, y_tip, 0),
        App.Vector(dt_x + neck_w / 2.0, y_frame_face, 0),
        App.Vector(dt_x + bridge_w / 2.0, y_frame_face - 2.0, 0),
        App.Vector(dt_x + bridge_w / 2.0, y_seam - 1.0, 0),
        App.Vector(dt_x - bridge_w / 2.0, y_seam - 1.0, 0),
    ]
    dt_face = Part.Face(Part.makePolygon(dt_pts))
    dt_male_solid = dt_face.extrude(App.Vector(0, 0, dt_height))
    dt_male_solid.translate(App.Vector(0, 0, params.DOVETAIL_FLOOR_THICKNESS))
    
    # 45 deg Lead-in entry chamfers at male tip:
    c_cutter1 = Part.makeBox(flare_w + 4.0, 3.0, 3.0, App.Vector(dt_x - flare_w / 2.0 - 2.0, y_tip - 1.5, params.DOVETAIL_FLOOR_THICKNESS - 1.5))
    c_cutter1.rotate(App.Vector(dt_x, y_tip, params.DOVETAIL_FLOOR_THICKNESS), App.Vector(1, 0, 0), 45)
    
    c_cutter2 = Part.makeBox(flare_w + 4.0, 3.0, 3.0, App.Vector(dt_x - flare_w / 2.0 - 2.0, y_tip - 1.5, params.DOVETAIL_FLOOR_THICKNESS + dt_height - 1.5))
    c_cutter2.rotate(App.Vector(dt_x, y_tip, params.DOVETAIL_FLOOR_THICKNESS + dt_height), App.Vector(1, 0, 0), -45)
    
    dt_male_solid = dt_male_solid.cut(Part.makeCompound([c_cutter1, c_cutter2])).removeSplitter()
    case_body = case_body.fuse(dt_male_solid).removeSplitter()
    
    # High-Capacity Internal Wire Raceway Conduit (6.8mm x 8.6mm with 1.0mm Fillets) matching frame_joiner:
    raceway_w = 6.8
    raceway_h = 8.6
    center_z = params.DOVETAIL_FLOOR_THICKNESS + (dt_height / 2.0)
    raceway_box = Part.makeBox(
        raceway_w,
        (y_tip - y_seam) + wall_t + 6.0,
        raceway_h,
        App.Vector(dt_x - raceway_w / 2.0, y_seam - wall_t - 2.0, center_z - (raceway_h / 2.0))
    )
    try:
        y_edges = [
            e for e in raceway_box.Edges
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001 and abs(e.BoundBox.ZMin - e.BoundBox.ZMax) < 0.001
        ]
        if y_edges:
            raceway_box = raceway_box.makeFillet(1.0, y_edges)
    except Exception:
        pass
        
    # 5. External Port & Wall Cutouts:
    # A) Direct Wall Snap Retention Holes (4x: 2 on Front Wall, 2 on Rear Wall @ X=35, 105mm):
    snap_hole_w = 12.0
    snap_hole_h = 3.5
    snap_z = h - 7.0  # 38.0mm to 41.5mm
    
    wall_snap_holes = []
    for sx in [35.0, 105.0]:
        f_hole = Part.makeBox(snap_hole_w, wall_t + 2.0, snap_hole_h, App.Vector(sx - snap_hole_w / 2.0, -1.0, snap_z))
        r_hole = Part.makeBox(snap_hole_w, wall_t + 2.0, snap_hole_h, App.Vector(sx - snap_hole_w / 2.0, d - wall_t - 1.0, snap_z))
        wall_snap_holes.extend([f_hole, r_hole])
        
    # B) Ports:
    # XT30 / JST-VH Rectangular Power Input Slot (14.0 x 8.5mm) on Left Wall (X=0):
    pwr_w = params.POWER_PORT_WIDTH   # 14.0mm along Y
    pwr_h = params.POWER_PORT_HEIGHT  # 8.5mm along Z
    pwr_y = 38.0                      # Near bottom-left power section of the 90 x 70 mm perfboard
    pwr_z = 10.0
    pwr_cut = Part.makeBox(wall_t + 2.0, pwr_w, pwr_h, App.Vector(-1.0, pwr_y - pwr_w / 2.0, pwr_z))

    # ESP32-S3-DevKitC-1 Wide Dual USB-C Port Cutout on Front Wall (Y=0) aligned to left half of perfboard:
    esp_usb_cx = 48.0  # Left half of 90 x 70 mm perfboard (X in [25, 115])
    usb_w = 30.0       # Wide enough for both UART & USB-C ports on ESP32-S3-DevKitC-1
    usb_h = 10.0
    usb_z = floor_t + standoff_h + 1.0  # Z = 9.0 to 19.0mm
    usb_cut = Part.makeBox(usb_w, wall_t + 2.0, usb_h, App.Vector(esp_usb_cx - usb_w / 2.0, -1.0, usb_z))

    # C) Passive Convection Cooling Slots directly below the 90 x 70 mm perfboard:
    cooling_slots = []
    for i in [-2, -1, 0, 1, 2]:
        cooling_slots.append(Part.makeBox(60.0, 2.5, floor_t + 2.0, App.Vector(pb_cx - 30.0, pb_cy + i * 9.0 - 1.25, -1.0)))

    # D) Standardized 16 Discrete Motor Wire Slots (1 Slot Per Servo Motor on Right Half of Rear Wall):
    slot_w = 4.0
    slot_h = 16.0
    slot_pitch = 6.0
    slot_z_start = 8.0
    slot_start_x = 88.0 - (15 * slot_pitch + slot_w) / 2.0  # 41.0mm
    
    motor_slots = []
    for i in range(16):
        sx = slot_start_x + i * slot_pitch
        slot_cut = Part.makeBox(slot_w, wall_t + 4.0, slot_h, App.Vector(sx, d - wall_t - 2.0, slot_z_start))
        motor_slots.append(slot_cut)
        
    # E) 0.4mm Elephant's Foot Bed Relief Chamfer on bottom outer perimeter:
    ef_cutter = Part.makeBox(w + 10.0, d + 10.0, params.ELEPHANTS_FOOT_CHAMFER + 0.1, App.Vector(-5.0, -5.0, -0.05))
    ef_inner = make_rounded_box(w - 2 * params.ELEPHANTS_FOOT_CHAMFER, d - 2 * params.ELEPHANTS_FOOT_CHAMFER, params.ELEPHANTS_FOOT_CHAMFER + 0.2, max(0.5, corner_r - params.ELEPHANTS_FOOT_CHAMFER))
    ef_inner.translate(App.Vector(params.ELEPHANTS_FOOT_CHAMFER, params.ELEPHANTS_FOOT_CHAMFER, -0.1))
    ef_ring = ef_cutter.cut(ef_inner)
    
    all_cuts = [usb_cut, pwr_cut, ef_ring, raceway_box] + wall_snap_holes + motor_slots + cooling_slots
    case_body = case_body.cut(Part.makeCompound(all_cuts)).removeSplitter()
    
    return case_body

construct_controller_case = construct_interface_case  # Backward compatibility alias

def main():
    doc = App.newDocument("InterfaceCaseDoc")
    shape = construct_interface_case()
    
    out_dir = params.EXPORT_DIR
    os.makedirs(out_dir, exist_ok=True)
    step_path = os.path.join(out_dir, "interface_case.step")
    stl_path = os.path.join(out_dir, "interface_case.stl")
    shape.exportStep(step_path)
    shape.exportStl(stl_path)
    print("=== Interface Case Exported Successfully ===")
    print("STEP:", step_path)
    print("STL:", stl_path)
    print("BoundBox:", shape.BoundBox)
    print(f"Volume: {shape.Volume:.2f} mm3")
    
    feature = doc.addObject("Part::Feature", "InterfaceCase")
    feature.Shape = shape
    if hasattr(feature, "ViewObject") and feature.ViewObject:
        feature.ViewObject.ShapeColor = (0.2, 0.65, 0.35)
    return feature

main()
