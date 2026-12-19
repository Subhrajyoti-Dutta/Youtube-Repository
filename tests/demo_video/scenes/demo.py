from manim import UP, FadeIn

from mathvid.emphasis import Indicate  # calm: colour only, no zoom

from anchors import prime_row
from mathvid.synced import SyncedScene


class First(SyncedScene):
    scene_id = "first"

    def construct(self):
        row = prime_row()
        self.play(FadeIn(row[0]), run_time=0.3)
        self.at("three", FadeIn(row[1], shift=UP * 0.2), run_time=0.3)
        self.at("five", FadeIn(row[2], shift=UP * 0.2), run_time=0.3)
        self.motion_window("five_in", self.cue("five"), self.cue("five") + 0.3)
        self.record_anchor("prime_row", row, "end")
        self.finish()


class Second(SyncedScene):
    scene_id = "second"

    def construct(self):
        row = prime_row()
        self.add(row)
        self.record_anchor("prime_row", row, "start")
        self.at("glow", Indicate(row), run_time=0.6)
        self.finish()
