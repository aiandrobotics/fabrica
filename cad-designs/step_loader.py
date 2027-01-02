"""
step_loader.py — Load pre-exported part STEP files from EXPORT_DIR.

Allows assembly scripts to assemble directly from exported STEP files so
modifying and regenerating a single part is picked up without rebuilding
every part script.
"""

import os
import Part

from params import EXPORT_DIR, export_stem


def load_step(stem):
    """Load a STEP shape by filename stem (without .step) from EXPORT_DIR."""
    path = os.path.join(EXPORT_DIR, f"{stem}.step")
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Missing STEP file: {path}\n"
            f"Export the part first (e.g. ./run.sh <part>.py or ./run.sh export_all)."
        )
    shape = Part.Shape()
    shape.read(path)
    return shape


def load_part_step(part_name, suffix=""):
    """Load a canonical part STEP file using params.export_stem(part_name).

    Examples:
      load_part_step("motorized_frame")          -> P1_motorized_frame_256mm.step
      load_part_step("fold_hinge", suffix="up")  -> P8_fold_hinge_up.step
    """
    stem = export_stem(part_name)
    if suffix:
        stem = f"{stem}_{suffix}"
    return load_step(stem)
