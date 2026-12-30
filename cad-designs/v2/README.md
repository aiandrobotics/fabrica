# Fabrica CAD Designs — v2 (Flat Seamless Gapless Tabletop)

Experimental v2 architecture iterating on [`../v1/`](../v1/) while keeping `v1/` untouched.

## What's New in v2
- **Flat `28.0 mm` tabletop (`BASE_PANEL_THICKNESS = 28.0`)**: `P7` (`base_module`), `P1` servo housing, `P4` (`motorized_servo_cover`, thickened to `2.2 mm`), and both `2.0 mm` rounded-hex flap blades (`P2`, `P6` at `Z = 26.0..28.0 mm`) are all coplanar at **`Z = 28.0 mm`**.
- **Zero-gap edge-to-edge grid (`MODULE_GAP = 0.0`)**: Modules sit flush against each other using the internal bow-tie double-dovetail `P8_frame_joiner` (`23.0 mm` tall, hidden inside the `26.0 mm` frame / `28.0 mm` base walls).
- **Zero-support flat flap printing**: Flip `P2` / `P6` `180°` upside down — the entire `2.0 mm` blade lies directly on the build plate with zero blade supports.
- **Slimmed `8.0 mm` rails + `15.0 mm` dovetail bosses** on `P1`, `P5`, and `P7`.
- **Right-wall motor wire exit hole** on `P1` (old left hole closed).

## Known Trade-off / Next Step
- Because the MG996R servo body sits at `PIVOT_Z = 15.0 mm` (so the entire motor hides under `Z = 28.0 mm`), the `2.0 mm` blade at `Z = 26.0..28.0 mm` sits `11–13 mm` above the pivot axis.
- **Verified clearance:** `0°`, `90°`, `120°`, and axial slide-in (`-15 mm Y`) are **`0.0000 mm³`** overlap. Beyond `~125°`, the inner edge of the blade meets the `Z = 8.1 mm` hinge pedestal (next v2 refinement: lower the pedestal wall in the swing zone to `Z = 1.5 mm` and/or add a concealed linkage / raised-pivot kinematics).

## Usage
```bash
cd cad-designs/v2
./run.sh export_all              # Exports all 12 parts (256mm & 180mm) into v2/exports/
./run.sh follower_flap.py        # Single part -> v2/exports/
./run.sh assembly                # Full assembly
```

Each version folder (`v1/` and `v2/`) resolves `EXPORT_DIR` relative to its own `params.py`, so running scripts in `v1/` writes to `v1/exports/` and running scripts in `v2/` writes to `v2/exports/`.
