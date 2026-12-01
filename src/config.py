"""Global configuration: screen, palette, layout, and tuning constants."""
import os

# --- Screen ---
WIDTH, HEIGHT = 1280, 720
FPS = 60
TITLE = "GROUNDED -- a game by Deokho Kim"
VERSION = "v5.1"
COURSE_TAG = "TAPE-OUT INSPECTOR  //  WRTG 2010"

# --- Paths (resolved relative to the project root so it works from any cwd) ---
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(ROOT_DIR, "assets")
IMAGE_DIR = os.path.join(ASSET_DIR, "images")
FONT_PATH = os.path.join(ASSET_DIR, "fonts", "DejaVuSansMono.ttf")          # bundled so desktop + web look the same
FONT_BOLD_PATH = os.path.join(ASSET_DIR, "fonts", "DejaVuSansMono-Bold.ttf")

# --- Retro Industrial CRT Palette ---
BG_DARK = (16, 20, 24)
HUD_BG = (12, 16, 20)
PANEL_BG = (24, 30, 36)
PANEL_BORDER = (62, 76, 88)
PAPER_BG = (232, 228, 214)
PAPER_DARK = (210, 204, 188)
PAPER_EDGE = (130, 124, 108)
INK_DARK = (24, 28, 32)
INK_MUTED = (70, 76, 82)
INK_BROWN = (90, 50, 20)
CODE_BG = (18, 24, 28)

PHOSPHOR_GREEN = (72, 235, 148)
PHOSPHOR_DIM = (34, 115, 74)
AMBER = (245, 185, 66)
AMBER_DIM = (120, 88, 30)
ALERT_RED = (235, 78, 78)
TEXT_LIGHT = (224, 232, 236)
TEXT_MUTED = (140, 156, 168)

# Shift 2: analog bench (blueprint + copper)
BLUEPRINT_BG = (20, 40, 70)
BLUEPRINT_GRID = (34, 62, 100)
BLUEPRINT_INK = (196, 222, 246)
COPPER = (226, 140, 72)

# Shift 3: verification lab (cyan terminal)
LAB_CYAN = (86, 206, 232)
LAB_CYAN_DIM = (30, 86, 102)
LAB_BG = (14, 20, 30)

# Shift 4: grid control room (ice blue)
GRID_BLUE = (120, 172, 255)
GRID_BLUE_DIM = (40, 62, 104)
CONTROL_BG = (10, 14, 26)

SHIFT_ACCENTS = [PHOSPHOR_GREEN, COPPER, LAB_CYAN, GRID_BLUE]

# --- Shared layout (kept identical across shifts so recording is muscle memory) ---
LEFT_RECT = (24, 72, 312, 548)
CENTER_RECT = (356, 72, 568, 548)
RIGHT_RECT = (944, 72, 312, 548)
CONSOLE_RECT = (102, 634, 650, 70)
BTN_HINT = (758, 634, 64, 70)
BTN_PROBE = (828, 634, 152, 70)
MINI_PORTRAIT = (24, 634, 70, 70)
BTN_INSPECT = (988, 634, 268, 70)
BTN_A = (962, 326, 276, 68)
BTN_Q = (962, 412, 276, 68)
BTN_NEXT = (962, 502, 276, 56)
BTN_REFS = (970, 10, 130, 34)
BTN_TIMER = (1112, 10, 144, 34)
BTN_GLOSS = (856, 10, 104, 34)
BTN_RULES = (744, 10, 104, 34)
BTN_EVID = (590, 10, 146, 34)
BTN_CENTER_WIDE = (WIDTH // 2 - 210, 600, 420, 62)

# --- Tuning ---
TIMER_GOAL_SECONDS = 5 * 60      # presenter timer turns green at 05:00
WAFER_PENALTY = 25               # per wrong call in Shifts 1-3
GRID_PENALTY = 25                # per wrong call in Shift 4
TRANSITION_HALF = 0.32           # seconds for shutter close (and again to open)
