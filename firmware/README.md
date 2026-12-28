# Embedded Firmware — Fabrica Cloth Folding Robot

This directory contains the production-grade embedded C / FreeRTOS firmware running natively on the **ESP32-S3-DevKitC-1** for the **Fabrica Cloth Folding Robot**.

---

## System Overview

The Fabrica firmware coordinates the physical user interface, non-volatile sequence storage, system state machine, and the **PCA9685 16-channel 12-bit PWM driver** over I2C to actuate high-torque servo motors (MG996R) driving modular cloth-folding grids.

* **Target Microcontroller**: ESP32-S3-DevKitC-1 (Xtensa dual-core LX7 @ 240 MHz, 512 KB SRAM, `4 MB` flash / no-PSRAM layout — any DevKitC-1 with ≥4 MB flash works; `N16R8` is the recommended SKU, extra flash/PSRAM currently unused)
* **Actuation Driver**: PCA9685 16-Channel 12-Bit PWM Driver over I2C (`GPIO 2 SDA`, `GPIO 1 SCL`)
* **User Interface**: 4 Push Buttons (`B1–B4` on `GPIO 4–7`) + 1 External Multi-Pattern Status LED (`GPIO 15`)
* **Operating Architecture**: Dual-Core FreeRTOS (Core 0: Motion Engine, I2C Bus & primary NVS writes / Core 1: UI, Buttons, NimBLE Wireless, Telemetry & read-only NVS pre-checks)
* **Operating Modes**:
  1. **Daily Run Mode (Physical Buttons B1–B4)**: Instant 1-touch execution of Presets 1–4 (pre-seeded with 4 factory defaults out of the box), synchronized single and parallel dual-servo ramped fold sweeps (`0° -> 150°` soft-start ramp in 900ms with `80ms` parallel stagger, `150° -> 30°` return ramp & mid-air brake in 600ms, and uniform `-1.2°/20ms` soft-landing `30° -> 0°` in 500ms = 2000ms/step, 2080ms parallel), per-channel `FULL_OFF` de-energizing when idle, 10ms inter-step delay, and Emergency Stop preemption on any button short-tap (`<500 ms` release, `~100 ms` debounce path; ignored if held `>=500 ms`; BLE `0x02`/`0x03` is the `<50 ms` path).
  2. **Wireless Mobile Programming & Control (BLE)**: Custom sequence creation, live servo calibration jogging, stateless sequence previewing, real-time 10 Hz / 1 Hz adaptive telemetry streaming, and assigning custom sequences to Buttons 1–4 are handled visually over Bluetooth Low Energy.

---

## Hardware Pinout & Wiring Specifications

### 1. ESP32-S3-DevKitC-1 Pin Allocations

| Signal Name | ESP32-S3 GPIO | Direction | Pin Configuration | Active Level | Connected Peripheral |
|---|---|---|---|---|---|
| `BTN1_GPIO` | `GPIO 4` | Input | Internal Pull-Up (`GPIO_PULLUP_ONLY`) | Low (0) | Tactile Button 1 (B1) — Left header pin 4: Preset 1 (Adult T-Shirt) / E-Stop / Hold-to-Pair (3s) |
| `BTN2_GPIO` | `GPIO 5` | Input | Internal Pull-Up (`GPIO_PULLUP_ONLY`) | Low (0) | Tactile Button 2 (B2) — Left header pin 5: Preset 2 (Long-Sleeve Shirt) / E-Stop / Hold-to-Pair (3s) |
| `BTN3_GPIO` | `GPIO 6` | Input | Internal Pull-Up (`GPIO_PULLUP_ONLY`) | Low (0) | Tactile Button 3 (B3) — Left header pin 6: Preset 3 (Trousers / Jeans) / E-Stop / Hold-to-Pair (3s) |
| `BTN4_GPIO` | `GPIO 7` | Input | Internal Pull-Up (`GPIO_PULLUP_ONLY`) | Low (0) | Tactile Button 4 (B4) — Left header pin 7: Preset 4 (Towel / Linen) / E-Stop / Hold-to-Pair (3s) |
| `STATUS_LED_GPIO` | `GPIO 15` | Output | Push-Pull / No Pull | High (1) | External Status LED (Active High, 220Ω) — Left header pin 8 |
| `I2C_SCL_GPIO` | `GPIO 1` | Output | Open-Drain + Pull-Up | — | PCA9685 SCL (I2C Clock) — Right header pin 4 (top-right, below GND) |
| `I2C_SDA_GPIO` | `GPIO 2` | In/Out | Open-Drain + Pull-Up | — | PCA9685 SDA (I2C Data) — Right header pin 5 (top-right, below GPIO 1) |

> **B1 + B4 Hardware Bond Reset**: Holding **Button 1 + Button 4 simultaneously for 5 seconds** (with **`B3` not pressed**) clears all stored BLE bonds from NVS flash (`CMD_CLEAR_BLE_BONDS`), emits **3 fast flashes** (`LED_STATE_INPUT_ERROR`), and automatically re-enters **indefinite BLE pairing mode**.

### 2. PCA9685 PWM Driver Wiring, Perfboard Layout & Power Isolation

To achieve a **zero-crossover, single-row-aligned perfboard layout** with the **minimum number of short jumper wires**, all logic signals sit in the **top 8 rows** of the **ESP32-S3-DevKitC-1** while high-current 5V power sits along the **bottom edge**:

1. **Left Header (`J1`, Pins 4–8) — Contiguous User Interface Block (Buttons B1–B4 + Status LED)**:
   - Pins 4, 5, 6, 7 (`GPIO 4`, `GPIO 5`, `GPIO 6`, `GPIO 7`) wire straight horizontally across the perfboard to the 5-pin **Buttons B1–B4 + GND** header with **zero wire jumps**.
   - Pin 8 (`GPIO 15`, immediately below `GPIO 7`) wires straight horizontally through a **220 Ω resistor** to the 2-pin **Status LED** header, sharing the adjacent common `GND` rail with the buttons (saving an extra ground run across the board).
   - Bottom-left Pins 21 & 22 (`5V/VIN` and `GND`) receive the diode-isolated 5V logic rail directly from the adjacent power filter section (`1N5819` Schottky + `2200 µF` + `100 nF`).
2. **Right Header (`J3`, Pins 1, 4, 5) — Top-Right PCA9685 I2C Block**:
   - Top-right Pin 1 (`GND`), Pin 4 (`GPIO 1` $\to$ `SCL`), and Pin 5 (`GPIO 2` $\to$ `SDA`) sit right at the top of the board across from top-left Pin 1 (`3V3`) and align directly with the top logic header of the **PCA9685** (`GND`, `OE`, `SCL`, `SDA`, `VCC`).
   - Leave `OE` unconnected (NC) on standard boards with an onboard pull-down; bridge `OE` to `GND` only if using a bare clone whose outputs stay off. Only **4 short logic wires** (`GND` $\to$ `GND`, `GPIO 1` $\to$ `SCL`, `GPIO 2` $\to$ `SDA`, `3V3` $\to$ `VCC`) are needed between the ESP32-S3 and PCA9685, all running parallel at the top of the board well away from the bottom 5V servo power rail.

```
     [Left Header J1: UI & Logic Power]       [Right Header J3: PCA9685 I2C]
  +--------------------------------------+  +----------------------------------+
  | (Pin 1/2)  3V3 -----------------------> | ------------------------> VCC    |
  | B1 (Preset 1) <--- GPIO 4  (Pin 4)   |  |  (Pin 1)   GND ---------> GND    |
  | B2 (Preset 2) <--- GPIO 5  (Pin 5)   |  |  (Pin 4)   GPIO 1 ------> SCL    |
  | B3 (Preset 3) <--- GPIO 6  (Pin 6)   |  |  (Pin 5)   GPIO 2 ------> SDA    |
  | B4 (Preset 4) <--- GPIO 7  (Pin 7)   |  +----------------------------------+
  | Status LED    <--- GPIO 15 (Pin 8)   |                   |
  |                    (via 220 Ohm)     |        +----------------------+
  | 5V Logic Rail ---> 5V/VIN  (Pin 21)  |        |  PCA9685 16-Ch PWM   |
  | Common GND    ---> GND     (Pin 22)  |        |  [Servo Header V+]   |
  +--------------------------------------+        +----------------------+
                                                             ^
     +-----------------------+                               |
     | External 5 V, 5 A     |-------------------------------+ (16 AWG High-Current Rail
     | regulated DC          |                                  + 2200 uF Bulk Cap)
     | (3 A min bench/light) |
     +-----------------------+
```

> **IMPORTANT**: Never power high-torque MG996R servos directly from the ESP32-S3 3.3V or 5V (VIN) rail. Always use an external **`5 V, 5 A` regulated DC** power supply (`3 A` min for bench/light fabrics), with common ground shared between the ESP32-S3 and PCA9685. Never connect USB-C and external `5 V` at the same time during flashing.

### 3. Physical Servo Flap Channel Mapping (Standard 3 × 4 Folding Grid)

| Channel | Identifier | Description | Home Angle | Brake Angle | Fold Target | Max Mechanical Range |
|---|---|---|---|---|---|---|
| **0** | `SERVO_CH_R4C1_LEFT_BOT` | `R4C1` Bottom-left wing (+ `R3C1` follower) | $0.0^\circ$ ($500\,\mu\text{s}$ / 102 counts) | $30.0^\circ$ ($833\,\mu\text{s}$ / 171 counts) | $150.0^\circ$ ($2167\,\mu\text{s}$ / 444 counts) | $180.0^\circ$ ($2500\,\mu\text{s}$ / 512 counts) |
| **1** | `SERVO_CH_R2C1_LEFT_TOP` | `R2C1` Top-left wing (+ `R1C1` follower) | $0.0^\circ$ ($500\,\mu\text{s}$ / 102 counts) | $30.0^\circ$ ($833\,\mu\text{s}$ / 171 counts) | $150.0^\circ$ ($2167\,\mu\text{s}$ / 444 counts) | $180.0^\circ$ ($2500\,\mu\text{s}$ / 512 counts) |
| **2** | `SERVO_CH_R3C3_RIGHT_BOT` | `R3C3` Bottom-right wing (+ `R4C3` follower) | $0.0^\circ$ ($500\,\mu\text{s}$ / 102 counts) | $30.0^\circ$ ($833\,\mu\text{s}$ / 171 counts) | $150.0^\circ$ ($2167\,\mu\text{s}$ / 444 counts) | $180.0^\circ$ ($2500\,\mu\text{s}$ / 512 counts) |
| **3** | `SERVO_CH_R1C3_RIGHT_TOP` | `R1C3` Top-right wing (+ `R2C3` follower) | $0.0^\circ$ ($500\,\mu\text{s}$ / 102 counts) | $30.0^\circ$ ($833\,\mu\text{s}$ / 171 counts) | $150.0^\circ$ ($2167\,\mu\text{s}$ / 444 counts) | $180.0^\circ$ ($2500\,\mu\text{s}$ / 512 counts) |
| **4** | `SERVO_CH_R1C2_TOP` | `R1C2` Top-center / collar flap | $0.0^\circ$ ($500\,\mu\text{s}$ / 102 counts) | $30.0^\circ$ ($833\,\mu\text{s}$ / 171 counts) | $150.0^\circ$ ($2167\,\mu\text{s}$ / 444 counts) | $180.0^\circ$ ($2500\,\mu\text{s}$ / 512 counts) |
| **5** | `SERVO_CH_R2C2_MID` | `R2C2` Mid-center flap | $0.0^\circ$ ($500\,\mu\text{s}$ / 102 counts) | $30.0^\circ$ ($833\,\mu\text{s}$ / 171 counts) | $150.0^\circ$ ($2167\,\mu\text{s}$ / 444 counts) | $180.0^\circ$ ($2500\,\mu\text{s}$ / 512 counts) |
| **6** | `SERVO_CH_R4C2_BOTTOM` | `R4C2` Bottom-center / hem flap | $0.0^\circ$ ($500\,\mu\text{s}$ / 102 counts) | $30.0^\circ$ ($833\,\mu\text{s}$ / 171 counts) | $150.0^\circ$ ($2167\,\mu\text{s}$ / 444 counts) | $180.0^\circ$ ($2500\,\mu\text{s}$ / 512 counts) |
| **7–15** | Expansion Channels | Auxiliary folding modules | $0.0^\circ$ ($500\,\mu\text{s}$ / 102 counts) | $30.0^\circ$ ($833\,\mu\text{s}$ / 171 counts) | $150.0^\circ$ ($2167\,\mu\text{s}$ / 444 counts) | $180.0^\circ$ ($2500\,\mu\text{s}$ / 512 counts) |

---

## Dual-Core Architecture & Operating Mechanics

The firmware uses FreeRTOS symmetric multiprocessing to cleanly separate real-time hardware motion from the user interface and storage operations:

```
                  +----------------------------------------------+
                  |              ESP32-S3 DUAL CORE              |
                  +----------------------------------------------+
                                |                              |
           CORE 0 (Motion Engine)           CORE 1 (UI, BLE Wireless & System Coordination)
           ----------------------           ------------------------------------------------
           * app_main (Command & Motion)    * ble_host_task (NimBLE GATT Server)
           * Real-time 50Hz PWM Trajectory  * app_telem_task (Priority 3, Adaptive Telemetry)
           * 900ms Fwd / 600ms+500ms Return * app_ui_task (Priority 5, 50ms Debounce)
           * 10ms Inter-Step Delays         * Short Tap vs 3s Hold (BLE Pairing)
           * PCA9685 I2C Bus Management     * Button E-Stop (<500ms tap) & BLE E-Stop (<50ms)
           * NVS Flash Storage Manager      * app_led_task (Priority 3, Status LED Engine)
             (primary writes)               * NVS read-only pre-check
                                \              /
                                 \            /
                               [ FreeRTOS IPC ]
                               - Unified Command Queue (xCommandQueue)
                               - System Event Group (xEventGroupHandle)
```

---

## Factory Preset Library

The firmware is pre-seeded on initial boot with 4 factory folding routines matching the standard **`3 × 4` folding grid** (`Ch 0–6`):

* **Preset 1 (Adult T-Shirt, 4 Steps)**: `Ch 0+1 → Ch 2+3 → Ch 6 → Ch 4`
  - Step 1: Full Left Wing fold ($0^\circ \to 150^\circ \to 0^\circ$, `Ch 0 + Ch 1`)
  - Step 2: Full Right Wing fold ($0^\circ \to 150^\circ \to 0^\circ$, `Ch 2 + Ch 3`)
  - Step 3: Bottom / Hem fold ($0^\circ \to 150^\circ \to 0^\circ$, `Ch 6`)
  - Step 4: Top / Collar fold ($0^\circ \to 150^\circ \to 0^\circ$, `Ch 4`)
* **Preset 2 (Long-Sleeve Shirt, 5 Steps)**: `Ch 1+3 → Ch 4 → Ch 0+1 → Ch 2+3 → Ch 6`
  - Step 1: Parallel top sleeve folds (`Ch 1 + Ch 3`)
  - Step 2: Top / Collar fold (`Ch 4`)
  - Step 3: Left body fold (`Ch 0 + Ch 1`)
  - Step 4: Right body fold (`Ch 2 + Ch 3`)
  - Step 5: Bottom / Hem fold (`Ch 6`)
* **Preset 3 (Trousers / Jeans, 3 Steps)**: `Ch 0+1 → Ch 6 → Ch 4`
  - Step 1: Vertical fold (`Ch 0 + Ch 1`)
  - Step 2: Bottom / Hem fold (`Ch 6`)
  - Step 3: Top waistband fold (`Ch 4`)
* **Preset 4 (Towel / Linen, 4 Steps)**: `Ch 0+1 → Ch 2+3 → Ch 6 → Ch 5+4`
  - Step 1: Left half fold (`Ch 0 + Ch 1`)
  - Step 2: Right quarter fold (`Ch 2 + Ch 3`)
  - Step 3: Bottom / Hem fold (`Ch 6`)
  - Step 4: Mid + Top final fold (`Ch 5 + Ch 4`)

---

## Operator Manual

### 1. Daily Run Mode (Laundry Folding)
1. Place garment centered flat on the folding grid.
2. Short tap (<500ms) any button **B1–B4** to trigger the corresponding routine:
   - **B1**: Adult T-Shirt (Preset 1)
   - **B2**: Long-Sleeve Shirt (Preset 2)
   - **B3**: Trousers / Jeans (Preset 3)
   - **B4**: Towel / Linen (Preset 4)
3. Status LED illuminates **Solid ON** during execution and returns to **Heartbeat** upon completion.

### 2. Emergency Stop (E-Stop)
* A **short tap and release (`<500 ms`)** on any physical button while folding motion is active runs on **Core 1** (`~100 ms` debounce path; holds `>=500 ms` are ignored for E-Stop — BLE `0x02`/`0x03` is the `<50 ms` path), aborts active motion, calls `pca9685_home_all()` (actively commanding & holding all 16 servos at $0^\circ$ with PWM **kept active**, not `FULL_OFF`), and latches `STATE_ESTOP`. The Status LED emits **5 rapid flashes**, then reverts to the idle heartbeat while latched.
* Tap any button again, hold any button for **3 s** (which also enters BLE pairing after clearing E-Stop), or send Opcode `0x02` (`CMD_STOP_SEQUENCE`) over BLE to clear E-Stop back to `STATE_IDLE_RUN`.

### 3. Status LED Visual Feedback Patterns

| Pattern | Sequence Timing | System State | Meaning |
|---|---|---|---|
| **Soft Heartbeat** | 5% duty cycle / 0.5 Hz (100ms ON / 1900ms OFF) | `LED_STATE_IDLE` | Ready for garment / idle |
| **Solid ON** | Continuous ON | `LED_STATE_RUNNING` | Folding routine actively executing |
| **Solid ON (1.0s)** | 1.0s solid ON pulse | `LED_STATE_BLE_CONNECTED` | Phone connected & bonded |
| **Solid ON (2.0s)** | 2.0s solid ON pulse | `LED_STATE_SAVE_SUCCESS` | Preset sequence saved in NVS |
| **Fast Double-Blink** | 100ms ON / 100ms OFF / 100ms ON / 500ms OFF | `LED_STATE_BLE_PAIRING` | BLE Pairing Mode active (indefinite on 0 bonds, 120s for multi-device) |
| **Fast Double-Blink (3.0s)** | 3 double-blinks over 3.0s | `LED_STATE_IDENTIFY` | Visual locator (`CMD_IDENTIFY_ROBOT`, `0x0E`) |
| **Input Error** | 3 fast flashes (60ms ON / 60ms OFF) | `LED_STATE_INPUT_ERROR` | Empty preset or invalid argument |
| **Emergency Stop** | 5 rapid flashes (50ms ON / 50ms OFF) | `LED_STATE_ESTOP` | Emergency stop latched |

---

## BLE Wireless Interface & App Store Test App Playbook

The robot can be fully monitored, calibrated, and controlled using off-the-shelf App Store BLE scanner apps (**nRF Connect for Mobile** or **LightBlue**) on iOS and Android with zero custom code required.

### 1. GATT Services & Characteristics Hierarchy

**Primary Custom Service UUID**: `0000FAB0-0000-1000-8000-00805F9B34FB`

| Characteristic | Short UUID | 128-bit Full UUID | Properties | Descriptors | Description |
|---|---|---|---|---|---|
| **Control Point** | `FAB1` | `0000FAB1-0000-1000-8000-00805F9B34FB` | `Write`, `Write Without Response` | `0x2901` User Desc: *"Fabrica Control Point (FAB1)"* | Command ingress for routine triggers, raw preview, jog calibration, and E-Stop |
| **Telemetry** | `FAB2` | `0000FAB2-0000-1000-8000-00805F9B34FB` | `Read`, `Notify` | CCCD `0x2902`, `0x2901` User Desc: *"Fabrica Status & Telemetry (FAB2)"* | Real-time 31-byte binary packet (10 Hz in motion, 1 Hz idle) |
| **Button Sequences** | `FAB3` | `0000FAB3-0000-1000-8000-00805F9B34FB` | `Read`, `Write`, `Notify` | CCCD `0x2902`, `0x2901` User Desc: *"Fabrica Button Sequences 1-4 (FAB3)"* | Complete 212-byte table of all 4 button folding routines with auto-CRC32 |

**Standard Device Information Service (`0x180A`)**:
- Model Number (`0x2A24`): `"Fabrica-DevKit-v1"`
- Firmware Revision (`0x2A26`): `"v1.13.0"`
- Manufacturer Name (`0x2A29`): `"AIR Robotics"`

---

### 2. Step-by-Step Pairing Walkthrough (nRF Connect / LightBlue)

1. **Pairing Window (Out-of-the-Box Auto-Start or 3-Second Hold)**:
   - **New / Wiped Unit (0 Bonds)**: Fabrica automatically enters **indefinite BLE pairing mode** upon boot, after a bond reset (`B1 + B4` 5s hold), or after a full factory reset (`B1 + B3 + B4` 10s hold / `0x1F`) without requiring any button press. It remains open until the first phone pairs. The Status LED immediately begins a **fast double-blink** (`LED_STATE_BLE_PAIRING`).
   - **Adding a Second Device (Multi-Device Pairing)**: Hold **Button 1 (or any button B1–B4) for 3 seconds**. This opens a **120-second (2-minute) pairing window** for the new device.
   - **Hardware Wipe Shortcuts**:
     - `B1 + B4` (5s chord hold, with `B3` not pressed): Clears BLE bonds from NVS, flashes **3 fast pulses** (`LED_STATE_INPUT_ERROR`), and auto-enters indefinite pairing mode.
     - `B1 + B3 + B4` (10s chord hold): Full Factory Reset (wipes both NVS presets and BLE bonds, homes all 16 servos, and restarts indefinite pairing mode).
   - The device advertises as `Fabrica-XXXX` (where `XXXX` is derived from the ESP32-S3 BT MAC address).
2. **Scan and Connect**:
   - In **nRF Connect** or **LightBlue**, scan for `Fabrica-XXXX` and tap **Connect**.
   - The firmware proactively initiates SMP security: tap **Pair** / **Bond** on the phone prompt.
   - The Status LED illuminates solid ON for 1.0 second (`LED_STATE_BLE_CONNECTED`) confirming the bond.
   - *Future connections reconnect automatically without pressing any buttons!*
3. **Enable Notifications**:
   - In nRF Connect, find service `0000FAB0-...`.
   - Tap the three-down-arrows icon on `FAB2` (`0000FAB2-...`) to subscribe to real-time telemetry notifications.
   - Tap the three-down-arrows icon on `FAB3` (`0000FAB3-...`) to subscribe to button sequence updates.

---

### 3. Ready-to-Paste Hexadecimal Command Cheat Sheet (`FAB1`)

Tap `FAB1` (`0000FAB1-...`), select **Write**, choose format **Byte Array** (or **HEX** in LightBlue), and paste any of the following commands:

#### A. Motion & Routine Execution
| Action | Opcode / Wire Format | Hex Payload to Paste | Description |
|---|---|---|---|
| **Run Preset 1** | `[0x00][0x01]` | `0001` | Execute stored Button 1 routine (Adult T-Shirt) |
| **Run Preset 2** | `[0x00][0x02]` | `0002` | Execute stored Button 2 routine (Long-Sleeve Shirt) |
| **Run Preset 3** | `[0x00][0x03]` | `0003` | Execute stored Button 3 routine (Trousers / Jeans) |
| **Run Preset 4** | `[0x00][0x04]` | `0004` | Execute stored Button 4 routine (Towel / Linen) |
| **Preview Raw Routine** | `[0x01][step_count][steps...]` | `0102010000010100` | Stateless preview: Step 1 (Ch 0), Step 2 (Ch 1) without modifying NVS |
| **Stop Motion / Clear** | `[0x02]` | `02` | Clean stop, exit calibration, or clear latched E-Stop |
| **Emergency Stop** | `[0x03]` | `03` | Fast-path abort (<50ms), home all 16 channels to $0^\circ$, latch `STATE_ESTOP` |

#### B. Live Servo Jog Calibration
*Transitions the robot into `STATE_CALIBRATING` with 10s stationary thermal cutoff and 15s inactivity auto-home.*

| Channel | Target Angle | Hex Payload to Paste | Physical Flap (`config.h`) |
|---|---|---|---|
| **Ch 0** | $0^\circ$ (Flat) | `0D0000` | `R4C1` Bottom-left wing flat |
| **Ch 0** | $45^\circ$ | `0D002D` | `R4C1` Bottom-left wing $45^\circ$ |
| **Ch 0** | $90^\circ$ | `0D005A` | `R4C1` Bottom-left wing vertical |
| **Ch 0** | $150^\circ$ (Fold target) | `0D0096` | `R4C1` Bottom-left wing fold target *(`180°` / `0xB4` is the raw electrical limit)* |
| **Ch 1** | $90^\circ$ | `0D015A` | `R2C1` Top-left wing vertical |
| **Ch 2** | $90^\circ$ | `0D025A` | `R3C3` Bottom-right wing vertical |
| **Ch 3** | $90^\circ$ | `0D035A` | `R1C3` Top-right wing vertical |
| **Ch 4** | $90^\circ$ | `0D045A` | `R1C2` Top-center / collar flap vertical |
| **Ch 5** | $90^\circ$ | `0D055A` | `R2C2` Mid-center flap vertical |
| **Ch 6** | $90^\circ$ | `0D065A` | `R4C2` Bottom-center / hem flap vertical |

#### C. Preset Configuration & Synchronization
| Action | Opcode / Wire Format | Hex Payload to Paste | Description |
|---|---|---|---|
| **Save Preset 1 (Compact)** | `[0x0A][preset_id][step_count][steps...]` | `0A0102010000010100` | Program Preset 1 with 2 steps (Ch 0, then Ch 1). Auto-calculates CRC32. |
| **Sync Presets (`FAB3`)** | `[0x0B]` | `0B` | Triggers immediate 212-byte table notification on `FAB3` |
| **Restore Factory Presets**| `[0x0C]` | `0C` | Restores Presets 1–4 to hardcoded defaults in NVS |
| **Visual Robot Locator** | `[0x0E]` | `0E` | Pulses Status LED for 3.0s (`LED_STATE_IDENTIFY`) |
| **Request Telemetry** | `[0x10]` | `10` | Requests immediate single-shot 31-byte notification on `FAB2` |
| **Pause Telemetry Stream** | `[0x11][0x00]` | `1100` | Pauses periodic background streaming loop |
| **Resume Telemetry Stream**| `[0x11][0x01]` | `1101` | Resumes periodic background streaming loop |
| **Full Factory Reset** | `[0x1F]` | `1F` | Wipes presets and BLE bonds, homes all 16 servos, disconnects central, and restarts indefinite pairing mode |

---

### 4. 31-Byte Real-Time Telemetry Decoder Cheat Sheet (`FAB2`)

When subscribed to `FAB2`, notifications arrive formatted as a packed 31-byte Little-Endian struct:

```
Byte Offset:   0  1  2  3  4  5 [6-7] [8 .. 23]  24 [25-26] 27 28 [29-30]
Field:        [S][L][B][I][T][P][ELAP] [ANGLES] [ST] [HEAP] [R][E] [SEQ ]
```

| Offset | Length | Field Name | Type | Value Interpretation |
|---|---|---|---|---|
| **0** | 1B | `system_state` | `uint8_t` | `0` = IDLE, `1` = RUNNING_MOTION, `2` = ESTOP, `3` = Reserved, `4` = CALIBRATING |
| **1** | 1B | `led_state` | `uint8_t` | `0` = IDLE, `1` = RUNNING, `2` = SAVE_SUCCESS, `3` = INPUT_ERROR, `4` = ESTOP, `5` = PAIRING, `6` = CONNECTED, `7` = IDENTIFY |
| **2** | 1B | `active_button_id`| `uint8_t` | Currently executing preset slot (`1–4`), or `0` for raw preview / idle |
| **3** | 1B | `current_step_idx` | `uint8_t` | Active 0-based step index (`0–15`) |
| **4** | 1B | `total_steps` | `uint8_t` | Total steps in active routine (`0–16`) |
| **5** | 1B | `step_progress_pct`| `uint8_t` | Mid-sweep progress percentage ($0\% \text{ to } 100\%$) |
| **6–7** | 2B | `elapsed_step_time_ms`| `uint16_t` (LE) | Elapsed time in active step (milliseconds, Little-Endian) |
| **8–23** | 16B | `channel_angles` | `uint8_t[16]` | Live commanded angles ($0^\circ \text{ to } 180^\circ$) for servo channels 0 to 15 |
| **24** | 1B | `last_cmd_status` | `uint8_t` | `0` = OK, `1` = ERR_BUSY, `2` = ERR_INVALID_STEP, `3` = ERR_MOTOR_BOUNDS, `4` = ERR_ROUTINE_FULL, `5` = ERR_CRC_MISMATCH, `6` = ERR_INVALID_ARG |
| **25–26**| 2B | `free_heap_kb` | `uint16_t` (LE) | Current free internal SRAM in KB (~267 KB; 274 KB observed on boot) |
| **27** | 1B | `ble_rssi_dbm` | `int8_t` | Connected central RSSI in dBm (signed int8, `-128` when disconnected) |
| **28** | 1B | `error_code` | `uint8_t` | Hardware fault bitmask (`BIT0` = I2C Fault, `BIT1` = NVS Fault, `BIT2` = E-Stop Active) |
| **29–30**| 2B | `sequence_counter` | `uint16_t` (LE) | Monotonically increasing packet counter for drop detection |

---

### 5. Programming Custom Sequences on `FAB3`

`FAB3` accepts **3 write formats** (rejected with `CMD_STATUS_ERR_BUSY` while motion is active or E-Stop is latched; emits a 212-byte table notification after saving):

1. **Full 4-Button Table (`212 B`)**: 4 × `53 B` packed `fold_routine_t` structs (`[1B step_count][16 × 3B fold_step_t][4B IEEE 802.3 CRC32 LE]`). All 4 slots are validated atomically before committing to NVS.
2. **Single-Button Slot (`54 B`)**: `[1B preset_id (1–4)][53B fold_routine_t]` with valid IEEE 802.3 CRC32.
3. **Compact Single-Button (`5–50 B`)**: `[1B preset_id (1–4)][1B step_count (1–16)][3B × step_count]`
   - Each step is 3 bytes: `[motor_count (1–2)][motor_id_1][motor_id_2]`
   - Example: `01 02 01 00 00 01 01 00` saves a 2-step routine to Preset 1 (Step 1 moves Ch 0, Step 2 moves Ch 1).
   - The firmware automatically zero-pads unused steps and computes the valid IEEE 802.3 CRC32 before committing to NVS flash.

---

## Configuration, Storage & Partition Layout

### `sdkconfig.defaults` Highlights
* **Flash**: `4MB`, `DIO`, `40MHz` (no PSRAM used — any `ESP32-S3-DevKitC-1` with ≥4 MB flash works; `N16R8` is the recommended SKU, extra flash/PSRAM currently unused)
* **CPU / RTOS**: `240 MHz` dual-core, `CONFIG_FREERTOS_HZ=1000` (1 ms tick)
* **UART Console**: `115200` baud
* **NimBLE (Core 1)**: `CONFIG_BT_NIMBLE_MAX_CONNECTIONS=1`, `CONFIG_BT_NIMBLE_MAX_BONDS=4` (FIFO eviction when full), `CONFIG_BT_NIMBLE_ATT_PREFERRED_MTU=512`, `CONFIG_BT_NIMBLE_NVS_PERSIST=y`

### Flash Partition Table (`4 MB` Default)
| Name | Type / Subtype | Offset | Size | Purpose |
|---|---|---|---|---|
| `nvs` | `data` / `nvs` | `0x9000` | `0x6000` (`24 KB`) | Saved button routines & BLE peer bonds |
| `phy_init` | `data` / `phy` | `0xF000` | `0x1000` (`4 KB`) | Radio PHY calibration data |
| `factory` | `app` / `factory` | `0x10000` | `0x100000` (`1024 KB`) | Fabrica firmware binary |

### NVS Namespace & Keys
* **Namespace**: `fabrica`
* **Keys**: `preset_init` (first-boot seeding sentinel), `preset_1`–`preset_4` (53-byte `fold_routine_t` blobs with IEEE 802.3 CRC32)

### `Makefile` Targets
* `make all` / `make build` — `idf.py build`
* `make flash` — `idf.py flash`
* `make monitor` — `idf.py monitor`
* `make clean` — `idf.py fullclean`
* `make test` — Compile and run all 11 host unit/integration test suites with `gcc -Wall -Wextra -Werror`

---

## Build & Test Instructions

### 1. Host-Based Unit, Integration & Stress Testing
Run the complete host test harness validating all firmware layers (Headers, UI, PCA9685, Storage, Motion, State Machine, E2E Stress, NimBLE Transport, Remote Commands, Telemetry, and Full BLE Integration):
```bash
make test
```
All **11 test suites** execute in $<2\text{s}$ with **883 automated checks passing** under `-Wall -Wextra -Werror`:
```
- test/test_headers.c          (69 checks)
- test/test_ui_subsystem.c     (65 checks)
- test/test_pca9685.c          (78 checks)
- test/test_storage.c          (67 checks)
- test/test_motion.c           (74 checks)
- test/test_state_machine.c    (89 checks)
- test/test_e2e_stress.c       (67 checks)
- test/test_ble_transport.c    (117 checks)
- test/test_remote_cmd.c       (82 checks)
- test/test_telemetry.c        (77 checks)
- test/test_ble_integration.c  (98 checks - including 200-cycle endurance run)
--------------------------------------------------------------------------------
Total: 883 / 883 checks passed (100% Success)
```

### 2. ESP-IDF Target Compilation
Activate the ESP-IDF environment in your shell first (if `idf.py` is not already in `PATH`):
```bash
# Standard ESP-IDF installation:
. ~/esp/esp-idf/export.sh

# Or, if installed via ESP-IDF Installation Manager (EIM):
. ~/.espressif/tools/activate_idf_v6.1.sh
```
To make `idf.py` available in every new terminal session, add the appropriate `. ... > /dev/null` line to your `~/.bashrc` (or `~/.zshrc`).

Build the firmware binary targeting the ESP32-S3-DevKitC-1:
```bash
idf.py set-target esp32s3
idf.py build
```

### 3. Flashing & Serial Monitor
**Before flashing:** Unplug the external `5 V` servo power supply — never connect USB-C and external `5 V` at the same time.

Identify the attached ESP32-S3 serial port:
- **Linux** (`ls /dev/ttyUSB* /dev/ttyACM*`): add your user to `dialout` once if permission is denied (`sudo usermod -a -G dialout $USER`, then log out and back in).
- **macOS**: `ls /dev/cu.*` (expect `/dev/cu.usbserial-*` or `/dev/cu.usbmodem*`).
- **Windows**: `mode` or **Device Manager → Ports (COM & LPT)** (e.g., `COM3`). Use Git Bash, WSL, or MinGW for `make test`.

```bash
# Linux: list serial ports
ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null

# Linux: list serial ports with device/chip names
ls -l /dev/serial/by-id/

# Linux: list raw USB devices (shows Espressif / CP210x / CH340 bridges)
lsusb

# Auto-detect and identify the ESP32 chip (requires active ESP-IDF env)
python -m esptool chip-id
```

Flash the firmware to an attached ESP32-S3-DevKitC-1 and monitor diagnostic output (if flashing fails to connect, hold **`BOOT`**, tap **`RST` (or `EN`)**, release **`BOOT`**, and retry):
```bash
idf.py -p /dev/ttyACM0 flash monitor
```
Press `Ctrl+]` to exit the serial monitor.
