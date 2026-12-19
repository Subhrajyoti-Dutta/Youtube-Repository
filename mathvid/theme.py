"""The one central theme. Every scene takes colors, fonts and strokes from here."""
from __future__ import annotations

from pathlib import Path

from manim import ManimColor, Text, config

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
# One font everywhere: Latin Modern Roman, the font LaTeX uses for formulas,
# so plain text and MathTex match. The files ship in shared/fonts/ (GUST font
# licence) and are registered at import, so no system install is needed.
FONT = "Latin Modern Roman"
FONT_DIR = Path(__file__).resolve().parent.parent / "shared" / "fonts"
TEXT_SIZE = 40
TITLE_SIZE = 64
LABEL_SIZE = 30
AXIS_LABEL_SIZE = 16   # tick numbers: small and unobtrusive
CAPTION_SIZE = 28      # short on-screen captions (off: see CAPTIONS)
CAPTIONS = False       # owner prefers real subtitles of the narration (2026-12-17)
SUBTITLE_PX = 54       # subtitle height in pixels at 1080p (burned in at assembly)
SUBTITLE_MARGIN_PX = 40

# --- Layout grid (Manim units; frame is 14.22 x 8) ---------------------------
# Every composition is centered on the vertical axis unless it is a deliberate
# two-column layout at x = -COLUMN_X and +COLUMN_X. Nothing enters the
# subtitle band below SAFE_BOTTOM.
TITLE_Y = 2.9          # headline / year / question
MAIN_Y = 0.2           # center of the main content
COLUMN_X = 3.4         # centers of the two columns in a two-column layout
SAFE_BOTTOM = -2.9     # subtitles live below this line
GAP = 0.4              # standard spacing between stacked elements

# --- Strokes and motion ------------------------------------------------------
STROKE = 4.0
THIN_STROKE = 2.0
DEFAULT_RUN_TIME = 1.0
FADE_TIME = 0.6          # standard controlled-opacity fade
LABEL_RETIRE_TIME = 0.4  # old labels leave before new content enters


def stroke_for_zoom(base: float, zoom: float) -> float:
    """Stroke width that looks like `base` after the camera zooms in by `zoom`."""
    return base / max(zoom, 1e-6)


def _register_fonts() -> None:
    try:
        import manimpango
        for f in sorted(FONT_DIR.glob("*.otf")):
            manimpango.register_font(str(f))
    except Exception:  # pragma: no cover - font falls back to system serif
        pass


_register_fonts()
Text.set_default(font=FONT)


def apply() -> None:
    """Apply global Manim settings. Called by SyncedScene.setup()."""
    config.background_color = BACKGROUND
    Text.set_default(font=FONT)
