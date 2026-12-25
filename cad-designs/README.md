# CAD Designs & 3D Printed Models — Fabrica Cloth Folding Robot

This directory contains parametric Python CAD source files (using FreeCAD's Python API), 3D printing assets (STEP / STL), parameter definitions, and assembly models for the **Fabrica Cloth Folding Robot**.

---

## Hardware Modules

| ID | Module / Part | Script | Output Exports (`256 mm` default) | Description |
|---|---|---|---|---|
| **P1** | **Motorized Chassis Frame** | [`motorized_frame.py`](./motorized_frame.py) | `P1_motorized_frame_256mm.step`, `P1_motorized_frame_256mm.stl` | Active motorized chassis with dual closed knuckles, MG996R servo well, mounting bosses, cable conduit, and snap-cover retention slots. |
| **P2** | **Motorized Folding Flap** | [`motorized_flap.py`](./motorized_flap.py) | `P2_motorized_flap_256mm.step`, `P2_motorized_flap_256mm.stl` | Monolithic active flap with `Ø12.8 mm` drive axle, dual `14.0 mm` deep `6.50 mm` 45° diamond square sockets (`0.8 mm` entry bevel), solid un-grooved `2.4 mm` hinge neck (`X ∈ [0.0, 11.9 mm]`), and servo clearance notch. |
| **P3** | **Servo Horn Drive Adapter** | [`motorized_servo_adapter.py`](./motorized_servo_adapter.py) | `P3_motorized_servo_adapter.step`, `P3_motorized_servo_adapter.stl` | `Ø20.0 × 7.5 mm` circular flange adapter bolting to MG996R round horn with `6.35 → 5.90 mm` 45° diamond tapered square drive peg (`6.3 mm` span + `12.0 mm` tapered engagement, `25.8 mm` total length). |
| **P4** | **Motorized Servo Cover** | [`motorized_servo_cover.py`](./motorized_servo_cover.py) | `P4_motorized_servo_cover.step`, `P4_motorized_servo_cover.stl` | Quick-release protective housing with dual snap-latch flex tabs, wire strain-relief notch, and convection cooling gills. |
| **P5** | **Follower Chassis Frame** | [`follower_frame.py`](./follower_frame.py) | `P5_follower_frame_256mm.step`, `P5_follower_frame_256mm.stl` | Passive follower chassis (`220 × 220 × 15 mm`) with dual `Ø13.7 mm` closed bearing knuckles, uniform `Ø13.7 mm` semi-circular axle cradle, 180° fold relief, TPU bumper slots, and sliding dovetail sockets with push-out holes. |
| **P6** | **Follower Folding Flap** | [`follower_flap.py`](./follower_flap.py) | `P6_follower_flap_256mm.step`, `P6_follower_flap_256mm.stl` | Full-size rotating follower flap with `Ø12.8 mm` drive axle, dual `14.0 mm` deep `6.50 mm` 45° diamond square sockets (`0.8 mm` entry bevel), solid un-grooved `2.4 mm` hinge neck (`X ∈ [0.0, 11.9 mm]`), and mass-reduction cutouts. |
| **P7** | **Base Stationary Chassis** | [`base_module.py`](./base_module.py) | `P7_base_module_256mm.step`, `P7_base_module_256mm.stl` | Monolithic rigid stationary base plate (`220 × 220 × 15 mm`) with slimmed `8.0 mm` rails, `15.0 × 44.0 mm` reinforced dovetail bosses, 13 circular weight-reduction cutouts, 4 flush countersunk corner nail/screw holes (`Ø3.5 mm`), diagonal micro-grip grooves, and wire conduits. |
| **P8** | **Interlocking Frame Joiner** | [`frame_joiner.py`](./frame_joiner.py) | `P8_frame_joiner.step`, `P8_frame_joiner.stl` | Symmetric flared sliding dovetail bridge joiner (`18.0 × 33.6 × 12.0 mm`) with internal `6.8 × 8.6 mm` filleted wire raceway. |
| **P9** | **Drive Coupler Pin** | [`drive_coupler.py`](./drive_coupler.py) | `P9_drive_coupler.step`, `P9_drive_coupler.stl` | Double-male 45° diamond tapered square coupler (`6.35 → 5.90 mm` × `12.0 mm` corner-relieved pegs, `66.0 mm` total length) with smooth `Ø12.6 mm` continuous journal body and `45°` conical shoulders. |
| **P10** | **Click-Lock End Pivot Pin** | [`end_pivot_pin.py`](./end_pivot_pin.py) | `P10_end_pivot_pin.step`, `P10_end_pivot_pin.stl` | Outside-headed click-lock pivot pin (`32.5 mm` total length) with `Ø16.0 × 2.5 mm` outer cap (+X alignment tick), `Ø12.8 × 18.0 mm` journal, single blade-side (`+X`) `R = 9.1 mm` cantilever snap barb on a `1.5 mm` spring beam with `45°` support-free slot roof, and `6.35 → 5.90 mm` × `12.0 mm` 45° diamond tapered square peg. |
| **P11** | **Interface Electronics Case** | [`interface_case.py`](./interface_case.py) | `P11_interface_case.step`, `P11_interface_case.stl` | Compact enclosure chassis (`140.0 × 141.8 × 44.0 mm`) with open flat `90 × 70 mm` perfboard deck (no raised corner walls), 4 × rounded `45°` diagonal M2 corner slots, flush stepped-bridge underside nut pockets, rear cable divider trough, dovetail wire raceway, and 16 motor cable slots. |
| **P12** | **Interface Control Panel** | [`interface_panel.py`](./interface_panel.py) | `P12_interface_panel.step`, `P12_interface_panel.stl` | Snap-lock top control deck (`140.0 × 120.0 × 3.0 mm`) with 4 × `Ø16.0 mm` button cutouts, `Ø6.0 mm` status LED window, and micro-grip grooves. |
| — | **Motorized Sub-Assembly** | [`motorized_assembly.py`](./motorized_assembly.py) | `motorized_assembly.step`, `motorized_assembly.stl` | Complete Active Motorized sub-assembly uniting frame (P1), active flap (P2), servo drive adapter (P3), servo cover (P4), end pivot pin (P10), joiners (P8), and MG996R servo reference. |
| — | **Follower Sub-Assembly** | [`follower_assembly.py`](./follower_assembly.py) | `follower_assembly.step`, `follower_assembly.stl` | Complete Passive Follower sub-assembly uniting frame (P5), flap (P6), end pivot pin (P10), frame joiners (P8), and square drive coupler pin (P9). |
| — | **Interface Sub-Assembly** | [`interface_assembly.py`](./interface_assembly.py) | `interface_assembly.step`, `interface_assembly.stl` | Complete Interface enclosure sub-assembly uniting case (P11), control panel (P12), PCB references, push buttons, and status LED diffuser. |
| — | **Full 6-Module Grid Assembly** | [`assembly.py`](./assembly.py) | `assembly.step`, `assembly.stl` | Complete 27-object universal garment folding assembly (2 Base + 2 Follower + 2 Motorized + 2 Drive Couplers + 2 End Pivot Pins + 7 Joiners). |

---

## Build & Export Pipeline

To generate and export all STEP and STL assets headlessly:

```bash
cd cad-designs
python3 export_all.py
```

To run an individual script:
```bash
./run.sh motorized_frame.py
```

---

## Specification Roadmap
Refer to [`specs/roadmap.md`](./specs/roadmap.md) and module design specifications in [`specs/`](./specs/).
