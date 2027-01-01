"""
end_pivot_pin.py — Compact v2 Self-Locking Push-In Diamond End Pivot Pin
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Installs straight from outside the closed 360° frame knuckle ring (Y=0) into the
knuckle-hidden 11mm diamond socket (Y=0.5..11.5mm) + Ø8.6mm inner catch pocket (Y=11.5..15.0mm):
1. Outer End-Cap Head (Ø16.0mm x 2.5mm, Y in [-2.5, 0.0mm]) sitting flush against the outer ring face.
2. Short Ø12.6mm seat collar (Y in [0.0, 0.5mm]) bridging the 0.5mm axial end gap.
3. Split-Prong Male 45° Diamond Peg (6.35 -> 6.00mm, Y in [0.5, 11.5mm] torque section +
   twin snap barbs at Y in [11.9, 14.0mm] that flex inward through the socket and lock behind
   the Y=11.5mm flat shoulder inside the Ø8.6mm catch pocket).
4. Total length: 16.8mm (down from 32.5mm).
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
    SQUARE_DRIVE_BASE_SIZE,
    SQUARE_DRIVE_CORNER_CLIP,
    EXPORT_DIR,
    export_stem,
)


def make_diamond_square_wire(size_af, center_x, center_z, y_pos):
    """Generates a 45°-rotated diamond square wire in the XZ plane."""
    r = (size_af / 2.0) * math.sqrt(2.0)
    pts = [
        App.Vector(center_x + r, y_pos, center_z),
        App.Vector(center_x,     y_pos, center_z + r),
        App.Vector(center_x - r, y_pos, center_z),
        App.Vector(center_x,     y_pos, center_z - r),
        App.Vector(center_x + r, y_pos, center_z),
    ]
    return Part.makePolygon(pts)


def construct_end_pivot_pin():
    pivot_z = PIVOT_Z                  # 15.00mm
    cap_r = 8.0                        # Ø16.0mm outer cap
    cap_thick = 2.5                    # Y in [-2.5, 0.0mm]
    collar_r = (DRIVE_SHAFT_DIAMETER - 0.2) / 2.0  # 6.30mm
    collar_len = 0.5                   # Y in [0.0, 0.5mm]

    y_peg_start = collar_len           # 0.5mm (enters socket)
    y_lock_face = 11.9                 # 0.4mm past the 11.5mm catch ledge for positive click-in
    y_barb_peak = 12.6
    y_peg_tip = 14.3                   # 0.7mm clear of catch pocket back wall at 15.0mm

    # 1. Outer cap head with subtle edge chamfer and +X alignment notch
    cap = Part.makeCylinder(cap_r, cap_thick, App.Vector(0, -cap_thick, pivot_z), App.Vector(0, 1, 0))
    notch = Part.makeBox(1.8, 1.0, 1.2)
    notch.translate(App.Vector(cap_r - 1.2, -cap_thick - 0.2, pivot_z - 0.6))
    cap = cap.cut(notch).removeSplitter()

    # 2. Short collar inside Y=0..0.5mm ring entry
    collar = Part.makeCylinder(collar_r, collar_len, App.Vector(0, 0.0, pivot_z), App.Vector(0, 1, 0))

    # 3. Main male 45° diamond torque peg (Y=0.5..11.9mm)
    r_clip = (SQUARE_DRIVE_BASE_SIZE / 2.0) * math.sqrt(2.0) - SQUARE_DRIVE_CORNER_CLIP
    peg_body = Part.makeLoft([
        make_diamond_square_wire(SQUARE_DRIVE_BASE_SIZE, 0, pivot_z, y_peg_start),
        make_diamond_square_wire(6.00, 0, pivot_z, y_lock_face),
    ], True, True)
    clip_cyl = Part.makeCylinder(r_clip, y_peg_tip + 0.5, App.Vector(0, y_peg_start - 0.1, pivot_z), App.Vector(0, 1, 0))
    peg_body = peg_body.common(clip_cyl).removeSplitter()

    # 4. Twin flat-side snap barbs (at ±45° normals perpendicular to diamond flats; flex symmetrically)
    #    Diamond flat half-width = 3.0mm at Y=11.9mm; catch pocket radius = 4.30mm (Ø8.6mm).
    #    With barb_w=3.0 and peak=3.85mm: outer corner r = sqrt(3.85^2 + 1.5^2) = 4.13mm (0.17mm pocket clearance)
    #    and lock ledge = 0.60mm past the 3.25mm socket flat on each side.
    barb_w = 3.0
    barb_in = 0.0
    barb_peak_out = 3.85
    barb_tip_out = 2.60

    barbs = []
    for side_sign in (+1, -1):
        pts = [
            App.Vector(side_sign * barb_in, y_lock_face, pivot_z - barb_w / 2.0),
            App.Vector(side_sign * barb_peak_out, y_lock_face, pivot_z - barb_w / 2.0),
            App.Vector(side_sign * barb_peak_out, y_barb_peak, pivot_z - barb_w / 2.0),
            App.Vector(side_sign * barb_tip_out, y_peg_tip, pivot_z - barb_w / 2.0),
            App.Vector(side_sign * barb_in, y_peg_tip, pivot_z - barb_w / 2.0),
            App.Vector(side_sign * barb_in, y_lock_face, pivot_z - barb_w / 2.0),
        ]
        b = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 0, barb_w))
        b.rotate(App.Vector(0, 0, pivot_z), App.Vector(0, 1, 0), 45)
        barbs.append(b)

    # Tip core tying the barb roots cleanly to the peg end
    tip_core = Part.makeLoft([
        make_diamond_square_wire(6.00, 0, pivot_z, y_lock_face),
        make_diamond_square_wire(5.00, 0, pivot_z, y_peg_tip),
    ], True, True).common(clip_cyl)

    pin = cap.fuse([collar, peg_body, tip_core] + barbs).removeSplitter()

    # 5. Center split-flex slot rotated 45° so the two opposing barbed prongs flex cleanly inward
    #    Starts at Y=2.0mm (10.6mm cantilever -> ~1.76% peak strain at 0.60mm flex, safe in both PLA & PETG)
    slot_w = 1.6
    slot_y0 = 2.0
    slot = Part.makeBox(slot_w, (y_peg_tip + 0.5) - slot_y0, 12.0)
    slot.translate(App.Vector(-slot_w / 2.0, slot_y0, pivot_z - 6.0))
    slot.rotate(App.Vector(0, 0, pivot_z), App.Vector(0, 1, 0), 45)
    pin = pin.cut(slot).removeSplitter()

    if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
        stem = export_stem("end_pivot_pin")
        step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
        stl_path = os.path.join(EXPORT_DIR, f"{stem}.stl")
        os.makedirs(EXPORT_DIR, exist_ok=True)
        pin.exportStep(step_path)
        pin.exportStl(stl_path)
        print(f"Exported to {step_path} and {stl_path}")
    return pin


def export_part():
    doc = App.ActiveDocument or App.newDocument("EndPivotPin")
    shape = construct_end_pivot_pin()
    obj = doc.addObject("Part::Feature", "EndPivotPin")
    obj.Shape = shape


export_part()
