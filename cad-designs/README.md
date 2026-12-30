# CAD Designs & 3D Printed Models — Fabrica Cloth Folding Robot

This directory contains parametric Python CAD source files (using FreeCAD's Python API), 3D printing assets (STEP / STL), parameter definitions, and assembly models for the **Fabrica Cloth Folding Robot**.

---

## Hardware Modules

| ID | Module / Part | Script | Output Exports (`cad-designs/exports/`) | Description |
|---|---|---|---|---|
| **P1** | **Motorized Chassis Frame** | [`motorized_frame.py`](./motorized_frame.py) | `P1_motorized_frame_256mm.{step,stl}`, `P1_motorized_frame_180mm.{step,stl}` | Active motorized chassis with dual closed knuckles, MG996R servo well, mounting bosses, cable conduit, and snap-cover retention slots. |
| **P2** | **Motorized Folding Flap** | [`motorized_flap.py`](./motorized_flap.py) | `P2_motorized_flap_256mm.{step,stl}`, `P2_motorized_flap_180mm.{step,stl}` | Monolithic active flap with `Ø12.8 mm` drive axle (visible middle flattened flush to `Z = 16.5 mm`, gradual `3.0 → 1.5 mm` under-flap root gusset starting at `X = 5.2 mm`), **extended male `6.35 → 5.90 mm` 45° diamond tapered peg** (`9.8 mm`: `2.0 mm` span + `7.8 mm` engagement, `1.0 mm` conical root shoulder) on the motor end, knuckle-hidden bottom `11.0 mm` `6.50 mm` 45° diamond female socket (`0.8 mm` entry bevel) + `3.5 mm` `Ø8.6 mm` snap-barb catch pocket (`15 mm` hinge-neck relief at `Y = 15..30 mm` for slide-through install), smooth `1.5 mm` blade face (no shadow bevel, no diagonal grooves, hexagonal truss lattice with `5 mm` ribs & `8 mm` solid border, `R = 16 mm` outer corners), and servo clearance notch. |
| **P3** | **Servo Horn Drive Adapter** | [`motorized_servo_adapter.py`](./motorized_servo_adapter.py) | `P3_motorized_servo_adapter.{step,stl}` | `Ø22.0 × 11.8 mm` circular flange with **through-hole `6.50 mm` 45° diamond female socket** (MG996R center horn screw accessible), `Ø8.0 × 2.6 mm` rear relief pocket, `4 × M3` `±9°` arc slots (`5.9 × 4.5 mm` counterbores, `7.3 mm` flange) on `Ø14.0 mm` PCD for aluminum 25T round horns (`M3 × 10–12 mm`), and 12 o'clock alignment tick. |
| **P4** | **Motorized Servo Cover** | [`motorized_servo_cover.py`](./motorized_servo_cover.py) | `P4_motorized_servo_cover.{step,stl}` | Quick-release solid flat snap-cover with dual snap-latch flex tabs, rear alignment pegs, and wire strain-relief notch. |
| **P5** | **Follower Chassis Frame** | [`follower_frame.py`](./follower_frame.py) | `P5_follower_frame_256mm.{step,stl}`, `P5_follower_frame_180mm.{step,stl}` | Passive follower chassis (`220 × 220 × 15 mm`) with dual `Ø13.7 mm` closed bearing knuckles, uniform `Ø13.7 mm` semi-circular axle cradle, 180° fold relief, TPU bumper slots, and sliding dovetail sockets with push-out holes. |
| **P6** | **Follower Folding Flap** | [`follower_flap.py`](./follower_flap.py) | `P6_follower_flap_256mm.{step,stl}`, `P6_follower_flap_180mm.{step,stl}` | Full-size rotating follower flap with `Ø12.8 mm` drive axle (entire visible axle between rings flattened flush to `Z = 16.5 mm`, gradual `3.0 → 1.5 mm` under-flap root gusset starting at `X = 5.2 mm`), dual knuckle-hidden `11.0 mm` `6.50 mm` 45° diamond square sockets (`0.8 mm` entry bevel) + `3.5 mm` `Ø8.6 mm` snap-barb catch pockets (`15 mm` hinge-neck relief at `Y = 15..30 mm` for slide-through install), smooth `1.5 mm` blade face (no shadow bevel, no diagonal grooves), hexagonal truss lattice (`5 mm` ribs, `8 mm` solid border), and `R = 16 mm` outer corners. |
| **P7** | **Base Stationary Chassis** | [`base_module.py`](./base_module.py) | `P7_base_module_256mm.{step,stl}`, `P7_base_module_180mm.{step,stl}` | Monolithic rigid stationary base plate (`220 × 220 × 15 mm`) with slimmed `8.0 mm` rails, `15.0 × 44.0 mm` reinforced dovetail bosses, 13 circular weight-reduction cutouts, 4 flush countersunk corner nail/screw holes (`Ø3.5 mm`), diagonal micro-grip grooves, and wire conduits. |
| **P8** | **Interlocking Frame Joiner** | [`frame_joiner.py`](./frame_joiner.py) | `P8_frame_joiner.{step,stl}` | Symmetric flared sliding dovetail bridge joiner (`18.0 × 33.6 × 12.0 mm`) with internal `6.8 × 8.6 mm` filleted wire raceway. |
| **P9** | **Drive Coupler Pin** | [`drive_coupler.py`](./drive_coupler.py) | `P9_drive_coupler.{step,stl}` | Compact v2 double-male 45° diamond tapered square coupler (`31.8 mm` total length) with `Ø12.6 × 10.8 mm` center gap bridge (`Y ∈ [−5.4, +5.4 mm]`), `0.4 mm` diamond-matched root flares, and twin `6.35 → 5.90 mm` × `10.5 mm` corner-relieved pegs seating directly into adjacent knuckle-hidden sockets. |
| **P10** | **Split-Prong End Pivot Pin** | [`end_pivot_pin.py`](./end_pivot_pin.py) | `P10_end_pivot_pin.{step,stl}` | Compact v2 self-locking push-in diamond pivot pin (`16.8 mm` total length) with `Ø16.0 × 2.5 mm` outer cap (+X alignment tick), `Ø12.6 × 0.5 mm` seat collar, `6.35 → 6.00 mm` split-prong 45° diamond peg (`1.6 mm` flex slot from `Y = 2.0 mm`), and twin flat-side snap barbs (`3.0 mm` wide, `3.85 mm` peak) locking inside the knuckle's `Ø8.6 mm` catch pocket behind the `Y = 11.5 mm` shoulder. |
| **P11** | **Interface Electronics Case** | [`interface_case.py`](./interface_case.py) | `P11_interface_case.{step,stl}` | Compact enclosure chassis (`140.0 × 120.0 × 44.0 mm` body, `141.8 mm` deep incl. rear male dovetail) with open flat `90 × 70 mm` perfboard deck (no raised corner walls), 4 × rounded `45°` diagonal M2 corner slots, flush stepped-bridge underside nut pockets, front-wall dual USB-C access slot (`30 × 10 mm`, `R = 3.5 mm`), `3.0 mm` rear cable divider wall (`Z = 3..33 mm`, open `18.4 mm` at PCA9685 end), dovetail wire raceway, and 16 motor cable slots. |
| **P12** | **Interface Control Panel** | [`interface_panel.py`](./interface_panel.py) | `P12_interface_panel.{step,stl}` | Snap-lock top control deck (`140.0 × 120.0 × 3.2 mm`) with 4 × `Ø16.0 mm` button cutouts framed by a pill-shaped track groove, `Ø5.3 mm` LED dome hole (`Ø6.3 mm` captive flange pocket) with concentric halo groove, and horizontal divider groove. |
| — | **Motorized Sub-Assembly** | [`motorized_assembly.py`](./motorized_assembly.py) | *(on-demand via `./run.sh motorized_assembly.py`)* | Complete Active Motorized sub-assembly uniting frame (P1), active flap (P2), servo drive adapter (P3), servo cover (P4), end pivot pin (P10), joiners (P8), and MG996R servo reference. |
| — | **Follower Sub-Assembly** | [`follower_assembly.py`](./follower_assembly.py) | *(on-demand via `./run.sh follower_assembly.py`)* | Complete Passive Follower sub-assembly uniting frame (P5), flap (P6), end pivot pin (P10), frame joiners (P8), and square drive coupler pin (P9). |
| — | **Interface Sub-Assembly** | [`interface_assembly.py`](./interface_assembly.py) | *(on-demand via `./run.sh interface_assembly.py`)* | Complete Interface enclosure sub-assembly uniting case (P11), control panel (P12), PCB references, push buttons, and status LED diffuser. |
| — | **Full 6-Module Grid Assembly** | [`assembly.py`](./assembly.py) | *(on-demand via `./run.sh assembly.py`)* | Complete 27-object universal garment folding assembly (2 Base + 2 Motorized×(frame, flap, adapter, cover, servo) + 2 Follower×(frame, flap) + 2 Drive Couplers + 2 End Pivot Pins + 7 Joiners = 27). |

---

## Build & Export Pipeline

To generate and export all 12 printable parts (`.step` and `.stl` for both `256 mm` and `180 mm` scaled parts, universal parts once), all 3 module sub-assemblies (`motorized_assembly`, `follower_assembly`, `interface_assembly`), and the full assembly (`assembly`) into `cad-designs/exports/` headlessly:

```bash
cd cad-designs
./run.sh export_all
```

All existing files and subdirectories inside `cad-designs/exports/` are cleared before regenerating. Individual assemblies can also be rebuilt on demand via `./run.sh <assembly_file.py>`.

To run an individual script:
```bash
./run.sh motorized_frame.py
```

---

## Specification Roadmap
Refer to [`specs/roadmap.md`](./specs/roadmap.md) and module design specifications in [`specs/`](./specs/).
