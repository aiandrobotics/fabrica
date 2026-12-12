"""
Fabrica Cloth Folding Robot - Interface Control Faceplate (Consumer-Grade Top Deck)
Part of Phase 5: Interface Module & Electronics Enclosure.

Print Orientation:
  - Flip 180 deg (top face down on PEI build plate) so cantilever snap legs and alignment ribs
    print vertically upward with zero supports and a crisp textured consumer finish.

Features:
1. Sleek Beveled Top Deck (140.0 x 120.0 x 3.2 mm, assembled Z = 44.0..47.2 mm):
   - R = 12.0 mm vertical corners matching lower chassis.
   - 1.5 mm x 45 deg outer top crown bevel (self-supporting when printed face-down).
   - 0.5 mm x 45 deg underside outer chamfer pairing with chassis bevel for a crisp shadow reveal seam.
2. Hidden Internal Snap-Fit Retention & 4-Sided Perimeter Register Lip:
   - 4x Cantilever snap legs (2 Front, 2 Rear @ X = 35, 105 mm) with 30 deg ramped detent beads
     engaging concealed internal chassis pockets (zero exterior holes!).
   - Continuous Left/Right + Front/Rear center alignment ribs (0.25 mm sliding clearance).
3. Minimalist Consumer HMI Control Deck:
   - 4x inline Ø16.0 mm tactile push button cutouts (30.0 mm pitch @ Y = 46.0 mm) with 0.8 mm bezel chamfers,
     framed by a recessed pill-shaped control track groove (1.2 mm wide x 0.6 mm deep).
   - Centered 5 mm Status LED Snap-In Captive Holder (@ X = 70.0, Y = 86.0 mm):
     Ø5.3 mm dome pass-through + 1.0 mm top bevel + concentric halo groove (Ø12.0..14.4 mm) +
     underside 4-petal flexible snap-in collet with 45 deg inward retention barbs that click-lock
     a standard 5 mm LED flange so it cannot push out the top or fall back down.
   - Clean architectural divider groove separating the status indicator zone from the button strip.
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


def make_ramped_snap_leg(cx, y_outer_face, z_top, width_x, leg_t, reach_z, bead_out, bead_z_bot, bead_h, direction):
    """
    Constructs a cantilever snap leg with an outward ramped detent bead.
    direction = -1 for Front leg (bead protrudes toward -Y into front wall pocket)
    direction = +1 for Rear leg (bead protrudes toward +Y into rear wall pocket)
    y_outer_face is the outward-facing surface of the leg (at inner_wall +/- clearance).
    """
    # Main vertical cantilever leg
    y_in = y_outer_face - leg_t * direction
    y_min = min(y_outer_face, y_in)
    leg = Part.makeBox(width_x, leg_t, reach_z + 0.5, App.Vector(cx - width_x / 2.0, y_min, z_top - reach_z))

    # Outward detent bead with 45 deg bottom lead-in ramp for effortless hand snap-in
    ramp_h = bead_out  # 45 deg lead-in ramp
    y_tip = y_outer_face + bead_out * direction
    y_base = y_outer_face - 0.1 * direction  # overlap into leg for watertight fuse

    pts = [
        App.Vector(cx - width_x / 2.0, y_base, bead_z_bot - ramp_h),
        App.Vector(cx - width_x / 2.0, y_tip, bead_z_bot),
        App.Vector(cx - width_x / 2.0, y_tip, bead_z_bot + bead_h),
        App.Vector(cx - width_x / 2.0, y_base, bead_z_bot + bead_h),
        App.Vector(cx - width_x / 2.0, y_base, bead_z_bot - ramp_h),
    ]
    bead = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(width_x, 0, 0))
    return leg.fuse(bead).removeSplitter()


def construct_interface_panel():
    """
    Constructs the consumer-grade top control faceplate with beveled crown,
    hidden internal snap-fit legs, recessed pill button track, and halo status LED window.
    """
    w = params.INTERFACE_PANEL_WIDTH     # 140.0 mm
    d = params.INTERFACE_PANEL_HEIGHT    # 120.0 mm
    t_panel = params.INTERFACE_PANEL_THICK  # 3.2 mm
    h_case = params.INTERFACE_CASE_HEIGHT   # 44.0 mm
    wall_t = params.INTERFACE_WALL_THICK    # 3.5 mm
    corner_r = params.INTERFACE_CORNER_R    # 12.0 mm
    z_top = h_case + t_panel                # 47.2 mm

    # 1. Sculpted Top Deck with Crown Bevel & Shadow Reveal Edge:
    deck = make_rounded_box(w, d, t_panel, corner_r)
    deck.translate(App.Vector(0, 0, h_case))
    try:
        top_edges = [e for e in deck.Edges if abs(e.BoundBox.ZMin - z_top) < 0.01]
        if top_edges:
            deck = deck.makeChamfer(1.5, top_edges)
        bot_edges = [e for e in deck.Edges if abs(e.BoundBox.ZMax - h_case) < 0.01]
        if bot_edges:
            deck = deck.makeChamfer(0.5, bot_edges)
    except Exception as exc:
        print(f"Warning: panel perimeter chamfer skipped: {exc}")

    # 2. 4-Sided Inner Perimeter Alignment Ribs (0.25 mm sliding clearance inside chassis walls):
    rib_t = 1.6
    rib_h = 3.5
    rib_clear = 0.25
    inner_margin = wall_t + rib_clear

    left_rib = Part.makeBox(
        rib_t,
        d - 2.0 * (inner_margin + corner_r),
        rib_h + 0.5,
        App.Vector(inner_margin, inner_margin + corner_r, h_case - rib_h)
    )
    right_rib = Part.makeBox(
        rib_t,
        d - 2.0 * (inner_margin + corner_r),
        rib_h + 0.5,
        App.Vector(w - inner_margin - rib_t, inner_margin + corner_r, h_case - rib_h)
    )
    front_center_rib = Part.makeBox(
        40.0,
        rib_t,
        rib_h + 0.5,
        App.Vector(w / 2.0 - 20.0, inner_margin, h_case - rib_h)
    )
    rear_center_rib = Part.makeBox(
        40.0,
        rib_t,
        rib_h + 0.5,
        App.Vector(w / 2.0 - 20.0, d - inner_margin - rib_t, h_case - rib_h)
    )

    # 3. 4x Hidden Internal Snap-Fit Cantilever Legs (2 Front, 2 Rear @ X = 35, 105 mm):
    # Fits cleanly inside chassis internal pockets (Z = 36.2..39.8 mm, 1.2 mm deep into 3.5 mm wall)
    snap_legs = []
    for sx in [35.0, 105.0]:
        # Front leg: outer face at Y = 3.75 mm, bead protrudes -1.0 mm to Y = 2.75 mm (0.45 mm gap to pocket back)
        snap_legs.append(
            make_ramped_snap_leg(
                cx=sx, y_outer_face=inner_margin, z_top=h_case,
                width_x=10.0, leg_t=1.6, reach_z=8.2,
                bead_out=1.0, bead_z_bot=37.2, bead_h=2.0, direction=-1
            )
        )
        # Rear leg: outer face at Y = 116.25 mm, bead protrudes +1.0 mm to Y = 117.25 mm
        snap_legs.append(
            make_ramped_snap_leg(
                cx=sx, y_outer_face=d - inner_margin, z_top=h_case,
                width_x=10.0, leg_t=1.6, reach_z=8.2,
                bead_out=1.0, bead_z_bot=37.2, bead_h=2.0, direction=+1
            )
        )

    # 3b. Underside 4-Petal Flexible Snap-In Captive Holder for Standard 5 mm LED (@ X = 70.0, Y = 86.0 mm):
    # Prints vertically upward (face-down orientation) with 45 deg self-supporting internal barbs.
    # Locks the Ø5.9 mm LED flange between the Ø5.3 mm upper stop shelf and the 4 flexing snap-barbs.
    led_cx = w / 2.0
    led_y = params.LED_CENTER_Y
    collet_h = 4.8  # extends downward from Z = 44.0 to Z = 39.2 mm
    led_collet_boss = Part.makeCylinder(4.8, collet_h + 0.5, App.Vector(led_cx, led_y, h_case - collet_h))

    deck = deck.fuse(
        Part.makeCompound([left_rib, right_rib, front_center_rib, rear_center_rib, led_collet_boss] + snap_legs)
    ).removeSplitter()

    # 4. 4x Standardized Ø16.0 mm Tactile Push Button Cutouts (30.0 mm pitch @ Y = 46.0 mm):
    btn_r = params.BUTTON_HOLE_DIA / 2.0  # 8.0 mm
    btn_pitch = params.BUTTON_PITCH       # 30.0 mm
    btn_cx = w / 2.0                      # 70.0 mm
    btn_y = params.BUTTON_ROW_Y           # 46.0 mm
    btn_xs = [btn_cx - 1.5 * btn_pitch, btn_cx - 0.5 * btn_pitch, btn_cx + 0.5 * btn_pitch, btn_cx + 1.5 * btn_pitch]

    btn_cuts = []
    for bx in btn_xs:
        cut = Part.makeCylinder(btn_r, t_panel + 2.0, App.Vector(bx, btn_y, h_case - 1.0))
        c_top = Part.makeCone(
            btn_r, btn_r + params.HOLE_CHAMFER, params.HOLE_CHAMFER,
            App.Vector(bx, btn_y, z_top - params.HOLE_CHAMFER)
        )
        btn_cuts.extend([cut, c_top])

    # 5. Recessed Pill-Shaped Control Track Accent Groove framing the 4 buttons (1.2 mm wide x 0.6 mm deep):
    # Generous Ø31.6 mm inner clearance (track_d = 34 mm, concentric with outer buttons) gives ~5 mm visual
    # padding around chunky Ø18-22 mm outer button bezel rings.
    track_w = 124.0
    track_d = 34.0
    track_r = 17.0
    groove_w = 1.2
    groove_depth = 0.6
    track_outer = make_rounded_box(track_w, track_d, groove_depth + 0.2, track_r)
    track_outer.translate(App.Vector(btn_cx - track_w / 2.0, btn_y - track_d / 2.0, z_top - groove_depth))
    track_inner = make_rounded_box(
        track_w - 2.0 * groove_w,
        track_d - 2.0 * groove_w,
        groove_depth + 0.4,
        track_r - groove_w
    )
    track_inner.translate(
        App.Vector(btn_cx - (track_w - 2.0 * groove_w) / 2.0, btn_y - (track_d - 2.0 * groove_w) / 2.0, z_top - groove_depth - 0.1)
    )
    control_track_groove = track_outer.cut(track_inner)

    # 6. Centered 5 mm Status LED Captive Snap-In Bore (@ X = 70.0, Y = 86.0 mm) + Concentric Halo Ring:
    led_r = params.LED_HOLE_DIA / 2.0                # 2.65 mm (Ø5.30 mm dome bore; stops Ø5.9 mm flange)
    led_flange_r = params.LED_FLANGE_POCKET_DIA / 2.0  # 3.15 mm (Ø6.30 mm captive flange pocket)
    led_barb_r = 2.60                                # Ø5.20 mm inward snap-barb apex (locks Ø5.9 mm flange)

    # Top dome pass-through bore (Z = 42.6..47.2 mm -> solid stop shelf at Z = 42.8 mm)
    led_cut = Part.makeCylinder(led_r, t_panel + 2.5, App.Vector(btn_cx, led_y, h_case - 1.5))
    led_c_top = Part.makeCone(
        led_r, led_r + 1.0, 1.0,
        App.Vector(btn_cx, led_y, z_top - 1.0)
    )

    # Captive flange pocket (Z = 41.4..42.8 mm, 1.4 mm tall for standard 1.0 mm LED flange)
    led_pocket = Part.makeCylinder(led_flange_r, 1.5, App.Vector(btn_cx, led_y, 41.35))

    # Self-supporting 45 deg double-bevel internal snap-barb profile (Z = 39.2..41.4 mm):
    # - Upper catch slope (Z = 41.4 -> 40.9 mm): tapers inward from R=3.15 to R=2.60 mm
    # - Lower lead-in cone (Z = 40.9 -> 40.1 mm): tapers outward from R=2.60 to R=3.40 mm for smooth push-in
    # - Entry funnel (Z = 39.0 -> 40.1 mm): R=3.40 mm
    led_barb_upper = Part.makeCone(led_barb_r, led_flange_r, 0.55, App.Vector(btn_cx, led_y, 40.85))
    led_barb_lower = Part.makeCone(3.40, led_barb_r, 0.80, App.Vector(btn_cx, led_y, 40.05))
    led_entry = Part.makeCylinder(3.40, 1.25, App.Vector(btn_cx, led_y, 38.9))

    # 4x Vertical Flex Relief Slots (1.2 mm wide at 0/90/180/270 deg, Z = 39.0..43.2 mm)
    # Allows the 4 collet petals to flex outward when pushing the 5 mm LED in, then click shut behind the flange
    slot_x = Part.makeBox(12.0, 1.2, 4.3, App.Vector(btn_cx - 6.0, led_y - 0.6, 38.9))
    slot_y = Part.makeBox(1.2, 12.0, 4.3, App.Vector(btn_cx - 0.6, led_y - 6.0, 38.9))

    # Concentric decorative halo groove around LED (Ø12.0..14.4 mm x 0.6 mm deep)
    halo_outer = Part.makeCylinder(7.2, groove_depth + 0.2, App.Vector(btn_cx, led_y, z_top - groove_depth))
    halo_inner = Part.makeCylinder(6.0, groove_depth + 0.4, App.Vector(btn_cx, led_y, z_top - groove_depth - 0.1))
    led_halo_groove = halo_outer.cut(halo_inner)

    # 7. Subtle Architectural Divider Groove separating Status LED zone from Button Control Strip:
    divider_groove = make_rounded_box(112.0, 1.0, 0.5 + 0.2, 0.48)
    divider_groove.translate(App.Vector(btn_cx - 56.0, 70.5, z_top - 0.5))

    all_cuts = btn_cuts + [
        control_track_groove,
        led_cut, led_c_top, led_pocket, led_barb_upper, led_barb_lower, led_entry,
        slot_x, slot_y, led_halo_groove, divider_groove
    ]
    deck = deck.cut(Part.makeCompound(all_cuts)).removeSplitter()

    # Export inside construct_* per freecad-project convention
    out_dir = params.EXPORT_DIR
    os.makedirs(out_dir, exist_ok=True)
    stem = params.export_stem("interface_panel")
    step_path = os.path.join(out_dir, f"{stem}.step")
    stl_path = os.path.join(out_dir, f"{stem}.stl")
    for p in (step_path, stl_path):
        if os.path.exists(p):
            os.remove(p)
    deck.exportStep(step_path)
    deck.exportStl(stl_path)

    return deck


construct_controller_panel = construct_interface_panel


def main():
    doc = App.newDocument("InterfacePanelDoc")
    shape = construct_interface_panel()

    print("=== Interface Panel Exported Successfully ===")
    stem = params.export_stem("interface_panel")
    print("STEP:", os.path.join(params.EXPORT_DIR, f"{stem}.step"))
    print("STL:", os.path.join(params.EXPORT_DIR, f"{stem}.stl"))
    print("BoundBox:", shape.BoundBox)
    print(f"Volume: {shape.Volume:.2f} mm3")

    feature = doc.addObject("Part::Feature", "InterfacePanel")
    feature.Shape = shape
    if hasattr(feature, "ViewObject") and feature.ViewObject:
        feature.ViewObject.ShapeColor = (0.94, 0.94, 0.92)  # Matte Warm Off-White Consumer Deck
    return feature


main()
