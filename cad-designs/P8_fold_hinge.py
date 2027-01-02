"""
P8_fold_hinge.py — Broad, Smooth Twin-Pin Telescoping Print-in-Place Fold Hinge
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Slides smoothly into the closed rectangular stations (22.0 x 7.1mm tunnels inside Z=[0.5, 7.6mm])
on all 4 perimeter walls of P1 and P5 — zero screws, zero side ribs/clips, zero extra hardware:
  - Broad, easy-to-print profile: 21.6 x 6.7mm (Ø6.7mm flush knuckles, Ø3.2mm pins in Ø4.1mm bores).
  - Generous print-in-place rotation padding: 0.45mm radial clearance, 0.50mm axial knuckle gap.
  - Operational (pushed full IN): 0mm wall-to-wall gap, completely flush inside Z=[0.7, 7.4mm].
  - Folding (pulled OUT to 40mm): pivot 90° on both captive pins for a true 180° fold
    either UP (clears C1's 19.4mm pillar + C2's 27.2mm motor lid) or DOWN (bottom-to-bottom).
"""

import os
import sys
import FreeCAD as App
import Part

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from params import (
    FOLD_HINGE_WALL_H,
    FOLD_HINGE_SLOT_W,
    FOLD_HINGE_SLOT_H,
    FOLD_HINGE_CLEAR,
    FOLD_HINGE_ARM_LEN,
    FOLD_HINGE_LINK_LEN,
    EXPORT_DIR,
    export_stem,
)

WALL_H        = FOLD_HINGE_WALL_H                            # 8.10mm
Z_PIN         = WALL_H / 2.0                                 # 4.05mm (dead center of wall)

BAR_W         = FOLD_HINGE_SLOT_W - (2.0 * FOLD_HINGE_CLEAR) # 21.60mm
BAR_H         = FOLD_HINGE_SLOT_H - (2.0 * FOLD_HINGE_CLEAR) # 6.70mm
Z_BOT         = Z_PIN - (BAR_H / 2.0)                        # 0.70mm (0.70mm flush margin top & bottom)
Y_HALF        = BAR_W / 2.0                                  # 10.80mm

LINK_LEN      = FOLD_HINGE_LINK_LEN                          # 40.00mm default (UP-fold)
LINK_LEN_UP   = FOLD_HINGE_LINK_LEN                          # 40.00mm (clears 19.4 + 27.2mm UP)
LINK_LEN_DOWN = 8.10                                         # 8.10mm (0.0mm flush bottom-to-bottom DOWN close)
HALF_SPAN     = LINK_LEN / 2.0                               # ±20.00mm
ARM_LEN       = FOLD_HINGE_ARM_LEN                           # 24.50mm sliding arm length per side

# Broad, strong print-in-place hinge barrels (2 joints, flush with 5.60mm BAR_H, Ø3.00mm pin)
BARREL_R      = BAR_H / 2.0                                  # 2.80mm (Ø5.60mm flush with BAR_H)
PIN_R         = 1.50                                         # Ø3.00mm heavy-duty solid captive pin
PIN_RAD_CLEAR = 0.30                                         # 0.30mm radial clearance around pin
PIN_BORE_R    = PIN_R + PIN_RAD_CLEAR                        # Ø3.60mm bore (1.00mm solid outer barrel wall)
AXIAL_GAP     = 1.00                                         # 1.00mm axial padding between knuckles
K_OUT_LEN     = 6.00                                         # Broad outer clevis arm width on each Y side
Y_MID_LEN     = BAR_W - 2.0 * (K_OUT_LEN + AXIAL_GAP)        # 15.60mm wide center bar
Y_MID_START   = -Y_MID_LEN / 2.0                             # -7.80mm


def _make_sliding_arm(side_sign, half_span=HALF_SPAN):
    """Builds a left (-1) or right (+1) C-clevis arm with U-shaped twin outward snap-hook prongs."""
    x_pin = side_sign * half_span
    # Base block spans from x_pin outward 6.2mm (gives 4.0mm knuckle relief + 2.2mm strong crossbar)
    crossbar_end = x_pin + (side_sign * 6.2)
    x_base_0 = min(x_pin, crossbar_end)
    arm_base = Part.makeBox(6.2, BAR_W, BAR_H)
    arm_base.translate(App.Vector(x_base_0, -Y_HALF, Z_BOT))

    # Cut open C-clevis relief behind the center bar's rounded knuckle so it rotates freely UP & DOWN
    rot_clear = 0.65
    relief_depth = BARREL_R + rot_clear   # 4.00mm behind x_pin
    relief_w = BAR_W - (2.0 * K_OUT_LEN)  # 17.60mm
    relief_x = x_pin if side_sign > 0 else (x_pin - relief_depth)
    relief_cut = Part.makeBox(relief_depth + 0.1, relief_w, BAR_H + 1.0)
    relief_cut.translate(App.Vector(relief_x - (0.1 if side_sign > 0 else 0.0), -relief_w / 2.0, Z_BOT - 0.5))
    arm_base = arm_base.cut(relief_cut).removeSplitter()

    # Twin flexible cantilever prongs (kept full 3.20mm thick!) with outer snap hook + FULL-IN detent + pinch tab
    import params as _pd
    prong_t      = 3.20   # Full beam thickness (strong in PLA/PETG, not thinned)
    hook_ledge_x = 18.90  # Flat 90° lock shoulder (positions full Ø5.6mm knuckle outside wall face)
    hook_out_y   = 2.80   # Bigger outward catch overhang per side (Y = ±17.6mm)
    tip_in_y     = 0.80   # Lead-in ramp tip setback
    hook_tip_x   = ARM_LEN  # 24.50mm (front of tapered hook)
    tab_end_x    = ARM_LEN + 5.00  # 29.50mm (+5.0mm finger pinch-tab tail for easy removal)
    det_x        = _pd.FOLD_HINGE_DETENT_X  # 9.00mm from pin -> latches at 1.5mm gap inside sleeve
    det_d        = _pd.FOLD_HINGE_DETENT_D  # 1.00mm outward 45° bidirectional bump
    det_hw       = _pd.FOLD_HINGE_DETENT_W / 2.0  # 1.70mm half-width

    prongs = []
    for y_sign in (+1.0, -1.0):
        y_outer = y_sign * Y_HALF
        y_inner = y_sign * (Y_HALF - prong_t)
        y_hook  = y_sign * (Y_HALF + hook_out_y)
        y_det   = y_sign * (Y_HALF + det_d)
        y_tip   = y_sign * (Y_HALF - tip_in_y)

        x0  = x_pin + (side_sign * 5.2)          # 1.0mm root overlap into crossbar
        xd0 = x_pin + (side_sign * (det_x - det_hw))
        xd1 = x_pin + (side_sign * (det_x - 0.35))
        xd2 = x_pin + (side_sign * (det_x + 0.35))
        xd3 = x_pin + (side_sign * (det_x + det_hw))
        xl  = x_pin + (side_sign * hook_ledge_x) # Flat lock face
        xh  = x_pin + (side_sign * (hook_ledge_x + 0.5))
        xt  = x_pin + (side_sign * hook_tip_x)
        xte = x_pin + (side_sign * tab_end_x)

        pts = [
            App.Vector(x0,  y_inner, Z_BOT),
            App.Vector(xte, y_inner, Z_BOT),
            App.Vector(xte, y_tip,   Z_BOT),
            App.Vector(xt,  y_tip,   Z_BOT),
            App.Vector(xh,  y_hook,  Z_BOT),
            App.Vector(xl,  y_hook,  Z_BOT),
            App.Vector(xl,  y_outer, Z_BOT),
            App.Vector(xd3, y_outer, Z_BOT),
            App.Vector(xd2, y_det,   Z_BOT),
            App.Vector(xd1, y_det,   Z_BOT),
            App.Vector(xd0, y_outer, Z_BOT),
            App.Vector(x0,  y_outer, Z_BOT),
            App.Vector(x0,  y_inner, Z_BOT),
        ]
        if y_sign < 0:
            pts.reverse()
        prong = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 0, BAR_H))
        prongs.append(prong)

    parts = [arm_base] + prongs

    # Dual broad outer clevis knuckles bracketing the center bar
    for y0 in (-Y_HALF, Y_HALF - K_OUT_LEN):
        barrel = Part.makeCylinder(
            BARREL_R, K_OUT_LEN, App.Vector(x_pin, y0, Z_PIN), App.Vector(0, 1, 0)
        )
        parts.append(barrel)

    # Integrated solid captive pin spanning full BAR_W
    pin = Part.makeCylinder(
        PIN_R, BAR_W, App.Vector(x_pin, -Y_HALF, Z_PIN), App.Vector(0, 1, 0)
    )
    parts.append(pin)

    leaf = parts[0]
    for p in parts[1:]:
        leaf = leaf.fuse(p)
    leaf = leaf.removeSplitter()

    # Smooth 1.0mm root fillets at the inner base corners of both prongs (prevents stress cracking)
    root_x = x_pin + (side_sign * 6.2)
    root_y = Y_HALF - prong_t
    try:
        r_edges = [
            e for e in leaf.Edges
            if abs(e.BoundBox.XMin - root_x) < 0.05 and abs(e.BoundBox.XMax - root_x) < 0.05
            and abs(abs(e.BoundBox.YMin) - root_y) < 0.05 and abs(abs(e.BoundBox.YMax) - root_y) < 0.05
            and e.Length > 4.0
        ]
        if r_edges:
            leaf = leaf.makeFillet(1.0, r_edges).removeSplitter()
    except Exception:
        pass

    return leaf


def _make_center_bar(link_len=LINK_LEN):
    """Broad twin-bore center bar (15.6 x 5.6mm) with Ø3.6mm bores and 0.35mm end-rim chamfers."""
    half_span = link_len / 2.0
    bar = Part.makeBox(link_len, Y_MID_LEN, BAR_H)
    bar.translate(App.Vector(-half_span, Y_MID_START, Z_BOT))

    left_barrel = Part.makeCylinder(
        BARREL_R, Y_MID_LEN, App.Vector(-half_span, Y_MID_START, Z_PIN), App.Vector(0, 1, 0)
    )
    right_barrel = Part.makeCylinder(
        BARREL_R, Y_MID_LEN, App.Vector(half_span, Y_MID_START, Z_PIN), App.Vector(0, 1, 0)
    )
    link = bar.fuse([left_barrel, right_barrel]).removeSplitter()

    c = 0.35  # 0.35mm bore-entry & break-free chamfer on both knuckle end faces
    cutters = []
    for px in (-half_span, half_span):
        cutters.append(Part.makeCylinder(
            PIN_BORE_R, Y_MID_LEN + 2.0, App.Vector(px, Y_MID_START - 1.0, Z_PIN), App.Vector(0, 1, 0)
        ))
        cutters.append(Part.makeCone(
            PIN_BORE_R + c, PIN_BORE_R, c + 0.05, App.Vector(px, Y_MID_START - 0.05, Z_PIN), App.Vector(0, 1, 0)
        ))
        cutters.append(Part.makeCone(
            PIN_BORE_R + c, PIN_BORE_R, c + 0.05, App.Vector(px, Y_MID_START + Y_MID_LEN + 0.05, Z_PIN), App.Vector(0, -1, 0)
        ))
    return link.cut(Part.makeCompound(cutters)).removeSplitter()


def construct_fold_hinge(link_len=LINK_LEN):
    """Builds the broad, smooth, easy-rotating twin-pin telescoping print-in-place fold hinge."""
    half_span = link_len / 2.0
    left_arm = _make_sliding_arm(-1, half_span=half_span)
    center_bar = _make_center_bar(link_len=link_len)
    right_arm = _make_sliding_arm(+1, half_span=half_span)
    return Part.makeCompound([left_arm, center_bar, right_arm])


def _export_variant(shape, stem):
    step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
    stl_path = os.path.join(EXPORT_DIR, f"{stem}.stl")
    for p in (step_path, stl_path):
        if os.path.exists(p):
            os.remove(p)
    shape.exportStep(step_path)
    shape.exportStl(stl_path)


def main():
    doc = App.ActiveDocument or App.newDocument("FoldHinge")
    os.makedirs(EXPORT_DIR, exist_ok=True)
    base_stem = export_stem("fold_hinge")

    hinge_up = construct_fold_hinge(LINK_LEN_UP)
    hinge_down = construct_fold_hinge(LINK_LEN_DOWN)

    obj = doc.addObject("Part::Feature", "FoldHingeUp")
    obj.Shape = hinge_up
    if hasattr(obj, "ViewObject") and obj.ViewObject:
        obj.ViewObject.ShapeColor = (0.20, 0.55, 0.90)

    obj_dn = doc.addObject("Part::Feature", "FoldHingeDown")
    obj_dn.Shape = hinge_down
    obj_dn.Placement = App.Placement(App.Vector(0.0, 50.0, 0.0), App.Rotation())
    if hasattr(obj_dn, "ViewObject") and obj_dn.ViewObject:
        obj_dn.ViewObject.ShapeColor = (0.20, 0.78, 0.55)

    doc.recompute()

    _export_variant(hinge_up, f"{base_stem}_up")
    _export_variant(hinge_down, f"{base_stem}_down")
    print(f"Exported UP (L={LINK_LEN_UP:.1f}mm) and DOWN (L={LINK_LEN_DOWN:.1f}mm) fold hinges: {base_stem}_up / {base_stem}_down")


if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
    main()
