# Fabrica Docs — Real Photography & Video Shot List (`MEDIA_TODO.md`)

All dark `PHOTO PLACEHOLDER` boxes have been removed from live documentation pages so first-time builders never encounter unfinished placeholder boxes, and all circuit/architecture/perfboard/enclosure diagrams have been replaced with crisp, verified schematics.

Drop real photographs, screenshots, and short instructional clips into the exact paths below as hardware prototypes are filmed — then add `<Img>` or `<Video>` tags on the matching pages.

---

## 1 · Real Build Photos & App Screenshots Needed (10 Slots)

| # | Target Asset Path (`docs/src/assets/...`) | Target Page | Shot Description |
|---|---|---|---|
| 1 | `photos/plan/parts-kit.jpg` | `plan/bill-of-materials.mdx` | Overhead flat-lay of all BOM electronics, fasteners, connectors, and printed modules |
| 2 | `photos/plan/tools-laid-out.jpg` | `plan/tools.mdx` | Overhead flat-lay of soldering iron, solder, multimeter, strippers, hex keys, hobby knife, safety glasses |
| 3 | `photos/print/cleanup-brim-removal.jpg` | `print/post-processing.mdx` | Close-up trimming the 5 mm brim off a flap axle + testing a `frame_joiner` drop-in |
| 4 | `photos/electronics/pdb-soldered.jpg` | `electronics/power-board.mdx` | Top + underside macro photo of soldered `90 × 70 mm` perfboard power section (`MF-R500`, `IRF4905`, `P6KE6.8A`, `1N5819`, `2 × 2200 µF`, XT30/JST-VH, 18 AWG buses) |
| 5 | `photos/electronics/esp-pca-wired.jpg` | `electronics/controller-wiring.mdx` | Photo of `ESP32-S3-DevKitC-1` and `PCA9685` seated in female headers on the `90 × 70 mm` perfboard with I²C, `3V3`, `OE→GND`, and `470 µF` cap visible |
| 6 | `photos/electronics/buttons-led-wired.jpg` | `electronics/buttons-and-led.mdx` | Underside photo of `interface_panel` showing 4 × 16 mm buttons daisy-chained to GND + 5 mm LED with `220 Ω` resistor in heat-shrink terminating in the 6-pin JST-XH plug |
| 7 | `photos/electronics/servo-cables-labeled.jpg` | `electronics/servo-wiring.mdx` | Photo of row-matched servo extension cables taped at joints and labeled `CH 0`–`CH 5` + close-up of PCA9685 plug polarity (Orange/Red/Brown) |
| 8 | `photos/firmware/idf-monitor-boot.png` | `firmware/flash.mdx` | Real terminal screenshot of `idf.py -p /dev/ttyUSB0 flash monitor` showing clean boot logs (`PCA9685 driver ready`, `Fabrica-XXXX`) |
| 9 | `photos/app/app-control-screen.png` | `app/pair-and-control.mdx` | Real phone screenshot of AIR Robotics app **Control** tab (`Button 1–4`, Emergency Stop, connected `Fabrica-XXXX`) |
| 10 | `photos/app/app-sequencer-screen.png` | `app/pair-and-control.mdx` | Real phone screenshot of AIR Robotics app **Timeline Sequencer** tab (`ADD MOTION STEP`, `PREVIEW ON ROBOT`, `SAVE TO BUTTON`) |

---

## 2 · CAD Renders Currently Standing In for Real Photos (6 Slots)

Replace these with real workshop photography when available (keep the same filenames — no `.mdx` path changes required):

1. `photos/print/plate-flap-on-bed.jpg` (`print/settings-and-slicing.mdx`) — real printer bed photo of a flap printed vertically on edge with 5 mm brim
2. `photos/assemble/motorized-servo-mounted.jpg` (`assemble/motorized-modules.mdx`) — real MG996R + horn/adapter mounted inside `motorized_frame` with M3 screws
3. `photos/assemble/follower-pivot-pin.jpg` (`assemble/follower-modules.mdx`) — real close-up of `end_pivot_pin` snapped flush into follower knuckle
4. `photos/assemble/grid-joined-top.jpg` (`assemble/base-and-grid.mdx`) — real overhead photo of assembled `3 × 4` grid with channel overlays (`Ch 0–5`)
5. `photos/assemble/case-boards-mounted.jpg` (`assemble/interface-enclosure.mdx`) — real lid-off photo of the `90 × 70 mm` perfboard seated in `interface_case`
6. `photos/assemble/final-wired-robot.jpg` (`assemble/final-wiring-and-poweron.mdx`) — real photo of finished wired robot (top view + underside cable routing)

---

## 3 · Recommended Instructional Videos (`docs/src/assets/videos/`)

Short 15–45 s MP4/WebM clips (muted/captioned) using the `<Video>` component:

| Priority | File (`docs/src/assets/videos/...`) | Target Page | What to Film |
|---|---|---|---|
| **P0** | `first-tshirt-fold.mp4` | `index.mdx` & `use/calibration.mdx` | Lay T-shirt flat → tap `B1` → full fold cycle → lift neatly folded shirt (15–20 s) |
| **P0** | `bench-zero-servos.mp4` | `firmware/bench-test.mdx` | Plug in 5 V → bare splines with tape flags snap to `0°` → tap `B1` & E-Stop → unplug at `0°` (30 s) |
| **P0** | `motorized-module-assembly.mp4` | `assemble/motorized-modules.mdx` | Bolt horn to adapter → press onto zeroed spline (45° diamond) → slide into bay → seat flap flat (45 s) |
| **P1** | `follower-coupling.mp4` | `assemble/follower-modules.mdx` | Click `end_pivot_pin` home → push `drive_coupler` 12 mm into both flaps flat at `0°` → drop `frame_joiner` (25 s) |
| **P1** | `grid-joiners-and-case.mp4` | `assemble/base-and-grid.mdx` | Drop `frame_joiner` dovetails flush into grid seams and seat `interface_case` (20 s) |
| **P1** | `multimeter-power-test.mp4` | `electronics/power-board.mdx` | Power-OFF continuity short check → live DC volts check on Branch A (`5.0 V`) and Branch B (`4.75 V`) (30 s) |
| **P2** | `ble-pair-and-sequencer.mp4` | `app/pair-and-control.mdx` | Hold button 3 s → fast double-blink LED → pair `Fabrica-XXXX` → build & save Sequencer routine (35 s) |
| **P2** | `print-fit-checks.mp4` | `print/post-processing.mdx` | Go/no-go fit check: flap axle spin, coupler in diamond socket, joiner drop-in (20 s) |
