# CAD Designs v2 — Mission Specification

## Project Purpose

Design, iterate, and validate the **v2** mechanical architecture for **Fabrica** — an open-source, automated cloth folding robot — while keeping [`../v1/`](../v1/) untouched as the stable baseline.

v2 evolves the grid into a **flat, seamless, gapless tabletop** where stationary bases, servo housings, covers, and active/passive flap blades share a single coplanar top surface at `Z = 28.0 mm`, with modules sitting flush edge-to-edge (`MODULE_GAP = 0.0`).

All CAD assets must be:
- **Printable**: Optimized for standard desktop FDM 3D printers (PLA/PETG) with a default **256 × 256 × 256 mm** build plate volume and scaled **180 × 180 × 180 mm** variant, aiming for zero-support printing on blades (`P2`/`P6` printed upside down flat on the bed) and clean overhangs elsewhere.
- **Seamless & Modular**: Flush edge-to-edge grid joined with concealed internal bow-tie double-dovetail joiners (`P8_frame_joiner`), slimmed `8.0 mm` rails, and `15.0 mm` dovetail bosses.
- **Parametric & Maintainable**: Driven from a single configuration source ([params.py](../params.py)) with automated headless STEP (AP214) and binary STL exports into `v2/exports/`.

## Current v2 Baseline

- **Coplanar Tabletop (`Z = 28.0 mm`)**: `P7` (`base_module`), `P1` servo housing, `P4` (`motorized_servo_cover`, `2.2 mm` thick), and `2.0 mm` rounded-hex flap blades (`P2`, `P6` at `Z = 26.0..28.0 mm`) sit flush at `Z = 28.0 mm`.
- **Zero-Gap Interlocking**: `MODULE_GAP = 0.0` using concealed `23.0 mm`-tall bow-tie `P8_frame_joiner` hidden inside the `26.0 mm` frame / `28.0 mm` base walls.
- **Wiring Update**: Right-wall motor wire exit hole on `P1` (old left hole closed).
- **Verified Clearance**: `0°`, `90°`, `120°`, and axial slide-in (`-15 mm Y`) show `0.0000 mm³` overlap.

## Known Trade-offs / Open Issues

- **Swing limit past `~125°`**: With the MG996R servo body hidden under `Z = 28.0 mm` (`PIVOT_Z = 15.0 mm`), the `2.0 mm` blade sits `11–13 mm` above the pivot axis, causing its inner edge to meet the `Z = 8.1 mm` hinge pedestal beyond `~125°`.

## Ideas & Requirements to Implement

<!-- Add your v2 ideas, goals, and constraints below. -->

- [ ] ...
- [ ] ...
- [ ] ...

## Mechanical Success Criteria

- **Zero Geometric Errors**: 100% of exported STL files pass manifold topology checks (zero non-manifold edges, self-intersections, or open boundaries).
- **Interference-Free Kinematics**: Target full sweep range with `0.0000 mm³` overlap across articulated states and assembly insertion paths.
- **Visual & Analytical Validation**: All modified parts and assemblies pass visual, clearance, and interference checks.
- **Parametric Consistency**: Clean builds across both `256 mm` and `180 mm` build plate targets.
- **Automated Delivery**: Clean STEP and binary STL sets exported via `./run.sh export_all` into `v2/exports/`.
