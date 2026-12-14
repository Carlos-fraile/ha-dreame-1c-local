"""Constants for the Dreame 1C local integration."""
from __future__ import annotations

DOMAIN = "dreame_1c_local"

CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_NAME = "Dreame 1C"
DEFAULT_SCAN_INTERVAL = 60  # seconds; faster polling can make the robot drop off Wi-Fi
MIN_SCAN_INTERVAL = 30
MAX_SCAN_INTERVAL = 600
SLOW_INTERVAL = 1800  # seconds between reads of slowly changing properties

SUPPORTED_MODELS = ("dreame.vacuum.mc1808",)

# (key, siid, piid) — MIoT spec of dreame.vacuum.mc1808
# Read on every poll, in a single request.
PROPS_FAST = [
    ("battery", 2, 1),
    ("charging", 2, 2),
    ("fault", 3, 1),
    ("status", 3, 2),
    ("suction", 18, 6),
]
# Change rarely: read every SLOW_INTERVAL seconds.
PROPS_SLOW = [
    ("work_mode", 18, 1),
    ("main_brush_left", 26, 2),
    ("main_brush_hours", 26, 1),
    ("filter_left", 27, 1),
    ("filter_hours", 27, 2),
    ("side_brush_left", 28, 2),
    ("side_brush_hours", 28, 1),
    ("total_time", 18, 13),
    ("total_cleanings", 18, 14),
    ("total_area", 18, 15),
    ("volume", 24, 1),
]

# (siid, aiid)
ACTION_START = (3, 1)
ACTION_STOP = (3, 2)
ACTION_RETURN_HOME = (2, 1)
ACTION_LOCATE = (17, 1)
ACTION_RESET_MAIN_BRUSH = (26, 1)
ACTION_RESET_FILTER = (27, 1)
ACTION_RESET_SIDE_BRUSH = (28, 1)

SUCTION_SIID_PIID = (18, 6)
# Values 0..3 of siid 18 / piid 6
SUCTION_LEVELS = ["silent", "standard", "medium", "turbo"]
