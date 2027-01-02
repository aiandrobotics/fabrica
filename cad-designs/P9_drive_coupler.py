"""
drive_coupler.py — Compact v3 1.5mm Gap Drive Coupler Pin (matches P8 FOLD_HINGE_LATCH_GAP)
Parametric FreeCAD Python script for Fabrica Cloth Folding Robot.

Spans the 1.5mm latched gap between adjacent frames and mates directly into the knuckle-hidden
45° diamond sockets inside both closed 360° frame rings:
- Smooth Ø12.6mm center bridge ring (Y in [-1.15, +1.15mm], 2.30mm long).
- Twin tapered male 45° diamond pegs (6.35 -> 5.90mm x 10.5mm, Y in [1.15, 11.65] & [-11.65, -1.15]).
- Total length: 23.30mm (matches FOLD_HINGE_LATCH_GAP = 1.50mm).
"""

import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import FreeCAD as App
import Part
from params import (
    FOLD_HINGE_LATCH_GAP,
    PIVOT_Z,
    DRIVE_SHAFT_DIAMETER,
    SQUARE_DRIVE_BASE_SIZE,
    SQUARE_DRIVE_TIP_SIZE,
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


def make_tapered_diamond_peg(y_start, direction, taper_len, pivot_z):
    """Builds a corner-relieved 45° diamond tapered square peg with a 45° nose chamfer."""
    chamf_len = 1.2
    y_chamf_start = y_start + direction * (taper_len - chamf_len)
    y_tip = y_start + direction * taper_len

    taper_body = Part.makeLoft([
        make_diamond_square_wire(SQUARE_DRIVE_BASE_SIZE, 0, pivot_z, y_start),
        make_diamond_square_wire(SQUARE_DRIVE_TIP_SIZE, 0, pivot_z, y_chamf_start),
    ], True, True)
    nose_chamf = Part.makeLoft([
        make_diamond_square_wire(SQUARE_DRIVE_TIP_SIZE, 0, pivot_z, y_chamf_start),
        make_diamond_square_wire(SQUARE_DRIVE_TIP_SIZE - 2.0, 0, pivot_z, y_tip),
    ], True, True)
    peg = taper_body.fuse(nose_chamf).removeSplitter()

    r_clip = (SQUARE_DRIVE_BASE_SIZE / 2.0) * math.sqrt(2.0) - SQUARE_DRIVE_CORNER_CLIP
    clip_cyl = Part.makeCylinder(
        r_clip,
        taper_len + 0.2,
        App.Vector(0, y_start - direction * 0.1, pivot_z),
        App.Vector(0, direction, 0),
    )
    return peg.common(clip_cyl).removeSplitter()


def construct_drive_coupler():
    """
    Constructs the compact v3 Inter-Module Drive Coupler (23.3mm total length).
    Engages directly into the 11mm knuckle-hidden diamond sockets (Y=0.5..11.5mm inside both rings).
    """
    pivot_z = PIVOT_Z
    gap_half = FOLD_HINGE_LATCH_GAP / 2.0        # 0.75mm (matches P8 1.5mm latched gap)
    ring_enter = 0.4                             # Stops 0.1mm clear of flap axle face at 0.5mm
    spacer_half = gap_half + ring_enter          # 1.15mm (Y in [-1.15, +1.15mm], 2.30mm ring)
    peg_depth = 10.5                             # Seats 10.4mm into 11.0mm socket (0.6mm tip clearance)
    journal_r = (DRIVE_SHAFT_DIAMETER - 0.2) / 2.0  # 6.30mm (Ø12.6mm)
    r_clip = (SQUARE_DRIVE_BASE_SIZE / 2.0) * math.sqrt(2.0) - SQUARE_DRIVE_CORNER_CLIP

    # 1. Compact Ø12.6mm bridge ring spanning the 1.5mm inter-module gap
    spacer = Part.makeCylinder(
        journal_r, spacer_half * 2.0, App.Vector(0, -spacer_half, pivot_z), App.Vector(0, 1, 0)
    )

    # 2. Diamond-matched root flare (stays inside socket bevel mouth with >=0.50mm clearance) & twin male 45° diamond pegs
    flare_h = 0.4
    flare_pos = Part.makeLoft([
        make_diamond_square_wire(7.10, 0, pivot_z, spacer_half),
        make_diamond_square_wire(SQUARE_DRIVE_BASE_SIZE, 0, pivot_z, spacer_half + flare_h),
    ], True, True).common(
        Part.makeCylinder(r_clip + 0.5, flare_h + 0.2, App.Vector(0, spacer_half - 0.1, pivot_z), App.Vector(0, 1, 0))
    )
    flare_neg = Part.makeLoft([
        make_diamond_square_wire(7.10, 0, pivot_z, -spacer_half),
        make_diamond_square_wire(SQUARE_DRIVE_BASE_SIZE, 0, pivot_z, -(spacer_half + flare_h)),
    ], True, True).common(
        Part.makeCylinder(r_clip + 0.5, flare_h + 0.2, App.Vector(0, -spacer_half + 0.1, pivot_z), App.Vector(0, -1, 0))
    )
    peg_pos = make_tapered_diamond_peg(spacer_half, +1, peg_depth, pivot_z)
    peg_neg = make_tapered_diamond_peg(-spacer_half, -1, peg_depth, pivot_z)

    coupler = spacer.fuse([flare_pos, flare_neg, peg_pos, peg_neg]).removeSplitter()

    if os.environ.get("FABRICA_NO_AUTO_EXPORT") != "1":
        os.makedirs(EXPORT_DIR, exist_ok=True)
        stem = export_stem("drive_coupler")
        step_path = os.path.join(EXPORT_DIR, f"{stem}.step")
        stl_path = os.path.join(EXPORT_DIR, f"{stem}.stl")
        coupler.exportStep(step_path)
        coupler.exportStl(stl_path)
        print(f"Exported to {step_path} and {stl_path}")
    return coupler


def export_part():
    doc = App.ActiveDocument or App.newDocument("DriveCoupler")
    shape = construct_drive_coupler()
    obj = doc.addObject("Part::Feature", "DriveCoupler")
    obj.Shape = shape


export_part()
