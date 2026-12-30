"""
motorized_flap.py — Monolithic Active Folding Flap with Symmetrical Dual-Ended Square Torque Sockets
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.
"""

import os
import sys
import math
import FreeCAD as App
import Part

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from params import (
    PIVOT_Z,
    DRIVE_SHAFT_DIAMETER,
    SQUARE_DRIVE_SIZE,
    SQUARE_DRIVE_BASE_SIZE,
    SQUARE_DRIVE_TIP_SIZE,
    SQUARE_DRIVE_SOCKET_DEPTH,
    SQUARE_DRIVE_CORNER_CLIP,
    TEXTURE_HEIGHT,
    HOLE_CHAMFER,
    ACCENT_BEVEL_DEPTH,
    EXPORT_DIR,
    export_stem,
)

def make_diamond_square_wire(size_af, center_x, center_z, y_pos):
    """Generates a 45°-rotated diamond square wire in the XZ plane (self-supporting FDM roof)."""
    r = (size_af / 2.0) * math.sqrt(2.0)
    pts = [
        App.Vector(center_x + r, y_pos, center_z),
        App.Vector(center_x,     y_pos, center_z + r),
        App.Vector(center_x - r, y_pos, center_z),
        App.Vector(center_x,     y_pos, center_z - r),
        App.Vector(center_x + r, y_pos, center_z),
    ]
    return Part.makePolygon(pts)

def make_tapered_diamond_peg(y_start, direction, straight_len, taper_len, pivot_z):
    """Builds a corner-relieved 45° diamond tapered square peg with a 45° nose chamfer."""
    chamf_len = 1.0
    y_taper_start = y_start + direction * straight_len
    y_chamf_start = y_taper_start + direction * (taper_len - chamf_len)
    y_tip = y_taper_start + direction * taper_len

    parts = []
    if straight_len > 0.0:
        w0 = make_diamond_square_wire(SQUARE_DRIVE_BASE_SIZE, 0, pivot_z, y_start)
        parts.append(Part.Face(w0).extrude(App.Vector(0, direction * straight_len, 0)))

    taper_body = Part.makeLoft([
        make_diamond_square_wire(SQUARE_DRIVE_BASE_SIZE, 0, pivot_z, y_taper_start),
        make_diamond_square_wire(SQUARE_DRIVE_TIP_SIZE, 0, pivot_z, y_chamf_start),
    ], True, True)
    nose_chamf = Part.makeLoft([
        make_diamond_square_wire(SQUARE_DRIVE_TIP_SIZE, 0, pivot_z, y_chamf_start),
        make_diamond_square_wire(SQUARE_DRIVE_TIP_SIZE - 1.6, 0, pivot_z, y_tip),
    ], True, True)
    parts.extend([taper_body, nose_chamf])

    peg = parts[0]
    for p in parts[1:]:
        peg = peg.fuse(p)
    peg = peg.removeSplitter()

    # Clip the 4 sharp outer corners slightly so FDM seam blobs never bind in socket corners
    r_clip = (SQUARE_DRIVE_BASE_SIZE / 2.0) * math.sqrt(2.0) - SQUARE_DRIVE_CORNER_CLIP
    total_len = straight_len + taper_len
    clip_cyl = Part.makeCylinder(
        r_clip,
        total_len + 0.2,
        App.Vector(0, y_start - direction * 0.1, pivot_z),
        App.Vector(0, direction, 0),
    )
    return peg.common(clip_cyl).removeSplitter()

def construct_motorized_flap():
    """
    Constructs the Active Folding Flap (Part 7) with smooth under-flap axle gusset transition.
    Features:
      1. Solid cylindrical drive axle (Ø12.8mm) centered at Z_pivot=15.0mm spanning Y=18.0 to 150.0mm.
      2. Smooth under-flap structural reinforcing gusset blending axle into blade.
      3. Driven Top End (Y=150.0mm): extended male 45° diamond tapered square peg (6.35 -> 5.90mm, 9.8mm long:
         2.0mm free span + 7.8mm tapered engagement) mating into the P3 female through-socket servo adapter.
         Includes a 1.0mm x 45° conical root shoulder inside the axle gap for bending/shear strength.
      4. Output Bottom End (Y=18.0mm): 6.50mm 45° diamond female square socket (14.0mm deep) transmitting column torque via drive_coupler.
      5. Full-size blade with organic circular cutouts (~45% mass reduction) and diamond micro-grip knurling matching follower_flap.
    """
    import params
    w = params.PANEL_WIDTH
    h = params.PANEL_HEIGHT
    t = params.PADDLE_THICKNESS                  # 2.0mm
    pivot_z = PIVOT_Z                            # 15.00mm (hinge axle centerline, submerged under v2 tabletop)
    shaft_r = DRIVE_SHAFT_DIAMETER / 2.0         # 6.40mm
    top_z = params.BASE_PANEL_THICKNESS          # 28.00mm (v2 flat tabletop: coplanar with P1, P4, P5, P7)
    panel_z_min = top_z - t                      # 26.00mm
    gap_axial = 0.5
    gap_radial = 0.5

    knuckle_r = shaft_r + 3.0                    # 9.40mm

    # Full Frame Coverage Span: Covers frame top deck from Y=0.5 to Y=219.5mm (219.0mm length)
    y_min_blade = gap_axial                       # 0.5mm
    y_max_blade = h - gap_axial                   # 219.5mm
    total_blade_len = y_max_blade - y_min_blade   # 219.0mm

    # v2 Knuckle-Hidden Socket Layout:
    # Bottom axle end sits inside P1's closed 360° ring (Y=0..15mm) so the entire visible axle is flat!
    y_axle_bot = gap_axial                        # 0.5mm (inside Y=0..15mm bottom ring)
    y_ring_bot = 15.0                             # Bottom ring inner face
    y_knuckle_bot = 30.0                          # 15mm hinge-neck relief so End A slides through bottom ring on install
    y_knuckle_mot_top = h - 77.0 - gap_axial     # 142.5mm
    mid_len = y_knuckle_mot_top - y_knuckle_bot  # 112.5mm (256mm) / 47.2mm (180mm)

    x_wing_start = knuckle_r + gap_radial        # 9.9mm
    x_max = w - gap_axial                        # 219.5mm
    full_wing_w = x_max - x_wing_start           # 209.6mm

    # Motor module notch boundary (motor housing spans X in [-24.0, 48.0mm], Y in [150.0, 220.0mm])
    # Inner notch clearance at X = 50.5mm (giving 100% collision-free kinematic rotation clearance)
    x_mot_notch = 50.5

    # 1. Main outer slab spanning X in [x_wing_start, x_max], Y in [y_min_blade, y_max_blade]
    slab_base = Part.makeBox(full_wing_w, total_blade_len, t)
    slab_base.translate(App.Vector(x_wing_start, y_min_blade, panel_z_min))

    # Cut away the motor module notch from slab_base: X in [x_wing_start - 1.0, x_mot_notch], Y in [142.5, 220.5]
    cut_motor_bay = Part.makeBox(x_mot_notch - x_wing_start + 1.0, (h - 70.0 - gap_axial) + 72.0, t + 2.0)
    cut_motor_bay.translate(App.Vector(x_wing_start - 0.5, y_knuckle_mot_top, panel_z_min - 1.0))
    slab_outer = slab_base.cut(cut_motor_bay)

    # 2. Hinge extension between knuckles spanning Y in [16.0, 149.5mm], X in [0.0, 9.9mm]
    slab_hinge = Part.makeBox(x_wing_start, mid_len, t)
    slab_hinge.translate(App.Vector(0.0, y_knuckle_bot, panel_z_min))

    blade = slab_outer.fuse(slab_hinge).removeSplitter()

    scale_geo = min(full_wing_w, total_blade_len) / 200.0
    outer_r = 16.0 * scale_geo

    # Outer corner fillets (large rounded outer corners to cut high-r^2 tip mass)
    corner_box1 = Part.makeBox(outer_r, outer_r, t + 2.0)
    corner_box1.translate(App.Vector(x_max - outer_r, y_min_blade, panel_z_min - 1.0))
    corner_cyl1 = Part.makeCylinder(outer_r, t + 2.0, App.Vector(x_max - outer_r, y_min_blade + outer_r, panel_z_min - 1.0))
    corner_trim1 = corner_box1.cut(corner_cyl1)

    corner_box2 = Part.makeBox(outer_r, outer_r, t + 2.0)
    corner_box2.translate(App.Vector(x_max - outer_r, y_max_blade - outer_r, panel_z_min - 1.0))
    corner_cyl2 = Part.makeCylinder(outer_r, t + 2.0, App.Vector(x_max - outer_r, y_max_blade - outer_r, panel_z_min - 1.0))
    corner_trim2 = corner_box2.cut(corner_cyl2)

    blade = blade.cut(Part.makeCompound([corner_trim1, corner_trim2])).removeSplitter()

    # No extra horizontal notch into the blade: x_wing_start (9.90mm) already provides
    # 3.50mm clearance from the axle surface (0.45mm rotating + 2.55mm ring wall + 0.50mm air gap).
    # Axial slide-in relief is preserved along the shaft (slab_hinge spans Y=30.0..y_knuckle_mot_top).

    # 3. Uniform full-thickness edge (no recessed perimeter shadow bevel)
    flap = blade

    # 4. Continuous Full Cylindrical Drive Axle (Ø12.8mm spanning Y=0.5 inside bottom ring to top knuckle Y=150.0mm)
    axle_top_y = h - 70.0  # 150.0mm (6.3mm axial clearance from knuckle face at 150.5mm to adapter flange at Y=156.3mm)
    axle_mid_full = Part.makeCylinder(shaft_r, axle_top_y - y_axle_bot, App.Vector(0, y_axle_bot, pivot_z), App.Vector(0, 1, 0))
    flap = flap.fuse(axle_mid_full).removeSplitter()

    # 4b. Gradual under-flap structural web/gusset bridging the full Ø12.8mm axle (Z=15..21.4mm)
    #     up to the underside of the flush Z=26.0mm blade (prints cleanly upside down with zero blade support).
    scale_geo = min(full_wing_w, total_blade_len) / 200.0
    border_w = 8.0 * scale_geo
    g_x_end = x_wing_start + border_w                          # 17.9mm (256mm) / 15.7mm (180mm)
    gusset_pts = [
        App.Vector(0.0, y_knuckle_bot, top_z),
        App.Vector(0.0, y_knuckle_bot, pivot_z),
        App.Vector(shaft_r, y_knuckle_bot, pivot_z),
        App.Vector(g_x_end, y_knuckle_bot, panel_z_min),
        App.Vector(g_x_end, y_knuckle_bot, top_z),
        App.Vector(0.0, y_knuckle_bot, top_z),
    ]
    gusset = Part.Face(Part.makePolygon(gusset_pts)).extrude(App.Vector(0, mid_len, 0))
    flap = flap.fuse(gusset).removeSplitter()

    # 5. Knuckle-Hidden Female 45° Diamond Socket (Y=0.5..11.5mm) + Ø8.6mm Snap-Barb Catch Pocket (Y=11.5..15.0mm)
    #    100% enclosed inside P1's closed 360° bottom ring (Y=0..15mm) for maximum torque & split resistance.
    socket_d = 11.0
    catch_d = 3.5
    catch_r = 4.30  # Opens 1.05mm snap ledge beyond 3.25mm diamond flats while keeping >=1.80mm outer axle wall
    sq_bot_wire = make_diamond_square_wire(SQUARE_DRIVE_SIZE, 0, pivot_z, y_axle_bot - 0.1)
    sq_bot_cutter = Part.Face(sq_bot_wire).extrude(App.Vector(0, socket_d + 0.1, 0))
    sq_bot_bevel = Part.makeLoft([
        make_diamond_square_wire(SQUARE_DRIVE_SIZE + 1.6, 0, pivot_z, y_axle_bot - 0.1),
        make_diamond_square_wire(SQUARE_DRIVE_SIZE, 0, pivot_z, y_axle_bot + 0.8),
    ], True, True)
    sq_bot_catch = Part.makeCylinder(
        catch_r, catch_d, App.Vector(0, y_axle_bot + socket_d, pivot_z), App.Vector(0, 1, 0)
    )

    flap = flap.cut(Part.makeCompound([sq_bot_cutter, sq_bot_bevel, sq_bot_catch])).removeSplitter()

    # 5a. Keep the entire axle full 360° (top tangent at Z = top_z = 21.40mm matches blade top face).
    #     Zero trim needed: full strength, zero wobble, and prints flat upside down with zero blade supports.

    # 5b. Driven Top End (Y=150.0mm): Extended Male 45° Diamond Tapered Square Peg (9.8mm total:
    #     2.0mm free span across flap-to-adapter gap + 7.8mm tapered engagement into P3 female through-socket,
    #     stopping at Y=159.8mm to clear the center horn screw head & rear relief at Y>=161.2mm).
    r_peg_clip = (SQUARE_DRIVE_BASE_SIZE / 2.0) * math.sqrt(2.0) - SQUARE_DRIVE_CORNER_CLIP
    root_cone_h = 1.0  # Stays inside Y in [150.0, 151.0mm], clear of P3 front face at Y=152.0mm
    root_cone = Part.makeCone(r_peg_clip + root_cone_h, r_peg_clip, root_cone_h, App.Vector(0, axle_top_y, pivot_z), App.Vector(0, 1, 0))
    top_male_peg = make_tapered_diamond_peg(axle_top_y, 1.0, 2.0, 7.8, pivot_z)
    flap = flap.fuse([root_cone, top_male_peg]).removeSplitter()

    # 6. Aerospace Hexagonal Truss Lattice (~65% blade area cutout, 5mm ribs, 8mm solid border)
    #    Clips cleanly against the inset blade boundary so perimeter, hinge spine, and motor-bay border stay solid.
    scale_geo = min(full_wing_w, total_blade_len) / 200.0
    hex_r = 15.0 * scale_geo       # Circumradius (~26mm flat-to-flat on 256mm bed)
    rib_w = 5.0 * scale_geo        # Solid rib width between adjacent hex cells
    border_w = 8.0 * scale_geo     # Solid perimeter / spine / motor-bay frame width

    # Build inner allowed cutout region (blade inset by border_w on all exposed edges, matching rounded outer corners)
    inner_outer = Part.makeBox(full_wing_w - 2 * border_w, total_blade_len - 2 * border_w, t + 2.0)
    inner_outer.translate(App.Vector(x_wing_start + border_w, y_min_blade + border_w, panel_z_min - 1.0))
    inner_r = max(outer_r - border_w, 2.0)
    ib_x = x_max - border_w
    ib_y0 = y_min_blade + border_w
    ib_y1 = y_max_blade - border_w
    ic1 = Part.makeBox(inner_r, inner_r, t + 2.2)
    ic1.translate(App.Vector(ib_x - inner_r, ib_y0, panel_z_min - 1.1))
    icy1 = Part.makeCylinder(inner_r, t + 2.2, App.Vector(ib_x - inner_r, ib_y0 + inner_r, panel_z_min - 1.1))
    ic2 = Part.makeBox(inner_r, inner_r, t + 2.2)
    ic2.translate(App.Vector(ib_x - inner_r, ib_y1 - inner_r, panel_z_min - 1.1))
    icy2 = Part.makeCylinder(inner_r, t + 2.2, App.Vector(ib_x - inner_r, ib_y1 - inner_r, panel_z_min - 1.1))
    inner_outer = inner_outer.cut(Part.makeCompound([ic1.cut(icy1), ic2.cut(icy2)]))
    mot_keepout = Part.makeBox(
        (x_mot_notch + border_w) - (x_wing_start - 1.0),
        (y_max_blade + 1.0) - (y_knuckle_mot_top - border_w),
        t + 4.0,
    )
    mot_keepout.translate(App.Vector(x_wing_start - 1.0, y_knuckle_mot_top - border_w, panel_z_min - 2.0))
    hex_bound = inner_outer.cut(mot_keepout).removeSplitter()

    # Pointy-along-X regular hex grid (staggered honeycombs with exact uniform rib_w)
    col_step = (1.5 * hex_r) + (0.8660254 * rib_w)
    row_step = (math.sqrt(3.0) * hex_r) + rib_w
    hex_corner_r = 3.5 * scale_geo  # Rounded vertical corners on hex cells (reduces stress risers & fabric snagging)

    hex_cutters = []
    min_cell_area = 45.0 * (scale_geo ** 2)
    x_start = x_wing_start + border_w - hex_r
    x_end = x_max - border_w + hex_r
    y_start = y_min_blade + border_w - hex_r
    y_end = y_max_blade - border_w + hex_r

    def _fillet_vertical_edges(shape, target_r):
        v_edges = [
            e for e in shape.Edges
            if abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001
            and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.001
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
        # Fallback: fillet each vertical edge individually if one short clipped edge rejects target_r
        cur = shape
        for r_try in (target_r, target_r * 0.5):
            idx = 0
            while idx < len(cur.Edges):
                e = cur.Edges[idx]
                is_vert = (
                    abs(e.BoundBox.XMin - e.BoundBox.XMax) < 0.001
                    and abs(e.BoundBox.YMin - e.BoundBox.YMax) < 0.001
                    and (e.BoundBox.ZMax - e.BoundBox.ZMin) > 0.5
                )
                if is_vert:
                    try:
                        cand = cur.makeFillet(r_try, [e])
                        if cand.isValid() and cand.Volume > 0:
                            cur = cand
                    except Exception:
                        pass
                idx += 1
            break
        return cur

    col_idx = 0
    cx = x_start
    while cx <= x_end:
        y_off = (row_step / 2.0) if (col_idx % 2 == 1) else 0.0
        cy = y_start + y_off
        while cy <= y_end:
            pts = [
                App.Vector(
                    cx + hex_r * math.cos(math.radians(60 * k)),
                    cy + hex_r * math.sin(math.radians(60 * k)),
                    panel_z_min - 0.5,
                )
                for k in range(6)
            ]
            pts.append(pts[0])
            wire = Part.makePolygon(pts)
            prism = Part.Face(wire).extrude(App.Vector(0, 0, t + 1.0))
            clipped = prism.common(hex_bound)
            if clipped.Volume > min_cell_area * t:
                clipped = _fillet_vertical_edges(clipped, hex_corner_r)
                hex_cutters.append(clipped)
            cy += row_step
        cx += col_step
        col_idx += 1

    if hex_cutters:
        flap = flap.cut(Part.makeCompound(hex_cutters)).removeSplitter()

    # 7. Smooth 2.0mm blade face (no diagonal surface grooves — preserves full bending stiffness)

    # Export STEP and STL
    stem = export_stem("motorized_flap")
    step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
    stl_path  = os.path.join(EXPORT_DIR, f"{stem}.stl")
    os.makedirs(EXPORT_DIR, exist_ok=True)
    flap.exportStep(step_path)
    flap.exportStl(stl_path)
    print(f"Exported to {step_path} and {stl_path}")
    return flap

def main():
    doc = App.ActiveDocument or App.newDocument("MotorizedFlap")
    shape = construct_motorized_flap()
    feature = doc.addObject("Part::Feature", "MotorizedFlap")
    feature.Shape = shape

def export_part():
    main()

export_part()
