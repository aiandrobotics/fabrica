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
BASE_PANEL_THICKNESS = 15.0
PADDLE_THICKNESS     = 2.4

INTERFACE_PANEL_WIDTH  = 140.0
INTERFACE_PANEL_HEIGHT = 120.0

# Single 90 x 70 mm Unified Perfboard & Enclosure Ports
PERFBOARD_WIDTH        = 90.0
PERFBOARD_HEIGHT       = 70.0
POWER_PORT_WIDTH       = 14.0  # Rectangular XT30 / JST-VH power-in slot
POWER_PORT_HEIGHT      = 8.5
DC_JACK_DIAMETER       = 11.50 # Legacy alias kept for backward compatibility
BUTTON_HOLE_DIA        = 16.00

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
DOVETAIL_HEIGHT          = BASE_PANEL_THICKNESS - DOVETAIL_FLOOR_THICKNESS  # Exactly 12.0mm for 100% flush deck

# Heavy-Duty Drive Axle & 45° Diamond Tapered Square Coupler (Column Synchronous Folding - Fixed Universal Hardware)
PIVOT_Z                    = BASE_PANEL_THICKNESS  # 15.00mm (Hinge line at top deck surface for full-coverage panels resting on top of frame)
DRIVE_SHAFT_DIAMETER       = 12.80 # Ø12.8mm outer axle diameter (R=6.4mm axle in R=6.85mm cradle bore)
SQUARE_DRIVE_SIZE          = 6.50  # 6.50mm flat-to-flat 45° diamond female socket (self-supporting roof, zero overhang droop)
SQUARE_DRIVE_BASE_SIZE     = 6.35  # 6.35mm male peg base width (0.15mm total clearance -> zero-backlash snug seat)
SQUARE_DRIVE_TIP_SIZE      = 5.90  # 5.90mm male peg tip width (0.60mm total clearance -> effortless hand insertion)
SQUARE_DRIVE_SOCKET_DEPTH  = 14.00 # 14.0mm deep female diamond socket in flaps (2.0mm bottom air gap)
SQUARE_DRIVE_PEG_DEPTH     = 12.00 # 12.0mm male tapered square peg engagement depth
SQUARE_DRIVE_CORNER_CLIP   = 0.35  # 0.35mm corner relief clip on male peg (prevents FDM seam blob binding)
BEARING_ROTATING_CLEARANCE = 0.45  # 0.45mm radial clearance (Ø13.7mm frame knuckle bore for friction-free FDM 3D printing rotation)

# Standard 4x3 Folding Grid Assembly Layout & Inter-Module Gap
MODULE_GAP        = 10.0 * SCALE  # 10mm fabric relief and cable raceway bridge gap
GRID_ROWS         = 4
GRID_COLS         = 3
TOTAL_GRID_WIDTH  = (PANEL_WIDTH * GRID_COLS) + (MODULE_GAP * (GRID_COLS - 1))
TOTAL_GRID_HEIGHT = (PANEL_HEIGHT * GRID_ROWS) + (MODULE_GAP * (GRID_ROWS - 1))

# Directory Paths
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
EXPORT_DIR  = os.environ.get("FABRICA_EXPORT_DIR") or os.path.join(PROJECT_DIR, "exports")

if __name__ == "__main__":
    print("=== Fabrica CAD Parameters loaded successfully ===")
    print(f"SCALE: {SCALE}")
    print(f"Build Plate: {BUILD_PLATE_X:.1f} x {BUILD_PLATE_Y:.1f} x {BUILD_PLATE_Z:.1f} mm")
    print(f"Modular Panel: {PANEL_WIDTH:.1f} x {PANEL_HEIGHT:.1f} x {BASE_PANEL_THICKNESS:.1f} mm")
    print(f"Interface Panel: {INTERFACE_PANEL_WIDTH:.1f} x {INTERFACE_PANEL_HEIGHT:.1f} mm")
    print(f"Standard 4x3 Grid Size: {TOTAL_GRID_WIDTH:.1f} x {TOTAL_GRID_HEIGHT:.1f} mm")
    print(f"Drive Axle: Ø{DRIVE_SHAFT_DIAMETER:.1f} mm | Square Drive: {SQUARE_DRIVE_SIZE:.2f} mm ({SQUARE_DRIVE_BASE_SIZE:.2f}->{SQUARE_DRIVE_TIP_SIZE:.2f} mm)")
    print(f"Export Path: {EXPORT_DIR}")
