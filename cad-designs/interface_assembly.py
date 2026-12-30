"""
Fabrica Cloth Folding Robot - Interface Module Assembly (Consumer-Grade 90 x 70 mm Perfboard Enclosure)
Part of Phase 5: Interface Module & Electronics Enclosure.

Integrates:
1. Interface Case (interface_case.py) - Consumer chassis (140 x 120 x 44 mm) with underside M2 hex nut traps
2. Interface Panel (interface_panel.py) - Beveled consumer top deck (140 x 120 x 3.2 mm) with hidden internal snaps
3. Unified 90 x 70 mm Perfboard (ESP32-S3-DevKitC-1 @ Col 12 + PCA9685 + 5V Power Protection + 6-Pin Lid Header)
4. 4x M2 x 8 mm Screws + 4x M2 Captive Hex Nuts (seated flush/recessed inside flat underside)
5. 4x Standardized Ø16.0 mm Tactile Push Buttons (@ Y = 46.0 mm, 30.0 mm pitch)
6. 1x Centered Ø6.0 mm Status LED Diffuser (@ X = 70.0 mm, Y = 86.0 mm)
"""

import os
import sys
import math
import importlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import FreeCAD as App
import Part
import params
from P11_interface_case import construct_interface_case
from P12_interface_panel import construct_interface_panel

importlib.reload(params)


def construct_button_16mm_cad_reference():
    """CAD Reference solid for standard 16mm momentary tactile push button switch."""
    bezel = Part.makeCylinder(9.0, 2.0, App.Vector(0, 0, 0))
    body = Part.makeCylinder(7.8, 14.5, App.Vector(0, 0, -14.5))
    actuator = Part.makeCylinder(6.5, 3.2, App.Vector(0, 0, 2.0))
    terminals = Part.makeBox(4.0, 1.0, 5.5, App.Vector(-2.0, -0.5, -20.0))
    return bezel.fuse([body, actuator, terminals]).removeSplitter()


def construct_led_diffuser_cad_reference():
    """CAD Reference solid for standard 5 mm T-1 3/4 round LED (Ø5.0 mm body, Ø5.9 x 1.0 mm flange)."""
    flange = Part.makeCylinder(2.95, 1.0, App.Vector(0, 0, 0))
    body = Part.makeCylinder(2.50, 5.1, App.Vector(0, 0, 1.0))
    dome = Part.makeSphere(2.50, App.Vector(0, 0, 6.1))
    legs = Part.makeBox(1.5, 0.6, 10.0, App.Vector(-0.75, -0.3, -10.0))
    return flange.fuse([body, dome, legs]).removeSplitter()


def construct_m2_fastener_pair_reference(board_top_z, hex_pocket_ceiling_z):
    """
    CAD Reference for one M2 x 8 mm pan-head screw (top-down through perfboard)
    mated with one DIN 934 M2 hex nut (4.0 mm AF x 1.6 mm H) seated inside the underside hex trap.
    """
    # M2 x 8 mm screw: head sits on top of perfboard, shaft goes down 8 mm into captive hex nut
    head = Part.makeCylinder(1.85, 1.4, App.Vector(0, 0, board_top_z))
    shaft = Part.makeCylinder(0.95, 8.0, App.Vector(0, 0, board_top_z - 8.0))
    screw = head.fuse(shaft).removeSplitter()

    # DIN 934 M2 hex nut: 4.0 mm across flats, 1.6 mm tall, seated flush against hex_pocket_ceiling_z
    af = 4.0
    r_c = (af / 2.0) / math.cos(math.pi / 6.0)
    nut_z0 = hex_pocket_ceiling_z - 1.6
    pts = [App.Vector(r_c * math.cos(math.radians(i * 60)), r_c * math.sin(math.radians(i * 60)), nut_z0) for i in range(6)]
    pts.append(pts[0])
    nut = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 0, 1.6))
    nut_bore = Part.makeCylinder(0.95, 2.0, App.Vector(0, 0, nut_z0 - 0.2))
    nut = nut.cut(nut_bore)
    return screw, nut


def construct_unified_perfboard_cad_reference():
    """
    CAD Reference solid for the unified 90.0 x 70.0 mm double-sided perfboard
    matching firmware/circuits/perfboard_90x70_wiring.png:
      - Left edge (Col 1-6): 5V XT30/JST-VH power-in, fuse, MOSFET, caps, 6-pin JST-XH lid header
      - Left-Center (Col 7-17, centerline X_pb = 36.11 mm): ESP32-S3-DevKitC-1 with dual USB-C facing Y=0
      - Right (Col 22-30): PCA9685 16-ch PWM driver with 16x 3-pin servo headers along right/rear
    """
    pb_w = params.PERFBOARD_WIDTH      # 90.0 mm
    pb_d = params.PERFBOARD_HEIGHT     # 70.0 mm
    t_pcb = params.PERFBOARD_THICKNESS # 1.6 mm

    board = Part.makeBox(pb_w, pb_d, t_pcb)
    holes = []
    for dx in [-params.PERFBOARD_PITCH_X / 2.0, params.PERFBOARD_PITCH_X / 2.0]:
        for dy in [-params.PERFBOARD_PITCH_Y / 2.0, params.PERFBOARD_PITCH_Y / 2.0]:
            holes.append(Part.makeCylinder(1.1, t_pcb + 1.0, App.Vector(pb_w / 2.0 + dx, pb_d / 2.0 + dy, -0.5)))
    board = board.cut(Part.makeCompound(holes))

    # Power section (bottom-left) & 6-pin JST-XH lid harness header (mid-left)
    xt30 = Part.makeBox(9.0, 6.5, 7.0, App.Vector(4.0, 5.0, t_pcb))
    cap_c3 = Part.makeCylinder(5.0, 14.0, App.Vector(12.0, 32.0, t_pcb))
    cap_c1 = Part.makeCylinder(5.0, 14.0, App.Vector(57.0, 9.0, t_pcb))
    jst6 = Part.makeBox(6.0, 17.5, 7.0, App.Vector(7.5, 44.0, t_pcb))

    # ESP32-S3-DevKitC-1 centered at X_pb = 36.11 mm (Col 12), dual USB-C facing front (Y=0)
    esp_cx = 36.11
    esp_w = 27.9
    esp_pcb = Part.makeBox(esp_w, 58.0, 5.0, App.Vector(esp_cx - esp_w / 2.0, 5.0, t_pcb + 2.0))
    esp_shield = Part.makeBox(18.0, 22.0, 3.2, App.Vector(esp_cx - 9.0, 37.0, t_pcb + 7.0))
    esp_usb1 = Part.makeBox(9.0, 7.5, 3.2, App.Vector(esp_cx - 10.0, 3.5, t_pcb + 7.0))
    esp_usb2 = Part.makeBox(9.0, 7.5, 3.2, App.Vector(esp_cx + 1.0, 3.5, t_pcb + 7.0))

    # PCA9685 mounted on right half (Col 22..30)
    pca_pcb = Part.makeBox(25.4, 60.0, 4.0, App.Vector(60.0, 5.0, t_pcb + 3.0))
    pca_term = Part.makeBox(9.0, 10.0, 10.0, App.Vector(60.5, 38.0, t_pcb + 7.0))
    pca_hdrs = Part.makeBox(8.0, 48.0, 9.0, App.Vector(76.5, 12.0, t_pcb + 7.0))
    pca_cap = Part.makeCylinder(4.0, 10.0, App.Vector(66.0, 20.0, t_pcb + 7.0))

    return board.fuse([
        xt30, cap_c3, cap_c1, jst6,
        esp_pcb, esp_shield, esp_usb1, esp_usb2,
        pca_pcb, pca_term, pca_hdrs, pca_cap,
    ]).removeSplitter()


def build_assembly():
    """
    Constructs and positions all parts for the Consumer Interface Assembly
    with the unified 90 x 70 mm single perfboard and M2 captive hex nut mounting.
    """
    for doc_name in list(App.listDocuments().keys()):
        App.closeDocument(doc_name)
    doc = App.newDocument("InterfaceAssemblyDoc")

    w = params.INTERFACE_PANEL_WIDTH
    h_case = params.INTERFACE_CASE_HEIGHT
    t_panel = params.INTERFACE_PANEL_THICK
    board_seat_z = params.INTERFACE_FLOOR_THICK + params.PERFBOARD_STANDOFF_H  # 8.5 mm
    board_top_z = board_seat_z + params.PERFBOARD_THICKNESS                  # 10.1 mm

    # 1. Interface Case (chassis):
    case = construct_interface_case()

    # 2. Interface Panel (consumer top faceplate):
    deck = construct_interface_panel()

    # 3. Unified 90 x 70 mm Perfboard (seated on 4x M2 standoffs at Z = 8.5 mm):
    perfboard = construct_unified_perfboard_cad_reference()
    perfboard.translate(App.Vector(
        params.PERFBOARD_CENTER_X - params.PERFBOARD_WIDTH / 2.0,
        params.PERFBOARD_CENTER_Y - params.PERFBOARD_HEIGHT / 2.0,
        board_seat_z
    ))

    # 4. 4x M2 x 8 mm Screws + 4x M2 Captive Hex Nuts:
    fasteners = []
    for dx in [-params.PERFBOARD_PITCH_X / 2.0, params.PERFBOARD_PITCH_X / 2.0]:
        for dy in [-params.PERFBOARD_PITCH_Y / 2.0, params.PERFBOARD_PITCH_Y / 2.0]:
            screw, nut = construct_m2_fastener_pair_reference(board_top_z, params.M2_HEX_POCKET_DEPTH)
            screw.translate(App.Vector(params.PERFBOARD_CENTER_X + dx, params.PERFBOARD_CENTER_Y + dy, 0))
            nut.translate(App.Vector(params.PERFBOARD_CENTER_X + dx, params.PERFBOARD_CENTER_Y + dy, 0))
            fasteners.extend([screw, nut])
    fasteners_compound = Part.makeCompound(fasteners)

    # 5. 4x Ø16.0 mm Tactile Push Buttons:
    btn_pitch = params.BUTTON_PITCH
    btn_cx = w / 2.0
    btn_y = params.BUTTON_ROW_Y
    btn_xs = [btn_cx - 1.5 * btn_pitch, btn_cx - 0.5 * btn_pitch, btn_cx + 0.5 * btn_pitch, btn_cx + 1.5 * btn_pitch]

    buttons = []
    for bx in btn_xs:
        btn = construct_button_16mm_cad_reference()
        btn.translate(App.Vector(bx, btn_y, h_case + t_panel))
        buttons.append(btn)

    # 6. Centered Standard 5 mm Status LED seated inside captive snap-in collet pocket (flange @ Z = 41.7..42.7 mm):
    led = construct_led_diffuser_cad_reference()
    led.translate(App.Vector(btn_cx, params.LED_CENTER_Y, 41.7))

    # Add objects to document with distinct consumer-product color palette:
    obj_case = doc.addObject("Part::Feature", "InterfaceCase")
    obj_case.Shape = case
    if hasattr(obj_case, "ViewObject") and obj_case.ViewObject:
        obj_case.ViewObject.ShapeColor = (0.18, 0.22, 0.26)  # Matte Charcoal Slate

    obj_deck = doc.addObject("Part::Feature", "InterfacePanel")
    obj_deck.Shape = deck
    if hasattr(obj_deck, "ViewObject") and obj_deck.ViewObject:
        obj_deck.ViewObject.ShapeColor = (0.94, 0.94, 0.92)  # Matte Warm Off-White

    obj_pb = doc.addObject("Part::Feature", "Unified_Perfboard_90x70")
    obj_pb.Shape = perfboard
    if hasattr(obj_pb, "ViewObject") and obj_pb.ViewObject:
        obj_pb.ViewObject.ShapeColor = (0.12, 0.45, 0.22)    # Perfboard Green

    obj_hw = doc.addObject("Part::Feature", "M2_Screws_And_Hex_Nuts")
    obj_hw.Shape = fasteners_compound
    if hasattr(obj_hw, "ViewObject") and obj_hw.ViewObject:
        obj_hw.ViewObject.ShapeColor = (0.72, 0.74, 0.78)    # Brushed Stainless Steel

    btn_colors = [(0.16, 0.45, 0.85), (0.18, 0.68, 0.38), (0.92, 0.68, 0.14), (0.85, 0.22, 0.22)]
    for i, b in enumerate(buttons):
        obj_b = doc.addObject("Part::Feature", f"Button_{i+1}")
        obj_b.Shape = b
        if hasattr(obj_b, "ViewObject") and obj_b.ViewObject:
            obj_b.ViewObject.ShapeColor = btn_colors[i % len(btn_colors)]

    obj_led = doc.addObject("Part::Feature", "StatusLED")
    obj_led.Shape = led
    if hasattr(obj_led, "ViewObject") and obj_led.ViewObject:
        obj_led.ViewObject.ShapeColor = (0.18, 0.82, 0.92)   # Cyan Diffuser

    doc.recompute()

    # Export full multi-body assembly compound:
    assy_compound = Part.makeCompound([case, deck, perfboard, fasteners_compound] + buttons + [led])
    out_dir = params.EXPORT_DIR
    os.makedirs(out_dir, exist_ok=True)
    step_path = os.path.join(out_dir, "interface_assembly.step")
    stl_path = os.path.join(out_dir, "interface_assembly.stl")
    for p in (step_path, stl_path):
        if os.path.exists(p):
            os.remove(p)
    assy_compound.exportStep(step_path)
    assy_compound.exportStl(stl_path)
    print("=== Consumer Interface Assembly Exported Successfully ===")
    print("STEP:", step_path)
    print("STL:", stl_path)
    print("BoundBox:", assy_compound.BoundBox)
    print(f"Total Volume: {assy_compound.Volume:.2f} mm3")

    return doc


def main():
    build_assembly()


main()
