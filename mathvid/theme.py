"""The one central theme. Every scene takes colors, fonts and strokes from here."""
from __future__ import annotations

from manim import ManimColor, config

# --- Palette -----------------------------------------------------------------
BACKGROUND = ManimColor("#0E1117")
TEXT = ManimColor("#E8E6E3")
MUTED = ManimColor("#7D8590")
GRID = ManimColor("#2A3140")

# Semantic colors: one meaning each, kept for the whole video (and channel).
PRIME = ManimColor("#F2C14E")      # primes
COMPOSITE = ManimColor("#5B6B82")  # non-primes
ZERO = ManimColor("#FF6B6B")       # zeros of a function
CURVE = ManimColor("#4FC3F7")      # main graph / curve
CURVE_2 = ManimColor("#9CCC65")    # second curve when comparing
HIGHLIGHT = ManimColor("#FF9F1C")  # temporary emphasis
CRITICAL_LINE = ManimColor("#C792EA")

# --- Typography --------------------------------------------------------------
FONT = "CMU Serif"   # falls back to the system serif if missing
TEXT_SIZE = 40
TITLE_SIZE = 64
LABEL_SIZE = 30
AXIS_LABEL_SIZE = 16   # tick numbers: small and unobtrusive
CAPTION_SIZE = 28      # short on-screen captions

# --- Strokes and motion ------------------------------------------------------
STROKE = 4.0
THIN_STROKE = 2.0
DEFAULT_RUN_TIME = 1.0
FADE_TIME = 0.6          # standard controlled-opacity fade
LABEL_RETIRE_TIME = 0.4  # old labels leave before new content enters


def stroke_for_zoom(base: float, zoom: float) -> float:
    """Stroke width that looks like `base` after the camera zooms in by `zoom`."""
    return base / max(zoom, 1e-6)


def apply() -> None:
    """Apply global Manim settings. Called by SyncedScene.setup()."""
    config.background_color = BACKGROUND
