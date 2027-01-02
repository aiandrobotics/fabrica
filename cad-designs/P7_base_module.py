"""
base_module.py — Monolithic Stationary Base Chassis Module (4-Wall Frame Architecture)
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.
"""

import sys
import os
import math

# Ensure cad-designs root is in Python path for importing params.py
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import FreeCAD as App
import Part

from params import (
    ELEPHANTS_FOOT_CHAMFER,
    PADDLE_THICKNESS,
    FOLD_HINGE_WALL_H,
    FOLD_HINGE_SLOT_W,
    FOLD_HINGE_SLOT_H,
    FOLD_HINGE_SLEEVE_D,
    FOLD_HINGE_SLEEVE_W,
    EXPORT_DIR,
    export_stem,
)

TOP_PLATE_THICKNESS = PADDLE_THICKNESS  # 2.0mm matches P2/P6 flap thickness
BOTTOM_FLOOR_THICKNESS = 3.0

def construct_base_module():
    """
    Constructs the 4-Wall Monolithic Base Chassis Module matching P1/P5 wall size & height (8.1mm),
    smooth 2.0mm top deck with P2/P6-style hex truss lattice (no surface lines/grooves),
    and closed P8 fold-hinge slide stations on all 4 walls.
    """
    import params
    w = params.CELL_SIZE                  # Matches P1/P5 universal square frame size (246mm @ 256mm, 170mm @ 180mm)
    h = params.CELL_SIZE
    t = FOLD_HINGE_WALL_H                 # 8.1mm uniform wall height matching P1/P5
    rail_w = FOLD_HINGE_SLEEVE_D          # 15.0mm reinforced hinge-station boss depth
    thin_rail = 8.0                       # 8.0mm perimeter wall thickness matching P1/P5
    boss_half_w = FOLD_HINGE_SLEEVE_W / 2.0  # 17.0mm -> 34.0mm wide boss matching P1/P5
    top_t = TOP_PLATE_THICKNESS           # 2.0mm top deck plate matching P2/P6 flaps

    # 1. Base 4-Wall Perimeter Frame (w x h x 8.1mm, matching P1/P5 wall height)
    base_box = Part.makeBox(w, h, t, App.Vector(0, 0, 0))

    # 2. Open-Bottom Slim-Rail Cavity (8.0mm perimeter walls, 15.0x34.0mm hinge bosses on Left, Right, Back walls only)
    #    Front wall (Y=0..8.0mm) is flat inside to accept the flush P7b electronics cover cleanly.
    cx_mid = w / 2.0
    cy_mid = h / 2.0
    cav_pts = [
        App.Vector(thin_rail, thin_rail, 0),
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
        App.Vector(thin_rail, h - thin_rail, 0),
        App.Vector(thin_rail, cy_mid + boss_half_w, 0),
        App.Vector(rail_w, cy_mid + boss_half_w, 0),
        App.Vector(rail_w, cy_mid - boss_half_w, 0),
        App.Vector(thin_rail, cy_mid - boss_half_w, 0),
        App.Vector(thin_rail, thin_rail, 0),
    ]
    cavity = Part.Face(Part.makePolygon(cav_pts)).extrude(App.Vector(0, 0, t + 1.0))
    cavity.translate(App.Vector(0, 0, -0.5))
    try:
        c_edges = [
            e for e in cavity.Edges
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001 and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.001
        ]
        if c_edges:
            cavity = cavity.makeFillet(2.5, c_edges)
    except Exception:
        pass
    main_shell = base_box.cut(cavity).removeSplitter()

    # 3. 4x Raised Corner Pillars (15x15mm x 19.4mm, matching P1/P5 corner height) + Top Hex Deck (Z=17.4..19.4mm)
    pillar_h = params.BASE_PANEL_THICKNESS  # 19.4mm matches P1/P5 raised corner pillars
    corner_inset = 7.5
    nail_r = 1.75        # Ø3.5mm through-hole for nails or M3 screws
    csink_r = 3.25       # Ø6.5mm 45° countersink (1.5mm deep) so heads sit 100% flush
    csink_d = csink_r - nail_r  # 1.5mm
    top_z = pillar_h
    panel_z_min = pillar_h - top_t  # 17.4mm (flush top at 19.4mm matching P2/P6 flaps)

    corner_coords = [
        (corner_inset, corner_inset),
        (w - corner_inset, corner_inset),
        (w - corner_inset, h - corner_inset),
        (corner_inset, h - corner_inset),
    ]
    corner_pillars = [
        Part.makeBox(rail_w, rail_w, pillar_h, App.Vector(px, py, 0.0))
        for px, py in [(0.0, 0.0), (w - rail_w, 0.0), (w - rail_w, h - rail_w), (0.0, h - rail_w)]
    ]
    top_deck = Part.makeBox(w, h, top_t, App.Vector(0.0, 0.0, panel_z_min))
    main_shell = main_shell.fuse(corner_pillars + [top_deck]).removeSplitter()

    # 3b. Aerospace Hexagonal Truss Lattice through top plate (matches P2/P6 flaps)
    scale_geo = min(w, h) / 200.0
    hex_r = 15.0 * scale_geo         # Circumradius (~26mm flat-to-flat on 256mm bed)
    rib_w = 5.0 * scale_geo          # Solid rib width between adjacent hex cells
    hex_corner_r = 3.5 * scale_geo   # Rounded vertical corners on hex cells
    border_w = 8.0 * scale_geo       # Matches P2/P6 flap perimeter border width (~8mm)

    # Keep the front electronics bay (Y = 0..enc_y1+enc_wt) completely solid — hex lattice starts behind it
    import params as _p_hex
    hex_y0 = thin_rail + _p_hex.BASE_ENC_INNER_D + _p_hex.BASE_ENC_WALL_T + border_w  # 109.0mm (8mm border behind rear divider)
    hex_bound = Part.makeBox(w - 2 * border_w, (h - border_w) - hex_y0, top_t + 2.0)
    hex_bound.translate(App.Vector(border_w, hex_y0, panel_z_min - 1.0))
    # Keep the 4x 15x15mm raised corner pillars & countersunk mounting holes solid
    pillar_keepouts = [
        Part.makeBox(rail_w, rail_w, top_t + 4.0, App.Vector(px, py, panel_z_min - 2.0))
        for px, py in [(0.0, 0.0), (w - rail_w, 0.0), (w - rail_w, h - rail_w), (0.0, h - rail_w)]
    ]
    hex_bound = hex_bound.cut(Part.makeCompound(pillar_keepouts)).removeSplitter()

    col_step = (1.5 * hex_r) + (0.8660254 * rib_w)
    row_step = (math.sqrt(3.0) * hex_r) + rib_w

    def _fillet_vertical_edges(shape, target_r):
        v_edges = [
            e for e in shape.Edges
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.01
            and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.01
            and (e.BoundBox.ZMax - e.BoundBox.ZMin) > 0.5
        ]
        if not v_edges:
            return shape
        for r_try in (target_r, target_r * 0.6, target_r * 0.3):
            try:
                res = shape.makeFillet(r_try, v_edges)
                if res.isValid() and res.Volume > 0:
                    return res
            except Exception:
                pass
        cur = shape
        for r_try in (target_r, target_r * 0.5):
            idx = 0
            while idx < 64:
                cur_edges = [
                    e for e in cur.Edges
                    if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.01
                    and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.01
                    and (e.BoundBox.ZMax - e.BoundBox.ZMin) > 0.5
                ]
                if idx >= len(cur_edges):
                    break
                try:
                    cand = cur.makeFillet(r_try, [cur_edges[idx]])
                    if cand.isValid() and cand.Volume > 0:
                        cur = cand
                except Exception:
                    pass
                idx += 1
            break
        return cur

    # Center the hex grid symmetrically on (w/2, h/2)
    x_center = w / 2.0
    y_center = h / 2.0
    n_cols_half = int(((w / 2.0) - border_w + hex_r) / col_step) + 1
    n_rows_half = int(((h / 2.0) - border_w + hex_r) / row_step) + 1
    min_cell_area = 28.0 * scale_geo * scale_geo
    hex_cutters = []

    for ci in range(-n_cols_half, n_cols_half + 1):
        cx = x_center + ci * col_step
        y_off = (row_step / 2.0) if (ci % 2 != 0) else 0.0
        for ri in range(-n_rows_half, n_rows_half + 1):
            cy = y_center + ri * row_step + y_off
            pts = [
                App.Vector(
                    cx + hex_r * math.cos(math.radians(60 * k)),
                    cy + hex_r * math.sin(math.radians(60 * k)),
                    panel_z_min - 0.5,
                )
                for k in range(6)
            ]
            pts.append(pts[0])
            prism = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 0, top_t + 1.0))
            clipped = prism.common(hex_bound)
            if clipped.Volume > min_cell_area * (top_t + 1.0):
                clipped = _fillet_vertical_edges(clipped, hex_corner_r)
                hex_cutters.append(clipped)

    if hex_cutters:
        main_shell = main_shell.cut(Part.makeCompound(hex_cutters)).removeSplitter()

    # 4. Smooth 2.0mm top deck (diagonal micro-grip lines removed to match P2/P6 flaps)

    # Cut the 4x countersunk corner nail/screw holes cleanly through the 19.4mm pillars
    nail_cutters = []
    for cx, cy in corner_coords:
        nail_cutters.append(Part.makeCylinder(nail_r, pillar_h + 1.0, App.Vector(cx, cy, -0.5)))
        nail_cutters.append(Part.makeCone(nail_r, csink_r, csink_d + 0.1, App.Vector(cx, cy, pillar_h - csink_d)))
    main_shell = main_shell.cut(Part.makeCompound(nail_cutters)).removeSplitter()

    # 5. Closed Rectangular Slide Stations for Twin-Pin Telescoping P8 Fold Hinge (Left, Right, Back walls)
    #    Front wall (Y=0) is raised to 19.4mm for integrated HMI controls — NO hinge station on front wall.
    slot_w = FOLD_HINGE_SLOT_W
    slot_h = FOLD_HINGE_SLOT_H
    sleeve_d = FOLD_HINGE_SLEEVE_D  # 15.0mm == rail_w
    slot_z0 = (FOLD_HINGE_WALL_H - slot_h) / 2.0  # 1.05mm solid floor, 1.05mm solid ceiling

    import params as _pd_h
    _det_d = (8.10 / 2.0 - _pd_h.FOLD_HINGE_LATCH_GAP / 2.0) + _pd_h.FOLD_HINGE_DETENT_X  # 12.30mm
    _det_w = _pd_h.FOLD_HINGE_DETENT_W
    _det_sw = slot_w + (2.0 * _pd_h.FOLD_HINGE_DETENT_D)
    slot_tunnel = Part.makeBox(slot_w, sleeve_d + 0.2, slot_h)
    slot_tunnel.translate(App.Vector(-slot_w / 2.0, -0.1, slot_z0))
    detent_notch = Part.makeBox(_det_sw, _det_w, slot_h)
    detent_notch.translate(App.Vector(-_det_sw / 2.0, _det_d - _det_w / 2.0, slot_z0))
    hook_pocket = Part.makeBox(slot_w + 8.0, 21.0, slot_h)
    hook_pocket.translate(App.Vector(-(slot_w + 8.0) / 2.0, sleeve_d, slot_z0))
    slot_cutter = slot_tunnel.fuse([detent_notch, hook_pocket]).removeSplitter()

    hinge_cuts = []
    # Back wall (Y=h) -> cuts in -Y direction
    c_back = slot_cutter.copy()
    c_back.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 180)
    c_back.translate(App.Vector(w / 2.0, h, 0))
    hinge_cuts.append(c_back)

    # Left wall (X=0) -> cuts in +X direction
    c_left = slot_cutter.copy()
    c_left.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -90)
    c_left.translate(App.Vector(0, h / 2.0, 0))
    hinge_cuts.append(c_left)

    # Right wall (X=w) -> cuts in -X direction
    c_right = slot_cutter.copy()
    c_right.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 90)
    c_right.translate(App.Vector(w, h / 2.0, 0))
    hinge_cuts.append(c_right)

    main_shell = main_shell.cut(Part.makeCompound(hinge_cuts)).removeSplitter()

    # 5b. Raised Front HMI Wall (Y=0..8.0mm, Z=0..19.4mm, no hinge station) + Single Rear Divider Wall
    #     Reuses the existing left/right outer frame walls (X=8.0 and X=w-8.0) — no separate inner side walls.
    import params as _p
    enc_wt = _p.BASE_ENC_WALL_T                             # 3.0mm rear divider wall
    enc_in_w = w - 2.0 * thin_rail                          # 230mm @ 256mm bed; 154mm @ 180mm bed
    enc_in_d = _p.BASE_ENC_INNER_D                          # 90.0mm (Y in [8.0, 98.0mm])
    enc_x0 = thin_rail                                      # 8.0mm (inner face of left outer frame wall)
    enc_x1 = w - thin_rail                                  # w - 8.0mm (inner face of right outer frame wall)
    enc_y0 = thin_rail                                      # 8.0mm (inner face of front wall)
    enc_y1 = enc_y0 + enc_in_d                              # 98.0mm
    enc_top_z = panel_z_min                                 # 17.4mm (fuses into underside of top hex deck)

    # Raise front wall straight up to 19.4mm flush with corner pillars and top hex deck
    front_wall_raise = Part.makeBox(w - 2.0 * rail_w, thin_rail, pillar_h - t, App.Vector(rail_w, 0.0, t))
    # Raise Left & Right outer side walls solid up to the deck along the electronics bay (clears P8 pockets)
    side_raise_y1 = (enc_y1 + enc_wt) if w >= 200.0 else (h / 2.0) - 20.0
    left_wall_raise = Part.makeBox(thin_rail, side_raise_y1 - rail_w, enc_top_z - t, App.Vector(0.0, rail_w, t))
    right_wall_raise = Part.makeBox(thin_rail, side_raise_y1 - rail_w, enc_top_z - t, App.Vector(w - thin_rail, rail_w, t))
    # Single rear divider wall spanning between the outer frame walls (Z = 0..17.4mm)
    enc_b_x0 = enc_x0 if w >= 200.0 else 36.0
    enc_b_x1 = enc_x1 if w >= 200.0 else (w - 36.0)
    enc_wall_b = Part.makeBox(enc_b_x1 - enc_b_x0, enc_wt, enc_top_z, App.Vector(enc_b_x0, enc_y1, 0.0))
    main_shell = main_shell.fuse([front_wall_raise, left_wall_raise, right_wall_raise, enc_wall_b]).removeSplitter()

    # Helper for stadium/pill prism cut extruded along +Y
    def _stadium_y(sw, sh, depth_y, r=None):
        if r is None:
            r = min(sw, sh) / 2.0 - 0.02
        r = min(r, sw / 2.0 - 0.02, sh / 2.0 - 0.02)
        k = 1.0 - math.sin(math.pi / 4.0)
        p1, p2 = App.Vector(r, 0, 0), App.Vector(sw - r, 0, 0)
        p3, p4 = App.Vector(sw, r, 0), App.Vector(sw, sh - r, 0)
        p5, p6 = App.Vector(sw - r, sh, 0), App.Vector(r, sh, 0)
        p7, p8 = App.Vector(0, sh - r, 0), App.Vector(0, r, 0)
        wire = Part.Wire([
            Part.makeLine(p1, p2),
            Part.Edge(Part.Arc(p2, App.Vector(sw - r * k, r * k, 0), p3)),
            Part.makeLine(p3, p4),
            Part.Edge(Part.Arc(p4, App.Vector(sw - r * k, sh - r * k, 0), p5)),
            Part.makeLine(p5, p6),
            Part.Edge(Part.Arc(p6, App.Vector(r * k, sh - r * k, 0), p7)),
            Part.makeLine(p7, p8),
            Part.Edge(Part.Arc(p8, App.Vector(r * k, r * k, 0), p1)),
        ])
        b = Part.Face(wire).extrude(App.Vector(0, 0, depth_y))
        b.translate(App.Vector(-sw / 2.0, -sh / 2.0, 0.0))
        b.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), -90)
        return b

    hmi_cuts = []
    cz_hmi = pillar_h / 2.0  # 9.7mm centered vertically inside 19.4mm front wall

    # Front HMI layout (scaled cleanly inside [15, w-15] for both 256mm and 180mm beds)
    if w >= 200.0:
        btn_xs = [63.0, 91.0, 119.0, 147.0]
        btn_r = _p.BUTTON_HOLE_DIA / 2.0  # Ø16.0mm
        pwr_x = 28.0
        led_x = 171.0
        usb_x = 201.0
        usb_w, usb_h = _p.USB_PORT_WIDTH, _p.USB_PORT_HEIGHT  # 30.0 x 10.0mm
    else:
        btn_xs = [45.0, 65.0, 85.0, 105.0]
        btn_r = 7.0  # Ø14.0mm compact fit on 180mm bed
        pwr_x = 24.0
        led_x = 122.0
        usb_x = 141.0
        usb_w, usb_h = 22.0, 9.0

    # 4x Push Button holes + 0.8mm front bezel chamfers
    for bx in btn_xs:
        hmi_cuts.append(Part.makeCylinder(btn_r, thin_rail + 2.0, App.Vector(bx, -1.0, cz_hmi), App.Vector(0, 1, 0)))
        hmi_cuts.append(Part.makeCone(btn_r + 0.8, btn_r, 0.85, App.Vector(bx, -0.05, cz_hmi), App.Vector(0, 1, 0)))

    # Dual USB-C rounded slot
    usb_cut = _stadium_y(usb_w, usb_h, thin_rail + 2.0, r=3.5)
    usb_cut.translate(App.Vector(usb_x, -1.0, cz_hmi))
    hmi_cuts.append(usb_cut)

    # 5mm Status LED hole + bezel chamfer
    led_r = _p.LED_HOLE_DIA / 2.0  # Ø5.3mm
    hmi_cuts.append(Part.makeCylinder(led_r, thin_rail + 2.0, App.Vector(led_x, -1.0, cz_hmi), App.Vector(0, 1, 0)))
    hmi_cuts.append(Part.makeCone(led_r + 0.7, led_r, 0.75, App.Vector(led_x, -0.05, cz_hmi), App.Vector(0, 1, 0)))

    # 5V Power cord entry hole + bezel chamfer
    pwr_r = _p.POWER_CABLE_HOLE_DIA / 2.0  # Ø7.0mm
    hmi_cuts.append(Part.makeCylinder(pwr_r, thin_rail + 2.0, App.Vector(pwr_x, -1.0, cz_hmi), App.Vector(0, 1, 0)))
    hmi_cuts.append(Part.makeCone(pwr_r + 0.8, pwr_r, 0.85, App.Vector(pwr_x, -0.05, cz_hmi), App.Vector(0, 1, 0)))

    # 16x Pill-shaped servo motor wire slots in enclosure REAR wall (matching P11_interface_case.py)
    slot_mw, slot_mh, slot_pitch = 3.6, 11.0, 5.4
    span_x = 15 * slot_pitch
    slot_start_x = (w / 2.0) - (span_x / 2.0)
    for i in range(16):
        scx = slot_start_x + i * slot_pitch
        ms = _stadium_y(slot_mw, slot_mh, enc_wt + 2.0, r=slot_mw / 2.0 - 0.02)
        ms.translate(App.Vector(scx, enc_y1 - 1.0, 10.5))  # Z = 5.0..16.0mm (1.4mm solid below deck)
        hmi_cuts.append(ms)

    # Snap-on bottom electronics cover concealed internal snap pockets (matches P11/P12 mechanism)
    # 4x pockets (2 Left wall, 2 Right wall) recessed 1.2mm into the 8.0mm outer frame walls.
    leg_ys = [30.0, 72.0] if w >= 200.0 else [28.0, 52.0]  # Clears corner pillars & 180mm P8 pockets
    pkt_w_y = 12.0
    pkt_depth = 1.2
    pkt_z_bot = 4.2
    pkt_catch_h = 2.4
    pkt_ramp_h = 1.2  # 45 deg upper ramp (self-supporting in print orientation)
    for ly in leg_ys:
        # Left wall (X=8.0 inner face, cuts -X into wall)
        p_l = Part.Face(Part.makePolygon([
            App.Vector(enc_x0 + 0.2, ly - pkt_w_y / 2.0, pkt_z_bot),
            App.Vector(enc_x0 - pkt_depth, ly - pkt_w_y / 2.0, pkt_z_bot),
            App.Vector(enc_x0 - pkt_depth, ly - pkt_w_y / 2.0, pkt_z_bot + pkt_catch_h),
            App.Vector(enc_x0 + 0.2, ly - pkt_w_y / 2.0, pkt_z_bot + pkt_catch_h + pkt_ramp_h),
            App.Vector(enc_x0 + 0.2, ly - pkt_w_y / 2.0, pkt_z_bot),
        ])).extrude(App.Vector(0, pkt_w_y, 0))
        # Right wall (X=w-8.0 inner face, cuts +X into wall)
        p_r = Part.Face(Part.makePolygon([
            App.Vector(enc_x1 - 0.2, ly - pkt_w_y / 2.0, pkt_z_bot),
            App.Vector(enc_x1 + pkt_depth, ly - pkt_w_y / 2.0, pkt_z_bot),
            App.Vector(enc_x1 + pkt_depth, ly - pkt_w_y / 2.0, pkt_z_bot + pkt_catch_h),
            App.Vector(enc_x1 - 0.2, ly - pkt_w_y / 2.0, pkt_z_bot + pkt_catch_h + pkt_ramp_h),
            App.Vector(enc_x1 - 0.2, ly - pkt_w_y / 2.0, pkt_z_bot),
        ])).extrude(App.Vector(0, pkt_w_y, 0))
        hmi_cuts.extend([p_l, p_r])

    # Front bottom thumbnail pry notch to pop open the electronics cover easily
    hmi_cuts.append(Part.makeBox(14.0, 3.0, 1.8, App.Vector((w / 2.0) - 7.0, enc_y0 - 1.5, -0.1)))

    main_shell = main_shell.cut(Part.makeCompound(hmi_cuts)).removeSplitter()

    # 7b. Flush Wall-Top Push-Through Wire Tunnel (Z=8.1..16.0mm, above P8 hinges, rear cavity walls)
    #     Runs along Left, Back, and Right walls behind the electronics bay, stopping clear of the
    #     rear corner Ø3.5mm countersunk mounting holes so screw bosses stay 100% solid.
    _tw_w   = _p.WIRE_TUNNEL_WIDTH    # 8.0mm
    _tw_bw  = _p.WIRE_TUNNEL_BORE_W   # 5.2mm
    _tw_bh  = _p.WIRE_TUNNEL_BORE_H   # 6.5mm
    _tw_z0  = _p.WIRE_TUNNEL_Z0       # 8.1mm
    _tw_z1  = _p.WIRE_TUNNEL_TOP_Z    # 16.0mm
    _tp_w   = _p.WIRE_TUNNEL_PORT_W   # 12.0mm
    _tp_h   = _p.WIRE_TUNNEL_PORT_H   # 5.0mm
    _tw_h   = _tw_z1 - _tw_z0         # 7.9mm
    _y_tun0 = side_raise_y1           # Starts cleanly where raised electronics wall ends

    _p7_rails = [
        Part.makeBox(_tw_w, (h - rail_w) - _y_tun0, _tw_h, App.Vector(0.0, _y_tun0, _tw_z0)),
        Part.makeBox(_tw_w, (h - rail_w) - _y_tun0, _tw_h, App.Vector(w - _tw_w, _y_tun0, _tw_z0)),
        Part.makeBox(w - 2.0 * rail_w, _tw_w, _tw_h, App.Vector(rail_w, h - _tw_w, _tw_z0)),
    ]
    main_shell = main_shell.fuse(_p7_rails).removeSplitter()

    def _peaked_bore_x(x0, x1, y_center):
        hb = _tw_bw / 2.0
        z_bot = _tw_z0
        z_top = z_bot + _tw_bh
        z_sh = z_top - (hb - 0.8)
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
        hb = _tw_bw / 2.0
        z_bot = _tw_z0
        z_top = z_bot + _tw_bh
        z_sh = z_top - (hb - 0.8)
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

    _p7_tw_cuts = [
        # Straight bores opening cleanly at the rear corner pillars (clears Ø3.5mm corner screw holes)
        _peaked_bore_y(_y_tun0 - 0.5, h - rail_w + 0.5, _tw_w / 2.0),
        _peaked_bore_y(_y_tun0 - 0.5, h - rail_w + 0.5, w - (_tw_w / 2.0)),
        _peaked_bore_x(rail_w - 0.5, w - rail_w + 0.5, h - (_tw_w / 2.0)),
    ]
    # Universal low P8-flanking transfer ports (8.0x5.3mm, Z=1.4..6.7mm, 42.4mm²) + internal drop chutes
    # (removed centered top 10x6mm ports so upper wall stays solid & clean)
    _lz0 = _p.AXLE_TUNNEL_Z0
    _lh  = _p.AXLE_TUNNEL_Z1 - _p.AXLE_TUNNEL_Z0  # 5.3mm
    _p7_tw_cuts.append(Part.makeBox(thin_rail + 1.0, 8.0, _lh, App.Vector(-0.5, (h / 2.0) + 20.0, _lz0)))
    _p7_tw_cuts.append(Part.makeBox(_tw_bw, 8.0, 9.2, App.Vector((_tw_w / 2.0) - _tw_bw / 2.0, (h / 2.0) + 20.0, _lz0)))
    _p7_tw_cuts.append(Part.makeBox(thin_rail + 1.0, 8.0, _lh, App.Vector(w - thin_rail - 0.5, (h / 2.0) + 20.0, _lz0)))
    _p7_tw_cuts.append(Part.makeBox(_tw_bw, 8.0, 9.2, App.Vector((w - _tw_w / 2.0) - _tw_bw / 2.0, (h / 2.0) + 20.0, _lz0)))
    _p7_tw_cuts.append(Part.makeBox(8.0, thin_rail + 1.0, _lh, App.Vector((w / 2.0) - 28.0, h - thin_rail - 0.5, _lz0)))
    _p7_tw_cuts.append(Part.makeBox(8.0, _tw_bw, 9.2, App.Vector((w / 2.0) - 28.0, (h - _tw_w / 2.0) - _tw_bw / 2.0, _lz0)))
    _p7_tw_cuts.append(Part.makeBox(8.0, thin_rail + 1.0, _lh, App.Vector((w / 2.0) + 20.0, h - thin_rail - 0.5, _lz0)))
    _p7_tw_cuts.append(Part.makeBox(8.0, _tw_bw, 9.2, App.Vector((w / 2.0) + 20.0, (h - _tw_w / 2.0) - _tw_bw / 2.0, _lz0)))

    main_shell = main_shell.cut(Part.makeCompound(_p7_tw_cuts)).removeSplitter()

    # 8. Smooth rounded outer vertical corner fillets (R=3.0mm on all 4 outer corners)
    corner_trims = []
    for cx, cy in [(0, 0), (w, 0), (w, h), (0, h)]:
        bx = -3.0 if cx == 0 else cx - 3.0
        by = -3.0 if cy == 0 else cy - 3.0
        ax = 3.0 if cx == 0 else cx - 3.0
        ay = 3.0 if cy == 0 else cy - 3.0
        c_box = Part.makeBox(6.0, 6.0, pillar_h + 2.0)
        c_box.translate(App.Vector(bx, by, -1.0))
        c_cyl = Part.makeCylinder(3.0, pillar_h + 2.0, App.Vector(ax, ay, -1.0))
        corner_trims.append(c_box.cut(c_cyl))

    main_shell = main_shell.cut(Part.makeCompound(corner_trims)).removeSplitter()

    # 9. Smooth 0.6mm top perimeter reveal chamfer (snag-free edges against cloth & hands)
    try:
        top_edges = [
            e for e in main_shell.Edges
            if abs(e.BoundBox.ZMin - pillar_h) < 0.02
            and abs(e.BoundBox.ZMax - pillar_h) < 0.02
            and e.Length > 10.0
            and (
                abs(e.BoundBox.XMin) < 0.05 or abs(e.BoundBox.XMax - w) < 0.05
                or abs(e.BoundBox.YMin) < 0.05 or abs(e.BoundBox.YMax - h) < 0.05
            )
        ]
        if top_edges:
            cand = main_shell.makeChamfer(0.6, top_edges)
            if cand.isValid() and len(cand.Solids) == 1:
                main_shell = cand.removeSplitter()
    except Exception:
        pass

    # 10. Elephant's Foot Relief Chamfer along bottom outer edges (0.4mm)
    try:
        base_edges = [
            e for e in main_shell.Edges
            if abs(e.BoundBox.ZMin) < 0.001 and abs(e.BoundBox.ZMax) < 0.001 and e.Length > 10.0
        ]
        if base_edges:
            main_shell = main_shell.makeChamfer(ELEPHANTS_FOOT_CHAMFER, base_edges)
            main_shell = main_shell.removeSplitter()
    except Exception as e:
        print(f"Warning: Elephant foot chamfer skipped on base module: {e}")

    # Export STEP and STL (skip when imported by interactive GUI macro)
    if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
        stem = export_stem("base_module")
        step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
        stl_path  = os.path.join(EXPORT_DIR, f"{stem}.stl")
        os.makedirs(EXPORT_DIR, exist_ok=True)
        main_shell.exportStep(step_path)
        main_shell.exportStl(stl_path)
        print(f"Exported to {step_path} and {stl_path}")
    return main_shell

def main():
    doc = App.newDocument("BaseModule")
    shape = construct_base_module()
    feature = doc.addObject("Part::Feature", "BaseModule")
    feature.Shape = shape

main()
