"""
Fabrica Cloth Folding Robot - Interface Case (Consumer-Grade 90 x 70 mm Single-Perfboard Enclosure)
Part of Phase 5: Interface Module & Electronics Enclosure.

Print Orientation:
  - Bottom flat face (Z = 0) directly on build plate. Zero supports required.

Features:
1. Sleek Consumer Desktop Console Chassis (140.0 x 120.0 x 44.0 mm):
   - Generous R = 12.0 mm vertical corners, 1.6 mm x 45 deg floating plinth base chamfer,
     and 0.8 mm top perimeter reveal chamfer forming a crisp two-tone shadow line with the lid.
2. Universal 90 x 70 mm Perfboard Mounting (4x Diagonal 45 deg M2 Corner Slots + Flush Nut Pockets):
   - 4x flat single-tier diagonal corner standoff pads (board rests at Z = 8.5 mm, 5.5 mm wire clearance) with
     no raised corner walls, so boards can be shifted or slightly rotated to align any hole layout cleanly.
   - 2.8 x 10.0 mm 45 deg diagonal slots covering ~0.8..6.5 mm corner hole inset across FR4 & phenolic boards.
   - Recessed underside nut/washer pockets (6.6 mm wide x 2.6 mm deep inside 3.0 mm floor) with a 0.4 mm 2-layer stepped
     bridge so the flat ceiling prints with zero supports and M2 nuts + optional Ø5 mm washers stay flush above Z = 0.
   - Works with both M2 x 8 mm and M2 x 10 mm screws from top down through any 7 x 9 cm perfboard + 2x center anti-flex pads.
3. Hidden Internal Snap-Fit Retention (Zero Holes on Front or Side Walls):
   - 4x internal self-supporting snap catch pockets (2 Front, 2 Rear @ X = 35, 105 mm) recessed 1.2 mm into 3.5 mm walls.
   - 1x discreet rear-seam thumbnail pry notch (@ X = 70 mm) for easy toolless lid opening.
4. Clean Consumer Exterior, Dual USB-C Access & 16 Rounded Servo Wire Slots:
   - Front Wall (Y = 0): Single rounded pill slot (30.0 x 10.0 mm, R = 3.5 mm @ X = 64.0 mm, Z = 15.5 mm)
     providing direct cable access to both ESP32-S3 USB-C ports (opposite wall from the motor wire slots).
   - Left Wall (X = 0): Compact chamfered Ø7.0 mm 5V power-cord entry port (@ Y = 32.0 mm).
   - Rear Wall (Y = 120): 16x pill-shaped vertical servo wire slots (3.6 x 15.0 mm, 5.4 mm pitch, X = 40.0..124.6 mm).
   - Bottom Floor: 5x pill-shaped passive convection vent slots centered below the perfboard.
5. Integrated Cable-Management Divider Wall (Zero Supports):
   - Rear Cable Divider Wall (@ Y = 92.0..95.0 mm, 3.0 mm thick, 75% case height Z = 3.0..33.0 mm):
     separates the electronics bay from the 21.5 mm rear servo wire trough with ample clearance below the
     upper lid and alignment rib. Ends flush with the outer end of the rear-right M2 screw oval pad
     (X ≈ 118.1 mm) with a 1.4 mm rounded bullnose edge, leaving an 18.4 mm open pass-through at the
     PCA9685 (right) end for all 16 servo cables (no small holes in the wall).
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


def make_oriented_rounded_box_z(length, width, height, cx, cy, z_start, angle_deg, r=None):
    """
    Creates a Z-extruded rounded box (or stadium when r is omitted) of size length x width x height,
    centered in XY at (cx, cy), starting at z_start, rotated by angle_deg around Z.
    """
    if r is None:
        r = min(length, width) / 2.0 - 0.01
    r = min(r, length / 2.0 - 0.01, width / 2.0 - 0.01)
    box = make_rounded_box(length, width, height, r)
    box.translate(App.Vector(-length / 2.0, -width / 2.0, z_start))
    if abs(angle_deg) > 1e-6:
        box.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), angle_deg)
    box.translate(App.Vector(cx, cy, 0))
    return box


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

    # 3. Universal 90 x 70 mm Perfboard Mounting (4x Flat Diagonal 45 deg M2 Corner Slots + Anti-Flex Pads):
    # No raised corner L-guide walls above Z = 8.5 mm so slightly skewed, asymmetric, or oversized boards can
    # be shifted or rotated freely to align all corner holes.
    pb_w = params.PERFBOARD_WIDTH         # 90.0 mm
    pb_d = params.PERFBOARD_HEIGHT        # 70.0 mm
    pb_cx = params.PERFBOARD_CENTER_X     # 70.0 mm
    pb_cy = params.PERFBOARD_CENTER_Y     # 51.0 mm
    pb_clear = params.PERFBOARD_CLEARANCE # 0.80 mm (accommodates multi-vendor 7x9cm outer tolerance)
    standoff_h = params.PERFBOARD_STANDOFF_H  # 5.5 mm
    board_seat_z = floor_t + standoff_h       # 8.5 mm

    slot_w = params.PERFBOARD_SLOT_WIDTH             # 2.80 mm
    slot_inset_min = params.PERFBOARD_SLOT_INSET_MIN # 0.80 mm (rounded slot extends past nominal corner)
    slot_inset_max = params.PERFBOARD_SLOT_INSET_MAX # 6.20 mm
    pocket_w = params.PERFBOARD_NUT_POCKET_WIDTH     # 6.60 mm
    pocket_margin = params.PERFBOARD_NUT_POCKET_MARGIN  # 2.50 mm
    pocket_depth = params.M2_HEX_POCKET_DEPTH        # 2.60 mm inside 3.0 mm floor
    bridge_h = params.PERFBOARD_BRIDGE_STEP_H        # 0.40 mm (Z = 2.6..3.0 mm zero-support stepped bridge)

    slot_c2c = (slot_inset_max - slot_inset_min) * math.sqrt(2.0)
    slot_len = slot_c2c + slot_w
    pocket_len = slot_c2c + 2.0 * pocket_margin
    inset_mid = 0.5 * (slot_inset_min + slot_inset_max)

    # Fully rounded stadium/pill diagonal standoff pad (8.4 mm wide -> 2.8 mm solid walls beside the 2.8 mm slot)
    pad_len = slot_len + 4.8
    pad_w = slot_w + 5.6

    pb_mounts = []
    m2_cuts = []

    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            corner_x = pb_cx + sx * (pb_w / 2.0)
            corner_y = pb_cy + sy * (pb_d / 2.0)
            mid_x = corner_x - sx * inset_mid
            mid_y = corner_y - sy * inset_mid
            angle_deg = math.degrees(math.atan2(-sy, -sx))

            # Fully rounded pill-shaped diagonal standoff pad (no sharp clipped corners)
            corner_pad = make_oriented_rounded_box_z(
                pad_len, pad_w, board_seat_z, mid_x, mid_y, 0.0, angle_deg, r=None
            )
            pb_mounts.append(corner_pad)

            # 1) Recessed rounded underside M2 nut/washer pocket (Z = 0..2.6 mm; stays 100% flat)
            nut_pocket = make_oriented_rounded_box_z(
                pocket_len, pocket_w, pocket_depth + 0.1, mid_x, mid_y, -0.1, angle_deg, r=None
            )
            # 2) 2-layer stepped rounded bridge cut (Z = 2.6..3.0 mm): zero-support flat shelf
            bridge_cut = make_oriented_rounded_box_z(
                pocket_len, slot_w, bridge_h + 0.2, mid_x, mid_y, pocket_depth - 0.1, angle_deg, r=None
            )
            # 3) Fully rounded diagonal 45 deg M2 through-slot (Z = 3.0..8.5 mm)
            diag_slot = make_oriented_rounded_box_z(
                slot_len, slot_w, board_seat_z - (pocket_depth + bridge_h) + 1.2,
                mid_x, mid_y, pocket_depth + bridge_h - 0.2, angle_deg, r=None
            )
            m2_cuts.extend([nut_pocket, bridge_cut, diag_slot])

    # 2x Center Edge Anti-Flex Support Pads (under front & rear edges of perfboard)
    for dy in [-pb_d / 2.0 + 3.0, pb_d / 2.0 - 3.0]:
        pb_mounts.append(Part.makeCylinder(2.4, board_seat_z, App.Vector(pb_cx, pb_cy + dy, 0)))

    # 3b. Rear Cable-Management Divider Wall (3.0 mm thick, 75% case height, open at PCA9685 end):
    # Divider wall at Y = 92.0..95.0 mm (1.2 mm behind LED snap collet), 75% height Z = 3.0..33.0 mm
    # (7.5 mm below InterfacePanel left_rib @ Z = 40.5 mm -> zero lid interference). Extends to the
    # outer end of the rear-right diagonal M2 screw oval pad (X ≈ 118.1 mm), leaving an 18.4 mm wide
    # open pass-through on the PCA9685 motor-board end so all 16 servo cables route around cleanly.
    div_y = 92.0
    div_t = params.WALL_THICKNESS  # 3.0 mm structural stiffness
    div_top_z = h * 0.75           # 33.0 mm -> 75% of 44.0 mm case height (7.5 mm clear of lid rib)
    div_h = div_top_z - floor_t    # 30.0 mm
    rear_right_pad_cx = (pb_cx + pb_w / 2.0) - inset_mid
    div_x_end = rear_right_pad_cx + ((pad_len - pad_w) / 2.0) / math.sqrt(2.0) + (pad_w / 2.0)
    divider_wall = Part.makeBox(
        div_x_end - (wall_t - 0.5),
        div_t,
        div_h,
        App.Vector(wall_t - 0.5, div_y, floor_t)
    )
    try:
        # Smooth bullnose on the vertical free edge so servo cables never snag or chafe
        free_vert_edges = [
            e for e in divider_wall.Edges
            if abs(e.BoundBox.XMin - div_x_end) < 0.01 and abs(e.BoundBox.XMax - div_x_end) < 0.01
            and abs(e.BoundBox.ZMax - e.BoundBox.ZMin - div_h) < 0.01
        ]
        if free_vert_edges:
            divider_wall = divider_wall.makeFillet(1.4, free_vert_edges)
        top_div_edges = [
            e for e in divider_wall.Edges
            if abs(e.BoundBox.ZMin - div_top_z) < 0.01 and abs(e.BoundBox.ZMax - div_top_z) < 0.01
        ]
        if top_div_edges:
            divider_wall = divider_wall.makeChamfer(0.4, top_div_edges)
    except Exception:
        pass
    pb_mounts.append(divider_wall)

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

    if gap <= 0.001:
        dt_pts = [
            App.Vector(dt_x - neck_w / 2.0, y_seam - 1.5, 0),
            App.Vector(dt_x - neck_w / 2.0, y_frame_face, 0),
            App.Vector(dt_x - flare_w / 2.0, y_tip, 0),
            App.Vector(dt_x + flare_w / 2.0, y_tip, 0),
            App.Vector(dt_x + neck_w / 2.0, y_frame_face, 0),
            App.Vector(dt_x + neck_w / 2.0, y_seam - 1.5, 0),
            App.Vector(dt_x - neck_w / 2.0, y_seam - 1.5, 0),
        ]
    else:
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
    # A0) Front Wall Single Rounded Slot for Both ESP32-S3 USB-C Ports (opposite wall from rear motor wire slots):
    usb_w = params.USB_PORT_WIDTH          # 30.0 mm (X = 49.0..79.0 mm)
    usb_h = params.USB_PORT_HEIGHT         # 10.0 mm (Z = 10.5..20.5 mm)
    usb_cx = params.USB_PORT_CENTER_X      # 64.0 mm (aligned with Col 14 ESP32-S3 dual USB-C centerline)
    usb_cz = params.USB_PORT_CENTER_Z      # 15.5 mm (sleek fit around flush-soldered USB-C plugs)
    usb_r = params.USB_PORT_CORNER_R       # 3.5 mm
    usb_cut = make_stadium_prism_y(usb_w, usb_h, wall_t + 2.0, r=usb_r)
    usb_cut.translate(App.Vector(usb_cx, -1.0, usb_cz))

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

    all_cuts = (
        m2_cuts
        + snap_pockets
        + [pry_notch, raceway_box, usb_cut, pwr_cut, pwr_bezel]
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
