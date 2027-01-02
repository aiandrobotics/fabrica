import os

SCALE = float(os.environ.get("FABRICA_SCALE", "1.0"))

# Build plate dimensions (Default: 256 x 256 x 256 mm; scale down to 180mm using SCALE = 180.0 / 256.0)
BUILD_PLATE_X = 256.0 * SCALE
BUILD_PLATE_Y = 256.0 * SCALE
BUILD_PLATE_Z = 256.0 * SCALE

# ==============================================================================
# SIZING PROFILES:
# Profile 1 (Default): 256mm Build Plate -> 220mm True Squares (Max part: 244mm <= 245mm)
# Profile 2 (Compact): 180mm Build Plate -> ~155mm True Squares (set SCALE = 180.0 / 256.0)
# ==============================================================================
PANEL_WIDTH          = 220.0 * SCALE  # 220mm True Square at SCALE=1.0
PANEL_HEIGHT         = 220.0 * SCALE  # 220mm True Square at SCALE=1.0
BASE_PANEL_THICKNESS = 19.4  # Matches top-mounted blade underside (PIVOT_Z + 6.4 - 2.0) for solid 0° rest
PADDLE_THICKNESS     = 2.0

# Universal Square Cell (auto-scales to any build plate; zero overhangs past [0, CELL_SIZE])
BED_MARGIN    = 10.0  # Safe skirt/brim/clip margin (256 -> 246mm, 180 -> 170mm)
CELL_SIZE     = min(BUILD_PLATE_X, BUILD_PLATE_Y) - BED_MARGIN
HINGE_INSET_X = 24.0  # Fixed universal hinge-axis X inset inside cell (absorbs P1 motor overhang)

INTERFACE_PANEL_WIDTH  = 140.0
INTERFACE_PANEL_HEIGHT = 120.0
INTERFACE_CASE_HEIGHT  = 44.0
INTERFACE_PANEL_THICK  = 3.2
INTERFACE_WALL_THICK   = 3.5   # 3.5mm perimeter walls allow hidden internal snap pockets
INTERFACE_FLOOR_THICK  = 3.0   # 3.0mm flat floor housing recessed M2 hex nut traps
INTERFACE_CORNER_R     = 12.0  # 12.0mm consumer-grade vertical corner fillet radius

# Single 90 x 70 mm Unified Perfboard & Universal Diagonal M2 Slot Mounting
PERFBOARD_WIDTH        = 90.0
PERFBOARD_HEIGHT       = 70.0
PERFBOARD_THICKNESS    = 1.6
PERFBOARD_PITCH_X      = 84.0  # Nominal 90x70mm perfboard corner hole pitch (3mm inset, used for CAD reference)
PERFBOARD_PITCH_Y      = 64.0
PERFBOARD_CENTER_X     = INTERFACE_PANEL_WIDTH / 2.0  # 70.0mm (X in [25.0, 115.0])
PERFBOARD_CENTER_Y     = 51.0  # Y in [16.0, 86.0] -> 12.5mm front USB reach, 30.5mm rear wire plenum
PERFBOARD_STANDOFF_H   = 5.5   # 5.5mm underside clearance for 18AWG solder buses (board rests at Z=8.5mm)
PERFBOARD_CLEARANCE    = 0.80  # 0.80mm per-side clearance for multi-vendor 7x9cm board outer tolerance

# Universal 45-deg Diagonal Corner Slots (fully rounded stadium/pill slots & pads; covers edge holes up to 6.5mm inset)
PERFBOARD_SLOT_WIDTH        = 2.80  # Fits M2 screw (+-0.4mm off-diagonal play) while bearing 4.0mm AF M2 nut
PERFBOARD_SLOT_INSET_MIN    = 0.80  # Outer slot arc-center inset (rounded slot clears nominal corner & edge holes)
PERFBOARD_SLOT_INSET_MAX    = 6.20  # Inner slot arc-center inset from nominal 90x70 corner
PERFBOARD_NUT_POCKET_WIDTH  = 6.60  # Recessed underside pocket width (fits 4.0mm AF M2 nut + Ø5mm washer)
PERFBOARD_NUT_POCKET_MARGIN = 2.50  # Extra pocket length beyond each slot arc center for flat nut/washer seating
PERFBOARD_BRIDGE_STEP_H     = 0.40  # 2-layer stepped bridge (Z=2.6..3.0mm) for zero-support flat nut ceiling

# M2 Screw & Recessed Underside Nut Pocket (DIN 934 M2: 4.0mm AF x 1.6mm H)
M2_SCREW_CLEARANCE_DIA = 2.40  # Legacy M2 bore reference
M2_HEX_NUT_AF          = 4.30  # Legacy hex pocket reference
M2_HEX_POCKET_DEPTH    = 2.60  # Recessed inside 3.0mm floor (2.6mm pocket + 0.4mm bridge = 3.0mm floor; flush above Z=0)

# Enclosure External Ports & HMI Controls
POWER_CABLE_HOLE_DIA   = 7.0   # Clean round 18 AWG 5V power-cord entry on Left wall
POWER_PORT_WIDTH       = 7.0   # Legacy alias
POWER_PORT_HEIGHT      = 7.0   # Legacy alias
DC_JACK_DIAMETER       = 11.50 # Legacy alias kept for backward compatibility
USB_PORT_WIDTH         = 30.0  # Single front-wall rounded slot covering both ESP32-S3 USB-C ports + cable plugs
USB_PORT_HEIGHT        = 10.0  # Sleek vertical clearance for flush-soldered ESP32-S3 USB-C plugs (Z=10.5..20.5 mm)
USB_PORT_CENTER_X      = 64.0  # Aligned with ESP32-S3 dual USB-C centerline (Col 14 on 90x70 mm perfboard)
USB_PORT_CENTER_Z      = 15.5  # Centered for flush-soldered USB-C plugs (~10.5..20.5 mm); clears perfboard top (Z=10.1 mm)
USB_PORT_CORNER_R      = 3.5   # Rounded rectangle corner radius for clean consumer look & easy bridging
BUTTON_HOLE_DIA        = 16.00
BUTTON_PITCH           = 30.0
BUTTON_ROW_Y           = 46.0  # Ergonomic lower-center button strip
LED_HOLE_DIA           = 5.30  # Precision 5 mm LED dome pass-through (stops Ø5.9 mm flange)
LED_FLANGE_POCKET_DIA  = 6.30  # Captive pocket for standard 5 mm LED bottom flange
LED_CENTER_Y           = 86.0  # Centered status LED above button strip

# FDM Walls, Aesthetics & Printability Parameters
WALL_THICKNESS         = 3.00
TEXTURE_HEIGHT         = 0.60
HOLE_CHAMFER           = 0.80
ELEPHANTS_FOOT_CHAMFER = 0.40
ACCENT_BEVEL_DEPTH     = 1.20

# TPU Dampers
TPU_BUMPER_DEPTH = 1.50

# True Sliding Dovetail Geometry (Top-Slide Drop-In Lock - Fixed Universal Hardware)
DOVETAIL_FLOOR_THICKNESS = 3.00  # 3.0mm bottom floor drop stop
DOVETAIL_NECK_WIDTH      = 12.00 # Width at frame seam
DOVETAIL_FLARE_WIDTH     = 18.00 # Flared width inside pocket (locks horizontally)
DOVETAIL_DEPTH           = 12.00 # 12mm deep insertion into frame for high moment stiffness
DOVETAIL_CLEARANCE       = 0.20  # 0.20mm sliding tolerance per side (0.40mm total clearance for smooth FDM assembly)
DOVETAIL_HEIGHT          = BASE_PANEL_THICKNESS - DOVETAIL_FLOOR_THICKNESS  # Automatically matches panel height for 100% flush deck

# Heavy-Duty Drive Axle & 45° Diamond Tapered Square Coupler (Column Synchronous Folding - Fixed Universal Hardware)
PIVOT_Z                    = 15.0  # 15.00mm fixed servo/axle centerline (independent of panel deck height)
DRIVE_SHAFT_DIAMETER       = 12.80 # Ø12.8mm outer axle diameter (R=6.4mm axle in R=6.85mm cradle bore)
SQUARE_DRIVE_SIZE          = 6.50  # 6.50mm flat-to-flat 45° diamond female socket (self-supporting roof, zero overhang droop)
SQUARE_DRIVE_BASE_SIZE     = 6.35  # 6.35mm male peg base width (0.15mm total clearance -> zero-backlash snug seat)
SQUARE_DRIVE_TIP_SIZE      = 5.90  # 5.90mm male peg tip width (0.60mm total clearance -> effortless hand insertion)
SQUARE_DRIVE_SOCKET_DEPTH  = 14.00 # 14.0mm deep female diamond socket in flaps (2.0mm bottom air gap)
SQUARE_DRIVE_PEG_DEPTH     = 12.00 # 12.0mm male tapered square peg engagement depth
SQUARE_DRIVE_CORNER_CLIP   = 0.35  # 0.35mm corner relief clip on male peg (prevents FDM seam blob binding)
BEARING_ROTATING_CLEARANCE = 0.45  # 0.45mm radial clearance (Ø13.7mm frame knuckle bore for friction-free FDM 3D printing rotation)

# Flush Twin-Pin Telescoping Fold Hinge (P8) — closed rectangular slide stations on all 4 walls
FOLD_HINGE_WALL_H   = 8.10  # Uniform perimeter wall height of P1 / P5
FOLD_HINGE_SLOT_W   = 30.00 # Broad closed tunnel width for wide, easy-to-print hinge joints
FOLD_HINGE_SLOT_H   = 6.00  # Closed tunnel height (Z in [1.05, 7.05mm]; 1.05mm solid floor & ceiling)
FOLD_HINGE_SLEEVE_D = 15.00 # Sleeve outer depth inward from wall face (supports sliding arm)
FOLD_HINGE_SLEEVE_W = 34.00 # Sleeve outer width (2.0mm side walls around 30.0mm tunnel)
FOLD_HINGE_CLEAR    = 0.20  # Per-side sliding clearance (bar = 29.60 x 6.70mm)
FOLD_HINGE_ARM_LEN  = 24.50 # Twin snap-prong arm length (clears 15.0mm sleeve + 3.5mm outside wall for knuckle swing)
FOLD_HINGE_LINK_LEN = 42.00 # Center-to-center UP pin spacing (3.5mm margin over motor lid, clears full swing)
FOLD_HINGE_PIN_CLEAR_OUT = 3.50 # Distance pin center sits outside frame wall when pulled out (BARREL_R=2.45 + 1.05mm)
FOLD_HINGE_LATCH_GAP = 1.50 # Nominal wall-to-wall gap when FULL-IN detent is latched (0.75mm per side)
FOLD_HINGE_DETENT_X  = 9.00 # Detent bump center distance from pin along P8 cantilever prong
FOLD_HINGE_DETENT_D  = 1.00 # Outward detent bump protrusion / sleeve notch depth per side
FOLD_HINGE_DETENT_W  = 3.40 # Detent bump/notch width along sliding axis

# Integrated Base Module (P7) Electronics Enclosure & Snap-On Bottom Cover (P7b)
BASE_ENC_WALL_T      = 3.00   # Enclosure inner wall thickness (Z = 0..17.4mm under hex deck)
BASE_ENC_INNER_W_MAX = 104.00 # Fits 90mm perfboard (clamped on 180mm bed to clear P8 pockets)
BASE_ENC_INNER_D     = 90.00  # Fits 79mm perfboard (Y in [8.0, 98.0mm] behind front HMI wall)
BASE_COVER_THICKNESS = 2.80   # Flush bottom cover plate thickness (Z = 0..2.8mm)
BASE_COVER_CLEAR     = 0.30   # Per-side hand-fit clearance inside enclosure opening
BASE_COVER_TAB_W     = 16.00  # Rear slide-in tongue tab width (2x tabs)
BASE_COVER_TAB_D     = 2.50   # Rear slide-in tongue tab engagement depth
BASE_COVER_TAB_H     = 1.60   # Rear slide-in tongue tab thickness (Z = 0.6..2.2mm)
BASE_COVER_SNAP_Y    = 24.00  # Side snap-latch center Y (from outer front wall)
BASE_COVER_SNAP_W    = 12.00  # Side snap-latch detent pocket width along Y
BASE_COVER_SNAP_PROTRUDE = 1.20 # Outward snap barb protrusion per side

# Wall-Top Flush Push-Through Wire Tunnel (Z=8.1..19.4mm, flush with corner poles, above P8 hinges)
WIRE_TUNNEL_WIDTH     = 8.00   # Exact flush match with perimeter wall (zero inward overhang)
WIRE_TUNNEL_WALL      = 1.40   # Side wall thickness (5.20mm internal bore width)
WIRE_TUNNEL_BORE_W    = 5.20   # Fits 4–5+ MG996R 3-wire servo runs (bare/extended wires)
WIRE_TUNNEL_BORE_H    = 8.80   # Internal bore height (Z=8.1..16.9mm, 45° peaked roof -> zero supports)
WIRE_TUNNEL_Z0        = 8.10   # Seated directly on top of FOLD_HINGE_WALL_H (above P8)
WIRE_TUNNEL_TOP_Z     = 19.40  # Flush with corner poles & BASE_PANEL_THICKNESS (fuses into P7 deck)
WIRE_TUNNEL_PORT_W    = 10.00  # Wall transfer/access window width (compact for minimal wire exposure)
WIRE_TUNNEL_PORT_H    = 6.00   # Wall transfer/access window height (Z=8.6..14.6mm)

# Axle-Side (X=0) Low Flush Wire Tunnel (Z=0..8.1mm, X=0..15.0mm aligned with P8 boss, clears 180° fold)
AXLE_TUNNEL_DEPTH     = 15.00  # Flush inward with FOLD_HINGE_SLEEVE_D (15.0mm clean inner line)
AXLE_TUNNEL_WALL      = 2.00   # Solid outer/inner side walls (11.0mm wide internal bore)
AXLE_TUNNEL_Z0        = 1.40   # Floor thickness (1.40mm solid bed base)
AXLE_TUNNEL_Z1        = 6.70   # Ceiling bottom (5.30mm tall bore, 1.40mm solid roof to Z=8.10mm)

# Standard 4x3 Folding Grid Assembly Layout & Inter-Module Gap
MODULE_GAP        = 10.0 * SCALE  # 10mm fabric relief and cable raceway bridge gap
GRID_ROWS         = 4
GRID_COLS         = 3
TOTAL_GRID_WIDTH  = (PANEL_WIDTH * GRID_COLS) + (MODULE_GAP * (GRID_COLS - 1))
TOTAL_GRID_HEIGHT = (PANEL_HEIGHT * GRID_ROWS) + (MODULE_GAP * (GRID_ROWS - 1))

# Directory Paths
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
EXPORT_DIR  = os.environ.get("FABRICA_EXPORT_DIR") or os.path.join(PROJECT_DIR, "exports")

# Canonical P1–P12 export naming
BED_SIZE_TAG = f"{round(BUILD_PLATE_X)}mm"
PART_IDS = {
    "motorized_frame":         "P1",
    "motorized_flap":          "P2",
    "motorized_servo_adapter": "P3",
    "motorized_servo_cover":   "P4",
    "follower_frame":          "P5",
    "follower_flap":           "P6",
    "base_module":             "P7",
    "base_electronics_cover":  "P7b",
    "fold_hinge":              "P8",
    "drive_coupler":           "P9",
    "end_pivot_pin":           "P10",
}
SCALED_PARTS = {
    "motorized_frame",
    "motorized_flap",
    "follower_frame",
    "follower_flap",
    "base_module",
    "base_electronics_cover",
}

def export_stem(part_name: str) -> str:
    """Return canonical export filename stem, e.g. 'P1_motorized_frame_256mm' or 'P8_frame_joiner'."""
    prefix = PART_IDS.get(part_name)
    stem = f"{prefix}_{part_name}" if prefix else part_name
    if part_name in SCALED_PARTS:
        stem = f"{stem}_{BED_SIZE_TAG}"
    return stem

if __name__ == "__main__":
    print("=== Fabrica CAD Parameters loaded successfully ===")
    print(f"SCALE: {SCALE}")
    print(f"Build Plate: {BUILD_PLATE_X:.1f} x {BUILD_PLATE_Y:.1f} x {BUILD_PLATE_Z:.1f} mm")
    print(f"Modular Panel: {PANEL_WIDTH:.1f} x {PANEL_HEIGHT:.1f} x {BASE_PANEL_THICKNESS:.1f} mm")
    print(f"Interface Panel: {INTERFACE_PANEL_WIDTH:.1f} x {INTERFACE_PANEL_HEIGHT:.1f} mm")
    print(f"Standard 4x3 Grid Size: {TOTAL_GRID_WIDTH:.1f} x {TOTAL_GRID_HEIGHT:.1f} mm")
    print(f"Drive Axle: Ø{DRIVE_SHAFT_DIAMETER:.1f} mm | Square Drive: {SQUARE_DRIVE_SIZE:.2f} mm ({SQUARE_DRIVE_BASE_SIZE:.2f}->{SQUARE_DRIVE_TIP_SIZE:.2f} mm)")
    print(f"Export Path: {EXPORT_DIR}")
