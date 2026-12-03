"""
Fabrica Cloth Folding Robot - Interface Module Assembly (Compact High-Capacity Enclosure)
Part of Phase 5: Interface Module & Electronics Enclosure.

Integrates 3 Boards + User Interface Controls in a Compact Flat Horizontal Rectangular Box Enclosure:
1. Interface Case (interface_case.py) - Compact lower electronics chassis (140.0 x 120.0 x 45.0mm) with integrated male dovetail @ X=70.0mm
2. Interface Control Faceplate (interface_panel.py) - Compact top deck (140.0 x 120.0 x 3.0mm) with round LED window
3. Power Distribution Board (PDB) / Buck Converter (CAD Reference - Left Bay @ X=25mm, Y=60mm)
4. ESP32 DevKit V1 / NodeMCU-32S Microcontroller Board (CAD Reference - Front-Right Bay @ X=88mm, Y=32mm)
5. PCA9685 16-Channel 12-Bit PWM Servo Driver Board (CAD Reference - Rear-Right Bay @ X=88mm, Y=88mm)
6. 4x Standardized Ø16.0mm Round Tactile Push Buttons (CAD Reference - Inline row @ Y=54mm)
7. Circular Round Status LED Diffuser / Indicator (CAD Reference @ X=70mm, Y=86.4mm)
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import FreeCAD as App
import Part
import params
from interface_case import construct_interface_case
from interface_panel import construct_interface_panel

def construct_pca9685_cad_reference():
    """
    CAD Reference solid for PCA9685 16-Channel PWM Servo Driver Board.
    PCB Footprint: 62.5 x 25.4 x 1.6mm with 4x M2.5 mounting holes (55.88 x 19.05mm pitch).
    """
    w = 62.5
    d = 25.4
    t_pcb = 1.6
    
    pcb = Part.makeBox(w, d, t_pcb)
    pitch_x = 55.88
    pitch_y = 19.05
    holes = []
    for dx in [-pitch_x / 2.0, pitch_x / 2.0]:
        for dy in [-pitch_y / 2.0, pitch_y / 2.0]:
            h = Part.makeCylinder(1.25, t_pcb + 1.0, App.Vector(w / 2.0 + dx, d / 2.0 + dy, -0.5))
            holes.append(h)
    pcb = pcb.cut(Part.makeCompound(holes))
    
    term = Part.makeBox(10.0, 8.0, 10.0, App.Vector(2.0, d / 2.0 - 4.0, t_pcb))
    headers = Part.makeBox(52.0, 8.0, 9.0, App.Vector(w / 2.0 - 26.0, d - 9.0, t_pcb))
    ic = Part.makeBox(8.0, 8.0, 2.0, App.Vector(w / 2.0 - 4.0, 4.0, t_pcb))
    cap = Part.makeCylinder(3.5, 9.0, App.Vector(15.0, 8.0, t_pcb))
    
    return pcb.fuse([term, headers, ic, cap]).removeSplitter()

def construct_esp32_cad_reference():
    """
    CAD Reference solid for ESP32 DevKit V1 (WROOM-32 / ESP-32S).
    PCB Footprint: 51.5 x 28.5 x 1.6mm with 4x M3 mounting holes (46.0 x 23.0mm pitch).
    """
    w = 51.5
    d = 28.5
    t_pcb = 1.6
    
    pcb = Part.makeBox(w, d, t_pcb)
    pitch_x = 46.0
    pitch_y = 23.0
    holes = []
    for dx in [-pitch_x / 2.0, pitch_x / 2.0]:
        for dy in [-pitch_y / 2.0, pitch_y / 2.0]:
            h = Part.makeCylinder(1.5, t_pcb + 1.0, App.Vector(w / 2.0 + dx, d / 2.0 + dy, -0.5))
            holes.append(h)
    pcb = pcb.cut(Part.makeCompound(holes))
    
    shield = Part.makeBox(18.0, 25.5, 3.0, App.Vector(w - 20.0, (d - 25.5) / 2.0, t_pcb))
    usb = Part.makeBox(8.0, 6.0, 3.0, App.Vector(-1.5, (d - 6.0) / 2.0, t_pcb))
    h1 = Part.makeBox(38.0, 2.5, 4.5, App.Vector(6.0, 1.0, -4.5))
    h2 = Part.makeBox(38.0, 2.5, 4.5, App.Vector(6.0, d - 3.5, -4.5))
    btn1 = Part.makeBox(4.0, 3.5, 2.0, App.Vector(2.0, 3.0, t_pcb))
    btn2 = Part.makeBox(4.0, 3.5, 2.0, App.Vector(2.0, d - 6.5, t_pcb))
    
    return pcb.fuse([shield, usb, h1, h2, btn1, btn2]).removeSplitter()

def construct_pdb_cad_reference():
    """
    CAD Reference solid for 5V/6V High-Current Power Distribution Board with screw terminals.
    Oriented along Y: 32.0mm (X) x 45.0mm (Y) x 1.6mm with 4x M3 mounting holes (24.0 x 37.0mm pitch).
    """
    w = 32.0
    d = 45.0
    t_pcb = 1.6
    
    pcb = Part.makeBox(w, d, t_pcb)
    pitch_x = 24.0
    pitch_y = 37.0
    holes = []
    for dx in [-pitch_x / 2.0, pitch_x / 2.0]:
        for dy in [-pitch_y / 2.0, pitch_y / 2.0]:
            h = Part.makeCylinder(1.5, t_pcb + 1.0, App.Vector(w / 2.0 + dx, d / 2.0 + dy, -0.5))
            holes.append(h)
    pcb = pcb.cut(Part.makeCompound(holes))
    
    ind = Part.makeBox(12.0, 12.0, 8.0, App.Vector(w / 2.0 - 6.0, d / 2.0 - 6.0, t_pcb))
    t_in = Part.makeBox(15.0, 10.0, 10.0, App.Vector((w - 15.0) / 2.0, 2.0, t_pcb))
    t_out = Part.makeBox(24.0, 10.0, 10.0, App.Vector((w - 24.0) / 2.0, d - 12.0, t_pcb))
    hs = Part.makeBox(10.0, 15.0, 12.0, App.Vector(w - 12.0, 15.0, t_pcb))
    
    return pcb.fuse([ind, t_in, t_out, hs]).removeSplitter()

def construct_button_16mm_cad_reference():
    """
    CAD Reference solid for standard 16mm momentary tactile push button switch.
    """
    bezel = Part.makeCylinder(9.0, 2.0, App.Vector(0, 0, 0))
    body = Part.makeCylinder(7.9, 15.0, App.Vector(0, 0, -15.0))
    actuator = Part.makeCylinder(6.5, 3.5, App.Vector(0, 0, 2.0))
    terminals = Part.makeBox(4.0, 1.0, 6.0, App.Vector(-2.0, -0.5, -21.0))
    return bezel.fuse([body, actuator, terminals]).removeSplitter()

def construct_led_diffuser_cad_reference():
    """
    CAD Reference solid for 5mm round LED / snap-in bezel diffuser.
    """
    lens = Part.makeCylinder(2.9, 4.0, App.Vector(0, 0, 0))
    dome = Part.makeSphere(2.9, App.Vector(0, 0, 4.0))
    flange = Part.makeCylinder(3.5, 1.2, App.Vector(0, 0, -1.2))
    legs = Part.makeBox(1.5, 0.6, 12.0, App.Vector(-0.75, -0.3, -13.2))
    return lens.fuse([dome, flange, legs]).removeSplitter()

def construct_unified_perfboard_cad_reference():
    """
    CAD Reference solid for the unified 90.0 x 70.0 mm double-sided perfboard
    carrying the power protection section (bottom-left), ESP32-S3-DevKitC-1 (left),
    and PCA9685 16-ch PWM driver (right).
    """
    pb_w = params.PERFBOARD_WIDTH   # 90.0mm
    pb_d = params.PERFBOARD_HEIGHT  # 70.0mm
    t_pcb = 1.6

    # Green 90 x 70 mm perfboard substrate
    board = Part.makeBox(pb_w, pb_d, t_pcb)
    # 4 corner mounting holes (84 x 64 mm pitch)
    holes = []
    for dx in [-42.0, 42.0]:
        for dy in [-32.0, 32.0]:
            holes.append(Part.makeCylinder(1.25, t_pcb + 1.0, App.Vector(pb_w / 2.0 + dx, pb_d / 2.0 + dy, -0.5)))
    board = board.cut(Part.makeCompound(holes))

    # Power section along bottom edge: XT30/JST-VH plug + 2x 2200uF caps + IRF4905 + 1N5819
    xt30 = Part.makeBox(10.0, 6.0, 7.0, App.Vector(2.0, 6.0, t_pcb))
    cap1 = Part.makeCylinder(5.0, 16.0, App.Vector(18.0, 10.0, t_pcb))
    cap2 = Part.makeCylinder(5.0, 16.0, App.Vector(31.0, 10.0, t_pcb))
    jst6 = Part.makeBox(17.5, 6.0, 7.0, App.Vector(4.0, 42.0, t_pcb))

    # ESP32-S3-DevKitC-1 mounted vertically on left half (25.4 x 62.7 mm, USB-C facing Y=0)
    esp_pcb = Part.makeBox(25.4, 58.0, 5.0, App.Vector(13.0, 4.0, t_pcb + 2.0))
    esp_shield = Part.makeBox(18.0, 22.0, 3.2, App.Vector(16.7, 36.0, t_pcb + 7.0))
    esp_usb1 = Part.makeBox(9.0, 7.5, 3.2, App.Vector(15.5, 2.5, t_pcb + 7.0))
    esp_usb2 = Part.makeBox(9.0, 7.5, 3.2, App.Vector(26.5, 2.5, t_pcb + 7.0))

    # PCA9685 mounted on right half (25.4 x 62.5 mm, headers facing right/rear)
    pca_pcb = Part.makeBox(25.4, 60.0, 4.0, App.Vector(58.0, 5.0, t_pcb + 2.0))
    pca_term = Part.makeBox(10.0, 8.0, 10.0, App.Vector(65.0, 6.0, t_pcb + 6.0))
    pca_hdrs = Part.makeBox(8.0, 46.0, 9.0, App.Vector(74.0, 16.0, t_pcb + 6.0))
    pca_cap = Part.makeCylinder(4.0, 10.0, App.Vector(64.0, 20.0, t_pcb + 6.0))

    return board.fuse([xt30, cap1, cap2, jst6, esp_pcb, esp_shield, esp_usb1, esp_usb2, pca_pcb, pca_term, pca_hdrs, pca_cap]).removeSplitter()


def build_assembly():
    """
    Constructs and positions all parts for the Compact Interface Assembly
    with the unified 90 x 70 mm single perfboard.
    """
    for doc_name in list(App.listDocuments().keys()):
        App.closeDocument(doc_name)
    doc = App.newDocument("InterfaceAssemblyDoc")
    w = params.INTERFACE_PANEL_WIDTH  # 140.0mm
    d = params.INTERFACE_PANEL_HEIGHT  # 120.0mm
    h_case = 45.0
    
    # 1. Interface Case (with integrated male dovetail key):
    case = construct_interface_case()
    
    # 2. Interface Panel (Compact Flat Horizontal Top Faceplate):
    deck = construct_interface_panel()
    
    # 3. Unified 90 x 70 mm Perfboard (centered at X=70, Y=55, Z=8.0mm):
    perfboard = construct_unified_perfboard_cad_reference()
    perfboard.translate(App.Vector(70.0 - params.PERFBOARD_WIDTH / 2.0, 55.0 - params.PERFBOARD_HEIGHT / 2.0, 8.0))
    
    # 4. 4x Ø16.0mm Tactile Push Buttons:
    btn_pitch = 30.0  # 30.0mm pitch
    btn_cx = w / 2.0  # 70.0mm
    btn_xs = [btn_cx - 1.5 * btn_pitch, btn_cx - 0.5 * btn_pitch, btn_cx + 0.5 * btn_pitch, btn_cx + 1.5 * btn_pitch]
    btn_y = d * 0.45  # 54.0mm
    
    buttons = []
    for bx in btn_xs:
        btn = construct_button_16mm_cad_reference()
        btn.translate(App.Vector(bx, btn_y, h_case + 2.2))
        buttons.append(btn)
        
    # 5. Status LED Diffuser / Round Indicator:
    led = construct_led_diffuser_cad_reference()
    led_y = d * 0.72  # 86.4mm
    led.translate(App.Vector(btn_cx, led_y, h_case))
    
    # Add objects to document with standard aesthetic color palette:
    obj_case = doc.addObject("Part::Feature", "InterfaceCase")
    obj_case.Shape = case
    if hasattr(obj_case, "ViewObject") and obj_case.ViewObject:
        obj_case.ViewObject.ShapeColor = (0.2, 0.65, 0.35)  # Enclosure Green
        
    obj_deck = doc.addObject("Part::Feature", "InterfacePanel")
    obj_deck.Shape = deck
    if hasattr(obj_deck, "ViewObject") and obj_deck.ViewObject:
        obj_deck.ViewObject.ShapeColor = (0.95, 0.75, 0.15)  # Control Deck Yellow
        
    obj_pb = doc.addObject("Part::Feature", "Unified_Perfboard_90x70")
    obj_pb.Shape = perfboard
    if hasattr(obj_pb, "ViewObject") and obj_pb.ViewObject:
        obj_pb.ViewObject.ShapeColor = (0.12, 0.45, 0.22)  # Perfboard Green
            
    btn_colors = [(0.2, 0.4, 0.8), (0.2, 0.7, 0.3), (0.9, 0.7, 0.1), (0.85, 0.2, 0.2)]
    for i, b in enumerate(buttons):
        obj_b = doc.addObject("Part::Feature", f"Button_{i+1}")
        obj_b.Shape = b
        if hasattr(obj_b, "ViewObject") and obj_b.ViewObject:
            obj_b.ViewObject.ShapeColor = btn_colors[i % len(btn_colors)]
            
    obj_led = doc.addObject("Part::Feature", "StatusLED")
    obj_led.Shape = led
    if hasattr(obj_led, "ViewObject") and obj_led.ViewObject:
        obj_led.ViewObject.ShapeColor = (0.2, 0.8, 0.9)  # Cyan Indicator
        
    doc.recompute()
    
    # Export full multi-body assembly compound:
    assy_compound = Part.makeCompound([case, deck, perfboard] + buttons + [led])
    out_dir = params.EXPORT_DIR
    os.makedirs(out_dir, exist_ok=True)
    step_path = os.path.join(out_dir, "interface_assembly.step")
    stl_path = os.path.join(out_dir, "interface_assembly.stl")
    assy_compound.exportStep(step_path)
    assy_compound.exportStl(stl_path)
    print("=== Compact Interface Assembly Exported Successfully ===")
    print("STEP:", step_path)
    print("STL:", stl_path)
    print("BoundBox:", assy_compound.BoundBox)
    print(f"Total Volume: {assy_compound.Volume:.2f} mm3")
    
    return doc

def main():
    build_assembly()

main()
