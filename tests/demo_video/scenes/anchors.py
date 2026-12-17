from manim import RIGHT, Integer, VGroup

from mathvid import theme
from mathvid.anchors import anchor


@anchor
def prime_row():
    return VGroup(*[Integer(n, color=theme.PRIME, font_size=72) for n in (2, 3, 5)]
                  ).arrange(RIGHT, buff=0.8)
