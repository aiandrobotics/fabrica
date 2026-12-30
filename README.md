# Fabrica — Smart Open-Source Cloth Folding Robot

[![Firmware Tests](https://img.shields.io/badge/firmware%20tests-883%2F883%20passing-brightgreen.svg)](firmware/)
[![FreeCAD API](https://img.shields.io/badge/CAD-FreeCAD%20Python%20Parametric-blue.svg)](cad-designs/)
[![ESP-IDF](https://img.shields.io/badge/ESP--IDF-v6.0.2%20FreeRTOS-red.svg)](firmware/)
[![Mobile App](https://img.shields.io/badge/mobile%20app-air--robotics--app-orange.svg)](https://github.com/aiandrobotics/air-robotics-app)
[![License](https://img.shields.io/badge/license-CC%20BY--NC--SA%204.0%20%2B%20Commercial-blue.svg)](LICENSE)

**Fabrica** is a fully open-source, automated garment folding system designed to be built for **~\$148–\$218** *(required DIY `3×4` parts)* using standard desktop 3D-printed parts, off-the-shelf electronics, and embedded software.

Utilizing a modular grid of hinged 3D-printed panels and intelligent parallel servo motor actuation, Fabrica folds garments (including t-shirts, long-sleeve shirts, towels, and trousers) in **~6 to 12 seconds** per item with a single physical button tap or wireless mobile command.

---

## Table of Contents

- [System Architecture](#system-architecture)
- [Key Features](#key-features)
- [Project Subsystems](#project-subsystems)
  - [1. CAD Designs & 3D Printed Hardware (`cad-designs/`)](#1-cad-designs--3d-printed-hardware-cad-designs)
  - [2. Embedded Firmware (`firmware/`)](#2-embedded-firmware-firmware)
  - [3. Mobile Application (`mobile-app/` & External Repo)](#3-mobile-application-mobile-app--external-repo)
  - [4. Project Documentation (`docs/`)](#4-project-documentation-docs)
- [Hardware Wiring & Electrical Schematics](#hardware-wiring--electrical-schematics)
- [Bill of Materials (BOM)](#bill-of-materials-bom)
- [Repository Structure](#repository-structure)
- [Quick Start Guide](#quick-start-guide)
  - [Exporting CAD Assets](#exporting-cad-assets)
  - [Building & Flashing Firmware](#building--flashing-firmware)
  - [Running Firmware Tests](#running-firmware-tests)
  - [Connecting the Mobile App](#connecting-the-mobile-app)
- [Daily Operation](#daily-operation)
- [License & Community](#license--community)

---

## System Architecture

Fabrica operates through a tightly coupled hardware, embedded firmware, and wireless mobile ecosystem:

```mermaid
graph TD
    subgraph Ecosystem
        CAD[CAD Designs<br/>cad-designs/]
        Docs[Documentation<br/>docs/]
        Firmware[ESP32 Firmware<br/>firmware/]
        App["Mobile App (AIR Robotics)<br/>github.com/aiandrobotics/air-robotics-app"]
    end

    User([User]) -->|Physical Buttons 1–4| Interface[Interface Enclosure & Status LED]
    User -->|Wireless Control| App
    App -.->|Bluetooth LE (FAB0 GATT)| Firmware
    Interface --> Firmware
    Firmware -->|I2C / 50Hz PWM| PCA[PCA9685 16-Ch Driver]
    PCA -->|PWM Pulses| Servos[MG996R High-Torque Servos]
    CAD -->|3D Printed Parts| Panels[Modular Hinged Grid Panels]
    Servos --> Panels
    Docs -.->|Assembly & Schematics| User
```

---

## Key Features

- **Affordable & Accessible BOM (~\$148–\$218)**: Sourced entirely with standard 3D-printable parts, an ESP32-S3 microcontroller, a PCA9685 driver board, and widely available MG996R metal-gear servos (see [Bill of Materials](docs/src/content/docs/plan/bill-of-materials.mdx)).
- **Fast ~6–12 Second Folding Cycle**: Fluid multi-servo trajectory execution enables simultaneous opposite panel sweeps, reducing total cycle time by ~40% compared to serialized folding machines.
- **Dual Operating Modes**:
  - **Standalone Daily Run Mode**: Instant 1-touch execution of Presets 1–4 via physical tactile buttons on the robot console. No phone or computer needed for daily laundry routines.
  - **Wireless Mobile App Mode**: Complete Bluetooth Low Energy (BLE) control for designing custom routines, previewing sequences, live servo jog calibration, and real-time telemetry streaming.
- **Modular & Parametric Grid**: Standard 3×4 grid (expandable up to 16 motorized modules) engineered in FreeCAD Python with sliding dovetails, captive wire conduits, heavy-duty $\varnothing 12.8\text{ mm}$ drive axles, solid un-grooved $1.5\text{ mm}$ hinge necks, and $6.50\text{ mm}$ 45° diamond female sockets (mating with $6.35 \to 5.90\text{ mm}$ tapered male drive pegs).
- **Robust Hardware E-Stop (<50ms Abort)**: Tapping any physical button or issuing a BLE stop command during active movement halts motion within 50ms and returns all panels to a safe home position.
- **Fail-Safe Flash Storage**: Non-volatile NVS flash persistence with IEEE 802.3 CRC32 checksum verification to protect stored garment sequences against data corruption.

---

## Project Subsystems

### 1. CAD Designs & 3D Printed Hardware (`cad-designs/`)

The mechanical system is built programmatically using parametric FreeCAD Python scripts located in [`cad-designs/`](cad-designs/). All parts are optimized for standard 256 × 256 × 256 mm FDM 3D printers (with built-in scaling down to 180mm beds).

- **Modular Panels**:
  - **Base Chassis (`base_module.py`)**: Rigid stationary platform (`220 × 220 × 15 mm`) with slimmed `8.0 mm` rails, `15.0 × 44.0 mm` reinforced dovetail bosses, 13 circular weight-reduction cutouts, 4 flush countersunk corner nail/screw holes (`Ø3.5 mm`), `+45°` diagonal micro-grip grooves, and captive cable conduits.
  - **Motorized Module (`motorized_frame.py`, `motorized_flap.py`, `motorized_servo_adapter.py`, `motorized_servo_cover.py`)**: Active folding module with integrated MG996R servo well, uniform $\varnothing 13.7\text{ mm}$ axle cradle, flat-topped $\varnothing 12.8\text{ mm}$ visible hinge axle with gradual $3.0 \to 1.5\text{ mm}$ under-flap root gusset, extended male $6.35 \to 5.90\text{ mm}$ 45° diamond tapered peg on the flap's motor end, knuckle-hidden bottom $11.0\text{ mm}$ $6.50\text{ mm}$ diamond female socket + $3.5\text{ mm}$ $\varnothing 8.6\text{ mm}$ snap-barb catch pocket (with $15\text{ mm}$ slide-in neck relief), **female through-socket** $\varnothing 22.0 \times 11.8\text{ mm}$ horn adapter (`P3`, `M3` `±9°` arc slots with `4.5 mm` counterbores for metal 25T round horns + 12 o'clock tick), smooth $1.5\text{ mm}$ hex-lattice blade face, and solid flat snap-cover (`P4`).
  - **Follower Module (`follower_frame.py`, `follower_flap.py`)**: Passive folding extension with dual $\varnothing 13.7\text{ mm}$ bearing knuckles, uniform $\varnothing 13.7\text{ mm}$ axle cradle, flat-topped $\varnothing 12.8\text{ mm}$ visible axle with gradual $3.0 \to 1.5\text{ mm}$ root gusset, dual knuckle-hidden $11.0\text{ mm}$ $6.50\text{ mm}$ 45° diamond female sockets + $3.5\text{ mm}$ $\varnothing 8.6\text{ mm}$ snap-barb catch pockets (with $15\text{ mm}$ slide-in neck relief), and smooth $1.5\text{ mm}$ hex-lattice blade face.
  - **Interface Enclosure (`interface_case.py`, `interface_panel.py`)**: Compact enclosure housing the 4 tactile push buttons, status LED diffuser, ESP32-S3-DevKitC-1, PCA9685, and power distribution boards.
  - **Hardware Interlocks (`frame_joiner.py`, `drive_coupler.py`, `end_pivot_pin.py`)**: Click-lock hollow sliding dovetail bridges with wire routing tunnels, compact `31.8 mm` double-male $6.35 \to 5.90\text{ mm} \times 10.5\text{ mm}$ 45° diamond tapered coupler pins (smooth $\varnothing 12.6\text{ mm}$ gap bridge), and compact `16.8 mm` self-locking split-prong diamond end pivot pins (twin flat-side snap barbs locking inside the knuckle catch pocket).
- **Pre-Exported Assets**: Clean `P1`–`P12` STEP and STL files in a single flat [`cad-designs/exports/`](cad-designs/exports/) folder (`_256mm` and `_180mm` for the 5 scaled panel parts; universal hardware parts once; no separate `180mm/` subfolder or assembly dumps).
- **Slicer Profile**: Bambu Studio / OrcaSlicer project file ready for printing in [`cad-designs/3d-print/fabrica-bambu-lab-256.3mf`](cad-designs/3d-print/fabrica-bambu-lab-256.3mf).

### 2. Embedded Firmware (`firmware/`)

The embedded firmware runs natively on the **ESP32-S3-DevKitC-1** using **ESP-IDF v6.0.2** and a dual-core FreeRTOS architecture:

- **Core 0 (Motion Engine & Actuation)**:
  - High-precision 50 Hz PWM servo trajectory generator driving the PCA9685 controller over I2C (`GPIO 2 SDA`, `GPIO 1 SCL`).
  - Single-motor and parallel dual-servo sequential fold sweeps with soft-start ramping, `80ms` parallel stagger, mid-air brake, 50 Hz linear soft-landing ($0^\circ \to 150^\circ \to 30^\circ \to 0^\circ$), and per-channel PCA9685 `FULL_OFF` de-energizing when idle.
  - `900ms` forward ramp (`0° -> 165°`, `40×20ms` + `100ms` hold), `600ms` return ramp & brake (`165° -> 30°`, `25×20ms` + `100ms` hold), `500ms` linear `-1.2°/20ms` soft-landing (`30° -> 0°`, `60°/s`), and `10ms` inter-step settling delay (`2000ms` per 1-motor step, `2080ms` per 2-motor parallel step).
  - Sub-50ms latched Emergency Stop (E-Stop) preemption handler.
- **Core 1 (UI, BLE Wireless & Storage)**:
  - 4-Button debouncer with 50ms low-pass filter and multi-gesture detection (short press, 3-second hold-to-pair, 5-second `B1+B4` bond reset, 10-second `B1+B3+B4` full factory reset).
  - Non-blocking multi-pattern status LED engine (`GPIO 15`).
  - NVS Flash Sequence Manager with IEEE 802.3 CRC32 integrity validation.
  - Apache NimBLE GATT Server supporting native iOS (`CoreBluetooth`) and Android (`BluetoothGatt`) central connections.
  - Adaptive real-time telemetry streaming (10 Hz high-rate in motion / 1 Hz low-rate when idle).
- **Factory Default Presets**:
  - **Button 1**: Adult T-Shirt (4 steps: Left flap $\to$ Right flap $\to$ Bottom waist $\to$ Top collar).
  - **Button 2**: Long-Sleeve Shirt (5 steps: Parallel Left+Right sleeves $\to$ Top collar $\to$ Left body $\to$ Right body $\to$ Bottom waist).
  - **Button 3**: Trousers / Jeans (3 steps: Left vertical fold $\to$ Bottom fold $\to$ Top waistband).
  - **Button 4**: Towel / Linen (4 steps: Left half-fold $\to$ Right quarter-fold $\to$ Bottom fold $\to$ Mid + Top final fold [`R2C2` + `R1C2`, `Ch 5 + Ch 4`]).
- **Automated Test Coverage**: 11 unit and integration test suites passing **883/883 host checks** with zero warnings (`-Wall -Wextra -Werror`).

### 3. Mobile Application (`mobile-app/` & External Repo)

> **Repository**: [https://github.com/aiandrobotics/air-robotics-app](https://github.com/aiandrobotics/air-robotics-app)

The mobile companion app is maintained in its own dedicated repository. The local [`mobile-app/`](mobile-app/) directory in this repository provides wire protocol specifications, GATT architecture, and integration documentation.

- **Technology**: Cross-platform mobile application communicating over Bluetooth Low Energy (BLE).
- **Key Mobile Capabilities**:
  - **Zero-Bond Auto-Pairing & Hold-to-Pair Workflow**: Automatically enters pairing mode out-of-the-box (and post-wipe) until the first phone pairs; subsequent devices use a secure 120-second pairing window activated by holding any physical button for 3 seconds.
  - **Visual Sequence Builder**: Create custom garment folding profiles with up to 16 steps by selecting 1–2 motor channels per step (each step executes the fixed `0° → 165° → 30° → 0°` sweep).
  - **Stateless Routine Preview (`0x01`)**: Test experimental folding profiles on the robot without overwriting saved button slots.
  - **1-Touch Button Assignment (`0x0A`)**: Burn custom routines into robot physical Buttons 1–4 with automatic CRC32 calculation.
  - **Live 10 Hz Telemetry & Mirroring (`FAB2`)**: Live motor position tracking ($0^\circ \text{ to } 180^\circ$ across all channels) and 1:1 status LED mirroring.
  - **Live Servo Jog Calibration (`0x0D`)**: Interactively calibrate servo horn alignment with automated 10-second thermal cutoffs and a 15-second inactivity auto-home exit.
  - **1-Tap Factory Reset (`0x0C` / `0x1F`)**: Restore presets to factory defaults (`0x0C`), or perform a Full Factory Reset (`0x1F`) wiping both sequences and BLE bonds back to indefinite pairing mode.
- **Generic BLE Scanner Interoperability**: Compatible out of the box with standard tools like **nRF Connect for Mobile** and **LightBlue** (detailed in the [Firmware BLE Playbook](firmware/README.md#ble-wireless-interface--app-store-test-app-playbook)).

### 4. Project Documentation (`docs/`)

The [`docs/`](docs/) directory contains guides and reference manuals:
- **Assembly Guides**: Step-by-step mechanical assembly of 3D-printed chassis, hinge knuckles, and servo horns.
- **Hardware Wiring**: Schematics, power isolation rules, and wiring diagrams for the ESP32, PCA9685, buttons, and status LED.
- **Bill of Materials (BOM)**: Comprehensive parts list and sourcing options.
- **Operating Instructions**: Standalone operation, routine programming, emergency stop recovery, and maintenance.

---

## Hardware Wiring & Electrical Schematics

```
                  +--------------------------+
                  |    ESP32-S3-DevKitC-1    |
                  |                          |
                  |         3V3 Logic   (1)  |------------> PCA9685 VCC
                  |         GND         (2)  |----+-------> PCA9685 GND  (OE: onboard pull-down; bridge to GND only if clone outputs stay off)
                  |         GPIO 2  SDA (3)  |---|--------> PCA9685 SDA
                  |         GPIO 1  SCL (4)  |---|--------> PCA9685 SCL
                  |                          |   |
                  |         GPIO 15 LED      |---|--[ 220 Ω ]--> LED (+) ---> GND
                  |         GPIO 4  (Btn 1)  |   |
                  |         GPIO 5  (Btn 2)  |   |
                  |         GPIO 6  (Btn 3)  |   |
                  |         GPIO 7  (Btn 4)  |   |
                  +--------------------------+   |
                                                 |
  +--------------------------------------+       |
  | External Power Supply (UL/CE-listed) |       |
  | Regulated 5 V, 5 A DC (3 A min*)     |       |
  |                                      |       |
  |  (+) V+ -> [Protected Power Board] --|-------|-------> PCA9685 V+ (Servo Power Rail)
  |  (-) GND                             |-------+-------> Common Ground Rail
  +--------------------------------------+
  * 5 V, 3 A works for bench testing and light fabrics; 5 A is recommended
    to prevent brownouts under heavy garments or stalled flaps.
```

> [!IMPORTANT]
> **Build the Protected Power Board**: The ASCII diagram above is simplified. Always follow the `docs/` protected power board guide ([Power Distribution](docs/src/content/docs/electronics/power-board.mdx)) to include the `MF-R500` PTC fuse, reverse-polarity P-FET (`Q1` — `IRF4905` standard-level; logic-level `SUP90P06-09L`/`NDP6020P` recommended), `P6KE6.8A` TVS diode, `1N5819` Schottky logic isolator, and bulk/hold-up capacitors (`C1`–`C4`).

> [!WARNING]
> **Power Isolation Rule**: High-torque MG996R servos can draw peak stall currents above 2.5 A each. Never power the PCA9685 servo power terminal (`V+`) from the ESP32-S3 3.3 V or 5 V pin. Always use an external **`5 V, 5 A` regulated DC** (UL/CE-listed) power supply (*`5 V, 3 A` works for bench testing and light fabrics, but `5 A` is recommended to prevent brownouts under heavy garments or stalled flaps*), sharing a common ground with the ESP32-S3.

### Pinout Table

| ESP32-S3 Pin | Direction | Active Level | Target Component / Function |
|---|---|---|---|
| `GPIO 15` | Output | High (1) | Status LED (External Front-Panel Diffuser) |
| `GPIO 4` | Input (Pull-Up) | Low (0) | Button 1 (`B1`): Adult T-Shirt Preset / E-Stop / Hold-to-Pair (3s) |
| `GPIO 5` | Input (Pull-Up) | Low (0) | Button 2 (`B2`): Long-Sleeve Preset / E-Stop / Hold-to-Pair (3s) |
| `GPIO 6` | Input (Pull-Up) | Low (0) | Button 3 (`B3`): Trousers Preset / E-Stop / Hold-to-Pair (3s) |
| `GPIO 7` | Input (Pull-Up) | Low (0) | Button 4 (`B4`): Towel Preset / E-Stop / Hold-to-Pair (3s) |
| `GPIO 2` | In/Out (Open-Drain) | — | PCA9685 I2C Data (`SDA`) |
| `GPIO 1` | Output (Open-Drain) | — | PCA9685 I2C Clock (`SCL`) |

---

## Bill of Materials (BOM)

Reference summary for a full **`3 × 4`** DIY build. For exact SKUs, cable lengths, optional parts, and sourcing notes, use **[`docs/src/content/docs/plan/bill-of-materials.mdx`](docs/src/content/docs/plan/bill-of-materials.mdx)** as the single source of truth.

| Item | Component | Qty | Purpose | Est. Cost (USD) |
|---|---|---|---|---|
| 1 | **ESP32-S3-DevKitC-1-N16R8 + USB-C data cable** | 1 + 1 | Main dual-core MCU + flashing cable | \$12.00 – \$16.00 |
| 2 | **PCA9685 16-Channel PWM Board** | 1 | Dedicated I²C servo controller | \$5.00 – \$8.00 |
| 3 | **MG996R Metal-Gear 180° Servos** | 7 | High-torque flap actuators (`Ch 0–6`) | \$49.00 – \$70.00 |
| 4 | **5 V, 5 A Regulated DC Power Supply (UL/CE-listed)** | 1 | Isolated servo power (`3 A` min bench/light) | \$10.00 – \$16.00 |
| 5 | **XT30 or JST-VH Power Connector Pair** | 1 pair | Polarized power inlet *(no DC barrel jack)* | \$2.00 – \$4.00 |
| 6 | **Power Protection & Caps** | 1 set | `MF-R500` PTC, `Q1` P-FET (`IRF4905`*), TVS, `1N5819`, `C1–C4` | \$5.70 |
| 7 | **16 mm Non-Illuminated 2-Pin NO Push Buttons** | 4 | Physical control pad (`B1–B4`) | \$4.00 – \$12.00 |
| 8 | **5 mm LED + 220 Ω Resistor + 6-Pin JST-XH Pigtail** | 1 set | Status LED diffuser + detachable lid harness | \$2.50 – \$4.50 |
| 9 | **Row-Matched 3-Pin Servo Extensions** | 7 | `2×1000 mm` + `3×600 mm` + `2×300 mm` | \$8.00 – \$12.00 |
| 10 | **`90 × 70 mm` Perfboard, 18/24 AWG Wire & Heat-Shrink** | 1 set | Unified electronics board & wiring | \$11.00 |
| 11 | **PLA/PLA+/PETG Filament (1 kg Spools)** | 2 | 3D-printed chassis and flaps (`~1.5–1.8 kg`) | \$20.00 – \$30.00 |
| 12 | **M2/M3 Fasteners, Cable Ties & CNC Alum. 25T Horns** | 1 set | Assembly + 7 × `M3`-tapped 25T round horns | \$19.00 – \$29.00 |
| **Total** | **Required DIY `3 × 4` parts** | | *Optional headers & 1 mount option add \$4–\$8* | **\$148.20 – \$218.20** |

*\* `IRF4905`/`FQP27P06` are standard-level P-FETs (`Vgs(th)` up to `-4.0 V`, rated at `-10 V`). True logic-level P-FETs (`SUP90P06-09L`, `NDP6020P`) are recommended; otherwise check `D→S` drop and temperature under load.*

---

## Repository Structure

```
fabrica/
├── cad-designs/               # FreeCAD parametric scripts & 3D models
│   ├── base_module.py         # Stationary rigid base chassis
│   ├── motorized_frame.py     # Active motorized chassis (MG996R servo well)
│   ├── motorized_flap.py      # Active flap with 14.0mm 45° diamond square sockets & solid hinge neck
│   ├── motorized_servo_adapter.py # Female through-socket horn adapter (M3, metal 25T round horn)
│   ├── motorized_servo_cover.py # Solid flat snap-cover
│   ├── follower_frame.py      # Passive follower chassis
│   ├── follower_flap.py       # Passive follower flap with 14.0mm 45° diamond square sockets
│   ├── interface_case.py      # Triple-board electronics enclosure
│   ├── interface_panel.py     # Compact snap-lock button & LED faceplate
│   ├── frame_joiner.py        # Interlocking dovetail joiners with wire raceway
│   ├── drive_coupler.py       # Double-male 6.35→5.90mm × 12.0mm 45° diamond square coupler pin
│   ├── end_pivot_pin.py       # Outside-headed click-lock pivot pin (6.35→5.90mm × 12.0mm square peg)
│   ├── assembly.py            # 3 × 2 (6-module) example folding robot assembly
│   ├── export_all.py          # Batch export script (12 printable parts: 256mm & 180mm scaled + universal, STEP & STL)
│   ├── 3d-print/              # Bambu Studio 3MF slicer projects
│   └── exports/               # Flat folder of exported P1–P12 STEP and STL assets (no 180mm/ subfolder)
├── firmware/                  # ESP-IDF v6.0.2 FreeRTOS embedded C firmware
│   ├── main/                  # Firmware source modules
│   │   ├── main.c             # App startup & dual-core task launch
│   │   ├── config.h           # System pinout & operational constants
│   │   ├── command.h          # Source-agnostic command schema
│   │   ├── state_machine.c/h  # System state machine coordinator
│   │   ├── pca9685.c/h        # 16-channel 12-bit PWM I2C driver
│   │   ├── motion.c/h         # Parallel trajectory & sweep engine
│   │   ├── buttons.c/h        # 50ms debouncer & gesture detector
│   │   ├── led.c/h            # Non-blocking status LED pattern driver
│   │   ├── storage.c/h        # NVS flash preset storage with CRC32
│   │   ├── ble_transport.c/h  # Apache NimBLE GATT server (FAB0)
│   │   ├── remote_cmd.c/h     # BLE command parser & dispatcher
│   │   └── telemetry.c/h      # Adaptive 10 Hz / 1 Hz telemetry engine
│   ├── test/                  # Host unit test suites (883 passing checks)
│   └── Makefile               # Unit test runner
├── mobile-app/                # Mobile app integration guide & wire specs
│   └── README.md              # BLE GATT specs & external repository link
├── docs/                      # Technical documentation & guides
│   └── src/content/docs/      # Astro + Starlight docs site (guides, wiring, BOM, operations)
├── specs/                     # System specifications & reference visuals
│   ├── mission.md             # High-level mission specification
│   └── reference-images/      # 3D renderings and architecture diagrams
└── CHANGELOG.md               # Project version and milestone history
```

---

## Quick Start Guide

### Exporting CAD Assets

To generate all 12 printable parts (`.step` and `.stl`, with both `256mm` and `180mm` variants for the 5 scaled panel parts and universal parts once) into the single `cad-designs/exports/` folder:

```bash
cd cad-designs
python3 export_all.py
```

Assemblies are skipped by `export_all.py` and can be built on demand (e.g. `./run.sh assembly`). To run an individual script headlessly:

```bash
./run.sh motorized_frame.py
```

### Building & Flashing Firmware

Ensure you have [ESP-IDF v6.0.2](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/get-started/) installed and sourced:

```bash
cd firmware
idf.py set-target esp32s3
idf.py build
idf.py -p /dev/ttyUSB0 flash monitor
```

### Running Firmware Tests

Run the complete 11-suite host test harness (requires `gcc` or `clang`):

```bash
cd firmware
make test
```

To view verbose assertions across all 883 test checks:

```bash
make test-verbose
```

### Connecting the Mobile App

1. Clone and build the companion mobile app from its repository:  
   **[https://github.com/aiandrobotics/air-robotics-app](https://github.com/aiandrobotics/air-robotics-app)**
2. On the physical Fabrica robot, **hold any button (B1–B4) for 3 seconds** to enter BLE pairing mode (`LED_STATE_BLE_PAIRING`).
3. Scan for `Fabrica-XXXX` in the app and tap connect.
4. *Alternatively*, use **nRF Connect for Mobile** or **LightBlue** to connect and test commands directly using the [Firmware BLE Playbook](firmware/README.md#ble-wireless-interface--app-store-test-app-playbook).

---

## Daily Operation

- **Fold Garments**: Tap **Button 1**, **2**, **3**, or **4** for the corresponding garment preset.
- **Emergency Stop**: Tap **any button** during movement to immediately abort motion (<50ms) and return all panels to rest.
- **Enter BLE Pairing**: Hold **any button for 3 seconds** in idle state.
- **Clear All BLE Bonds**: Hold **Button 1 + Button 4 simultaneously for 5 seconds**.
- **Full Factory Reset**: Hold **Button 1 + Button 3 + Button 4 simultaneously for 10 seconds** (resets all presets and BLE bonds and re-enters indefinite pairing mode).

---

## License & Community

This project is free for personal, educational, and non-commercial use under the **CC BY-NC-SA 4.0** license (see [LICENSE](LICENSE)). Selling Fabrica-based kits or commercial products requires a paid **commercial license** from Air Robotics (`contact@air-robotics.ai`). Contributions to CAD models, firmware improvements, documentation, and the [AIR Robotics App](https://github.com/aiandrobotics/air-robotics-app) are welcome.

