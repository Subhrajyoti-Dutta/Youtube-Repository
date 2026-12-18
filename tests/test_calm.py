"""No zoom pops (owner, 2026-12-18): scenes use mathvid.emphasis, never a
there-and-back scale or manim's own Indicate/Wiggle."""
import re
from pathlib import Path

from manim import Square

from mathvid import emphasis

ROOT = Path(__file__).resolve().parents[1]
SCENES = sorted((ROOT / "videos").glob("*/scenes/*.py")) + sorted((ROOT / "shared").glob("*/scenes/*.py"))


def test_scenes_use_calm_emphasis():
    for f in SCENES:
        s = f.read_text()
        assert not re.search(r"there_and_back\)\s*\.\s*(scale|shift|rotate)", s), f
        assert "ScaleInPlace" not in s and "FocusOn" not in s, f
        if re.search(r"\b(Indicate|Wiggle)\(", s):
            assert "from mathvid.emphasis import" in s, f"{f.name} uses manim's zooming Indicate"
        assert not re.search(r"FadeIn\([^()]*scale=", s), f   # no grow-in or shrink-in either


def test_calm_indicate_never_scales():
    a = emphasis.Indicate(Square(), scale_factor=1.5)
    assert a.scale_factor == 1.0
    assert emphasis.pops([a]) == []
