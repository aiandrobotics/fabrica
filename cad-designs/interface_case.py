"""
Fabrica Cloth Folding Robot - Interface Case (Consumer-Grade 90 x 70 mm Single-Perfboard Enclosure)
Part of Phase 5: Interface Module & Electronics Enclosure.

Print Orientation:
  - Bottom flat face (Z = 0) directly on build plate. Zero supports required.

Features:
1. Sleek Consumer Desktop Console Chassis (140.0 x 120.0 x 44.0 mm):
   - Generous R = 12.0 mm vertical corners, 1.6 mm x 45 deg floating plinth base chamfer,
     and 0.8 mm top perimeter reveal chamfer forming a crisp two-tone shadow line with the lid.
2. Rock-Solid 90 x 70 mm Perfboard Mounting (4x M2 Screws + Underside Captive Hex Nut Traps):
   - 4x stepped M2 standoffs at exact 84.0 x 64.0 mm pitch (board rests at Z = 8.5 mm, 5.5 mm underside wire clearance).
   - Recessed underside M2 hex nut pockets (4.30 mm AF x 3.20 mm deep from Z = 0) with 0.4 mm lead-in chamfer:
     push standard M2 hex nuts in from the flat bottom; nuts stay recessed so the underside stays 100% flat!
   - Works with both M2 x 8 mm and M2 x 10 mm screws from top down through the perfboard.
   - 4x slim corner alignment L-guides + 2x center edge anti-flex support pads.
3. Hidden Internal Snap-Fit Retention (Zero Holes on Front or Side Walls):
   - 4x internal self-supporting snap catch pockets (2 Front, 2 Rear @ X = 35, 105 mm) recessed 1.2 mm into 3.5 mm walls.
   - 1x discreet rear-seam thumbnail pry notch (@ X = 70 mm) for easy toolless lid opening.
4. Clean Consumer Exterior & 16 Rounded Servo Wire Slots:
   - Front Wall (Y = 0): 100% solid, seamless consumer face (ESP32-S3 USB-C safely hidden inside under toolless lid).
   - Left Wall (X = 0): Compact chamfered Ø7.0 mm 5V power-cord entry port (@ Y = 32.0 mm).
   - Rear Wall (Y = 120): 16x pill-shaped vertical servo wire slots (3.6 x 15.0 mm, 5.4 mm pitch, X = 40.0..124.6 mm).
   - Bottom Floor: 5x pill-shaped passive convection vent slots centered below the perfboard.
5. Integrated Cable-Management Bay & Strain Relief (Zero Supports):
   - Rear Cable Divider Wall (@ Y = 91.0..93.0 mm, 14.0 mm tall): isolates a dedicated 23.5 mm rear
     wire trough for excess servo slack, with 4x zip-tie / Velcro pass-through slots (6.0 x 3.2 mm).
   - Left 5V Power-Cord Strain-Relief Anchor Pillar (@ X = 13.0 mm, Y = 32.0 mm) with zip-tie slot
     directly inside the Ø7.0 mm power entry hole.
6. Integrated External Male Sliding Dovetail Key + Wire Raceway on Rear Left (@ X = 25.0 mm):
   - 100% compatible with Fabrica frame_joiner dovetail sockets.
"""

import os
import sys
import math
import importlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import FreeCAD as App
import Part
import params

importlib.reload(params)


def make_rounded_box(w, d, h, r):
    """Constructs a solid box with 4 rounded vertical corners of radius r. Origin at (0, 0, 0)."""
    r = min(r, w / 2.0 - 0.01, d / 2.0 - 0.01)
    k = 1.0 - math.sin(math.pi / 4.0)
    p1 = App.Vector(r, 0, 0)
    p2 = App.Vector(w - r, 0, 0)
    p3 = App.Vector(w, r, 0)
    p4 = App.Vector(w, d - r, 0)
    p5 = App.Vector(w - r, d, 0)
    p6 = App.Vector(r, d, 0)
    p7 = App.Vector(0, d - r, 0)
    p8 = App.Vector(0, r, 0)

    edges = [
        Part.makeLine(p1, p2),
        Part.Edge(Part.Arc(p2, App.Vector(w - r * k, r * k, 0), p3)),
        Part.makeLine(p3, p4),
        Part.Edge(Part.Arc(p4, App.Vector(w - r * k, d - r * k, 0), p5)),
        Part.makeLine(p5, p6),
        Part.Edge(Part.Arc(p6, App.Vector(r * k, d - r * k, 0), p7)),
        Part.makeLine(p7, p8),
        Part.Edge(Part.Arc(p8, App.Vector(r * k, r * k, 0), p1)),
    ]
    wire = Part.Wire(edges)
    face = Part.Face(wire)
    return face.extrude(App.Vector(0, 0, h))


def make_stadium_prism_x(length_y, height_z, depth_x, r=None):
    """
    Creates a pill/stadium-shaped prism extruded along +X (depth_x),
    centered at Y=0, Z=0 in the YZ plane.
    """
    if r is None:
        r = min(length_y, height_z) / 2.0 - 0.01
    r = min(r, length_y / 2.0 - 0.01, height_z / 2.0 - 0.01)
    box = make_rounded_box(length_y, height_z, depth_x, r)
    # box is in XY extruded along Z. Center in XY, then rotate so X->Y, Y->Z, Z->X
    box.translate(App.Vector(-length_y / 2.0, -height_z / 2.0, 0))
    box.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 90)
    box.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 90)
    return box


def make_stadium_prism_y(width_x, height_z, depth_y, r=None):
    """
    Creates a pill/stadium-shaped prism extruded along +Y (depth_y),
    centered at X=0, Z=0 in the XZ plane.
    """
    if r is None:
        r = min(width_x, height_z) / 2.0 - 0.01
    r = min(r, width_x / 2.0 - 0.01, height_z / 2.0 - 0.01)
    box = make_rounded_box(width_x, height_z, depth_y, r)
    box.translate(App.Vector(-width_x / 2.0, -height_z / 2.0, 0))
    box.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), -90)
    return box


def make_hex_prism(af, height, center_x, center_y, z_start):
    """Creates a regular hexagonal prism with width across flats = af, extruded along +Z."""
    r_circum = (af / 2.0) / math.cos(math.pi / 6.0)
    pts = []
    for i in range(6):
        ang = math.radians(i * 60.0)
        pts.append(App.Vector(center_x + r_circum * math.cos(ang), center_y + r_circum * math.sin(ang), z_start))
    pts.append(pts[0])
    face = Part.Face(Part.makePolygon(pts))
    return face.extrude(App.Vector(0, 0, height))


def make_internal_snap_pocket(cx, y_inner, z_bot, width_x, depth_y, catch_h, direction):
    """
    Creates a self-supporting internal snap catch pocket (vertical catch zone + 45 deg upper ramp).
    direction = -1 for front wall (cuts into -Y from y_inner)
    direction = +1 for rear wall (cuts into +Y from y_inner)
    """
    ramp_h = depth_y  # 45 deg overhang prints cleanly with zero supports
    y0 = y_inner - 0.2 * direction  # slight overlap into cavity for clean boolean cut
    y1 = y_inner + depth_y * direction

    pts = [
        App.Vector(cx - width_x / 2.0, y0, z_bot),
        App.Vector(cx - width_x / 2.0, y1, z_bot),
        App.Vector(cx - width_x / 2.0, y1, z_bot + catch_h),
        App.Vector(cx - width_x / 2.0, y0, z_bot + catch_h + ramp_h),
        App.Vector(cx - width_x / 2.0, y0, z_bot),
    ]
    face = Part.Face(Part.makePolygon(pts))
    return face.extrude(App.Vector(width_x, 0, 0))


def construct_interface_case():
    """
    Constructs the consumer-grade 3D printable electronics chassis for the unified 90 x 70 mm perfboard,
    with M2 underside captive hex nut traps, hidden internal snap pockets, recessed pill ports,
    and integrated Fabrica dovetail key + wire raceway.
    """
    w = params.INTERFACE_PANEL_WIDTH     # 140.0 mm
    d = params.INTERFACE_PANEL_HEIGHT    # 120.0 mm
    h = params.INTERFACE_CASE_HEIGHT     # 44.0 mm
    wall_t = params.INTERFACE_WALL_THICK # 3.5 mm
    floor_t = params.INTERFACE_FLOOR_THICK  # 3.0 mm
    corner_r = params.INTERFACE_CORNER_R    # 12.0 mm

    # 1. Sculpted Outer Chassis with Floating Plinth Base Bevel & Top Shadow Reveal Chamfer:
    outer_box = make_rounded_box(w, d, h, corner_r)
    try:
        bottom_edges = [e for e in outer_box.Edges if abs(e.BoundBox.ZMax) < 0.01]
        if bottom_edges:
            outer_box = outer_box.makeChamfer(1.6, bottom_edges)
        top_edges = [e for e in outer_box.Edges if abs(e.BoundBox.ZMin - h) < 0.01]
        if top_edges:
            outer_box = outer_box.makeChamfer(0.8, top_edges)
    except Exception as exc:
        print(f"Warning: outer chamfer skipped: {exc}")

    # 2. Hollow Internal Cavity:
    inner_r = max(2.0, corner_r - wall_t)  # 8.5 mm
    inner_cavity = make_rounded_box(w - 2.0 * wall_t, d - 2.0 * wall_t, h - floor_t + 2.0, inner_r)
    inner_cavity.translate(App.Vector(wall_t, wall_t, floor_t))
    case_body = outer_box.cut(inner_cavity).removeSplitter()

    # 3. Unified 90 x 70 mm Perfboard Mounting (4x M2 Stepped Standoffs + Corner L-Guides + Anti-Flex Pads):
    pb_w = params.PERFBOARD_WIDTH         # 90.0 mm
    pb_d = params.PERFBOARD_HEIGHT        # 70.0 mm
    pb_cx = params.PERFBOARD_CENTER_X     # 70.0 mm
    pb_cy = params.PERFBOARD_CENTER_Y     # 51.0 mm
    pb_pitch_x = params.PERFBOARD_PITCH_X # 84.0 mm
    pb_pitch_y = params.PERFBOARD_PITCH_Y # 64.0 mm
    pb_clear = params.PERFBOARD_CLEARANCE # 0.35 mm
    standoff_h = params.PERFBOARD_STANDOFF_H  # 5.5 mm
    board_seat_z = floor_t + standoff_h       # 8.5 mm

    pb_mounts = []
    m2_cuts = []

    hex_af = params.M2_HEX_NUT_AF            # 4.30 mm across flats
    hex_depth = params.M2_HEX_POCKET_DEPTH   # 3.20 mm from Z=0
    hex_r_circum = (hex_af / 2.0) / math.cos(math.pi / 6.0)
    m2_bore_r = params.M2_SCREW_CLEARANCE_DIA / 2.0  # 1.20 mm

    for dx in [-pb_pitch_x / 2.0, pb_pitch_x / 2.0]:
        for dy in [-pb_pitch_y / 2.0, pb_pitch_y / 2.0]:
            bx = pb_cx + dx
            by = pb_cy + dy

            # Stepped cylindrical standoff boss (sturdy base around hex pocket, slim top clearing solder pads)
            base_cyl = Part.makeCylinder(4.0, floor_t + 2.0, App.Vector(bx, by, 0))
            taper = Part.makeCone(4.0, 2.9, 1.5, App.Vector(bx, by, floor_t + 2.0))
            top_cyl = Part.makeCylinder(2.9, board_seat_z - (floor_t + 3.5), App.Vector(bx, by, floor_t + 3.5))
            pb_mounts.extend([base_cyl, taper, top_cyl])

            # Underside captive M2 hex nut pocket (push nut in from flat bottom; recessed flush)
            hex_trap = make_hex_prism(hex_af, hex_depth + 0.1, bx, by, -0.1)
            # 0.4 mm lead-in chamfer at bottom entrance for easy nut push-in
            hex_chamfer = Part.makeCone(hex_r_circum + 0.45, hex_r_circum, 0.45, App.Vector(bx, by, -0.05))
            # M2 screw clearance bore from hex pocket ceiling straight up through standoff
            screw_bore = Part.makeCylinder(m2_bore_r, board_seat_z - hex_depth + 1.0, App.Vector(bx, by, hex_depth - 0.2))
            m2_cuts.extend([hex_trap, hex_chamfer, screw_bore])

    # 2x Center Edge Anti-Flex Support Pads (under front & rear edges of perfboard)
    for dy in [-pb_d / 2.0 + 3.0, pb_d / 2.0 - 3.0]:
        pb_mounts.append(Part.makeCylinder(2.4, board_seat_z, App.Vector(pb_cx, pb_cy + dy, 0)))

    # 4x Low-Profile Corner Alignment L-Guides (self-centers perfboard onto M2 holes before screwing)
    inner_w = pb_w + 2.0 * pb_clear
    inner_d = pb_d + 2.0 * pb_clear
    guide_wall = 1.8
    guide_lip_h = 2.0  # Extends from Z=8.5 to Z=10.5 mm (0.4 mm above 1.6 mm PCB)
    guide_outer = Part.makeBox(
        inner_w + 2.0 * guide_wall,
        inner_d + 2.0 * guide_wall,
        standoff_h + guide_lip_h,
        App.Vector(pb_cx - inner_w / 2.0 - guide_wall, pb_cy - inner_d / 2.0 - guide_wall, floor_t)
    )
    guide_inner = Part.makeBox(
        inner_w,
        inner_d,
        standoff_h + guide_lip_h + 1.0,
        App.Vector(pb_cx - inner_w / 2.0, pb_cy - inner_d / 2.0, floor_t)
    )
    cut_fb = Part.makeBox(
        inner_w - 20.0,
        inner_d + 2.0 * guide_wall + 2.0,
        standoff_h + guide_lip_h + 2.0,
        App.Vector(pb_cx - (inner_w - 20.0) / 2.0, pb_cy - inner_d / 2.0 - guide_wall - 1.0, floor_t - 0.5)
    )
    cut_lr = Part.makeBox(
        inner_w + 2.0 * guide_wall + 2.0,
        inner_d - 20.0,
        standoff_h + guide_lip_h + 2.0,
        App.Vector(pb_cx - inner_w / 2.0 - guide_wall - 1.0, pb_cy - (inner_d - 20.0) / 2.0, floor_t - 0.5)
    )
    corner_guides = guide_outer.cut(Part.makeCompound([guide_inner, cut_fb, cut_lr])).removeSplitter()
    pb_mounts.append(corner_guides)

    # 3b. Rear Cable-Management Divider Wall & Left 5V Power-Cord Strain-Relief Anchor:
    # Divider wall at Y = 91.0..93.0 mm (14.0 mm tall above floor -> Z = 3.0..17.0 mm)
    # Separates electronics bay from dedicated 23.5 mm rear servo wire slack trough.
    div_y = 91.0
    div_t = 2.0
    div_h = 14.0
    divider_wall = Part.makeBox(
        w - 2.0 * wall_t + 1.0,
        div_t,
        div_h,
        App.Vector(wall_t - 0.5, div_y, floor_t)
    )
    try:
        top_div_edges = [e for e in divider_wall.Edges if abs(e.BoundBox.ZMin - (floor_t + div_h)) < 0.01]
        if top_div_edges:
            divider_wall = divider_wall.makeChamfer(0.6, top_div_edges)
    except Exception:
        pass
    pb_mounts.append(divider_wall)

    # Left 5V power-cord strain-relief zip-tie anchor pillar (@ X = 11.5..14.5 mm, Y = 26.0..38.0 mm)
    pwr_anchor = Part.makeBox(3.0, 12.0, 14.0, App.Vector(11.5, 26.0, floor_t))
    try:
        top_pa_edges = [e for e in pwr_anchor.Edges if abs(e.BoundBox.ZMin - (floor_t + 14.0)) < 0.01]
        if top_pa_edges:
            pwr_anchor = pwr_anchor.makeChamfer(0.5, top_pa_edges)
    except Exception:
        pass
    pb_mounts.append(pwr_anchor)

    case_body = case_body.fuse(Part.makeCompound(pb_mounts)).removeSplitter()

    # 4. Integrated External Male Sliding Dovetail Key on Rear Left (@ X = 25.0 mm):
    dt_clearance = params.DOVETAIL_CLEARANCE
    gap = params.MODULE_GAP
    neck_w = params.DOVETAIL_NECK_WIDTH - (2.0 * dt_clearance)
    flare_w = params.DOVETAIL_FLARE_WIDTH - (2.0 * dt_clearance)
    dt_depth = params.DOVETAIL_DEPTH - dt_clearance
    dt_height = params.DOVETAIL_HEIGHT
    bridge_w = params.DOVETAIL_FLARE_WIDTH

    dt_x = 25.0
    y_seam = d
    y_frame_face = y_seam + gap
    y_tip = y_frame_face + dt_depth

    dt_pts = [
        App.Vector(dt_x - bridge_w / 2.0, y_seam - 1.5, 0),
        App.Vector(dt_x - bridge_w / 2.0, y_frame_face - 2.0, 0),
        App.Vector(dt_x - neck_w / 2.0, y_frame_face, 0),
        App.Vector(dt_x - flare_w / 2.0, y_tip, 0),
        App.Vector(dt_x + flare_w / 2.0, y_tip, 0),
        App.Vector(dt_x + neck_w / 2.0, y_frame_face, 0),
        App.Vector(dt_x + bridge_w / 2.0, y_frame_face - 2.0, 0),
        App.Vector(dt_x + bridge_w / 2.0, y_seam - 1.5, 0),
        App.Vector(dt_x - bridge_w / 2.0, y_seam - 1.5, 0),
    ]
    dt_male_solid = Part.Face(Part.makePolygon(dt_pts)).extrude(App.Vector(0, 0, dt_height))
    dt_male_solid.translate(App.Vector(0, 0, params.DOVETAIL_FLOOR_THICKNESS))

    # 45 deg lead-in chamfers at male dovetail tip
    c1 = Part.makeBox(flare_w + 4.0, 3.0, 3.0, App.Vector(dt_x - flare_w / 2.0 - 2.0, y_tip - 1.5, params.DOVETAIL_FLOOR_THICKNESS - 1.5))
    c1.rotate(App.Vector(dt_x, y_tip, params.DOVETAIL_FLOOR_THICKNESS), App.Vector(1, 0, 0), 45)
    c2 = Part.makeBox(flare_w + 4.0, 3.0, 3.0, App.Vector(dt_x - flare_w / 2.0 - 2.0, y_tip - 1.5, params.DOVETAIL_FLOOR_THICKNESS + dt_height - 1.5))
    c2.rotate(App.Vector(dt_x, y_tip, params.DOVETAIL_FLOOR_THICKNESS + dt_height), App.Vector(1, 0, 0), -45)
    dt_male_solid = dt_male_solid.cut(Part.makeCompound([c1, c2])).removeSplitter()
    case_body = case_body.fuse(dt_male_solid).removeSplitter()

    # Internal wire raceway conduit through dovetail key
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

    # 5. Hidden Internal Snap-Fit Catch Pockets (4x: 2 Front, 2 Rear @ X = 35, 105 mm):
    # Completely concealed inside the 3.5 mm perimeter walls (zero holes visible on outside!)
    snap_pockets = []
    for sx in [35.0, 105.0]:
        snap_pockets.append(make_internal_snap_pocket(sx, wall_t, 36.2, 12.0, 1.2, 3.6, direction=-1))
        snap_pockets.append(make_internal_snap_pocket(sx, d - wall_t, 36.2, 12.0, 1.2, 3.6, direction=+1))

    # Discreet Rear Thumbnail Pry Notch (centered on rear top seam @ X = 70.0 mm)
    pry_notch = Part.makeBox(12.0, 1.8, 1.4, App.Vector(w / 2.0 - 6.0, d - 1.6, h - 1.2))

    # 6. Clean Consumer External Ports:
    # Front Wall (Y = 0) stays 100% solid & seamless (ESP32-S3 USB-C safely enclosed; access via toolless lid).

    # A) Left Wall Compact Chamfered Ø7.0 mm 5V Power-Cord Entry (@ Y = 32.0 mm):
    pwr_cy = 32.0
    pwr_cz = board_seat_z + 5.5  # Z = 14.0 mm
    pwr_r = params.POWER_CABLE_HOLE_DIA / 2.0  # 3.5 mm
    pwr_cut = Part.makeCylinder(pwr_r, wall_t + 2.0, App.Vector(-1.0, pwr_cy, pwr_cz), App.Vector(1, 0, 0))
    pwr_bezel = Part.makeCone(pwr_r + 1.0, pwr_r, 1.0, App.Vector(0.0, pwr_cy, pwr_cz), App.Vector(1, 0, 0))

    # B) Rear Wall 16 Pill-Shaped Servo Motor Wire Slots (3.6 x 15.0 mm, 5.4 mm pitch, X = 40.0..124.6 mm):
    slot_w = 3.6
    slot_h = 15.0
    slot_pitch = 5.4
    slot_cz = 16.0  # spans Z = 8.5..23.5 mm
    slot_start_cx = 41.8  # left edge at 40.0 mm, 16th right edge at 124.6 mm (clears R=12 corner @ 128 mm)
    motor_slots = []
    for i in range(16):
        scx = slot_start_cx + i * slot_pitch
        slot = make_stadium_prism_y(slot_w, slot_h, wall_t + 2.0, r=slot_w / 2.0 - 0.02)
        slot.translate(App.Vector(scx, d - wall_t - 1.0, slot_cz))
        motor_slots.append(slot)

    # C) Bottom Floor 5x Pill-Shaped Convection Vent Slots (strictly between M2 hex bosses):
    cooling_slots = []
    for dy in [-18.0, -9.0, 0.0, 9.0, 18.0]:
        vent = make_rounded_box(54.0, 2.8, floor_t + 2.0, 1.35)
        vent.translate(App.Vector(pb_cx - 27.0, pb_cy + dy - 1.4, -1.0))
        cooling_slots.append(vent)

    # D) Zip-Tie / Velcro Strain-Relief Slots through Rear Divider Wall (4x) & Left Power Anchor (1x):
    ziptie_slots = []
    for zx in [32.0, 58.0, 84.0, 110.0]:
        ziptie_slots.append(Part.makeBox(6.0, div_t + 2.0, 3.2, App.Vector(zx - 3.0, div_y - 1.0, floor_t + 4.5)))
    ziptie_slots.append(Part.makeBox(5.0, 5.5, 3.5, App.Vector(10.5, 32.0 - 2.75, floor_t + 4.5)))

    all_cuts = (
        m2_cuts
        + snap_pockets
        + ziptie_slots
        + [pry_notch, raceway_box, pwr_cut, pwr_bezel]
        + motor_slots
        + cooling_slots
    )
    case_body = case_body.cut(Part.makeCompound(all_cuts)).removeSplitter()

    # Export inside construct_* per freecad-project convention
    out_dir = params.EXPORT_DIR
    os.makedirs(out_dir, exist_ok=True)
    stem = params.export_stem("interface_case")
    step_path = os.path.join(out_dir, f"{stem}.step")
    stl_path = os.path.join(out_dir, f"{stem}.stl")
    for p in (step_path, stl_path):
        if os.path.exists(p):
            os.remove(p)
    case_body.exportStep(step_path)
    case_body.exportStl(stl_path)

    return case_body


construct_controller_case = construct_interface_case


def main():
    doc = App.newDocument("InterfaceCaseDoc")
    shape = construct_interface_case()

    print("=== Interface Case Exported Successfully ===")
    stem = params.export_stem("interface_case")
    print("STEP:", os.path.join(params.EXPORT_DIR, f"{stem}.step"))
    print("STL:", os.path.join(params.EXPORT_DIR, f"{stem}.stl"))
    print("BoundBox:", shape.BoundBox)
    print(f"Volume: {shape.Volume:.2f} mm3")

    feature = doc.addObject("Part::Feature", "InterfaceCase")
    feature.Shape = shape
    if hasattr(feature, "ViewObject") and feature.ViewObject:
        feature.ViewObject.ShapeColor = (0.18, 0.22, 0.26)  # Matte Charcoal Slate
    return feature


main()
