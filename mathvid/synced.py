"""SyncedScene: a Manim scene that runs on the narration's clock.

* Time is counted in whole frames, so no drift accumulates.
* `self.at("three", FadeIn(three))` starts the animation exactly when the
  narrator starts the word after the `[[three]]` cue.
* The scene always lasts exactly as long as its narration (padded at the end).
* Every cue, motion window and anchor state is logged for QA.

Render settings come from environment variables set by `mathvid render`:
MATHVID_TIMELINE, MATHVID_LOG_DIR, MATHVID_FPS.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from manim import MovingCameraScene, Wait
from manim.animation.animation import prepare_animation

from . import theme
from .anchors import snapshot


class SyncError(RuntimeError):
    pass


class SyncedScene(MovingCameraScene):
    scene_id: str = ""        # id in narration.md; defaults to the class name
    cue_lead: float = 0.0     # start animations this many seconds before a cue

    # --- setup ---------------------------------------------------------------
    def setup(self):
        super().setup()
        theme.apply()
        self.camera.background_color = theme.BACKGROUND
        sid = self.scene_id or os.environ.get("MATHVID_SCENE") or type(self).__name__
        self.fps = int(os.environ.get("MATHVID_FPS", "30"))
        tl_path = os.environ.get("MATHVID_TIMELINE")
        self._log_dir = Path(os.environ.get("MATHVID_LOG_DIR", "."))
        if tl_path:
            tl = json.loads(Path(tl_path).read_text())
            entry = next((s for s in tl["scenes"] if s["id"] == sid), None)
            if entry is None:
                raise SyncError(f"scene {sid!r} not in timeline")
        else:  # stand-alone preview without narration
            entry = {"id": sid, "duration": 0.0, "cues": {}, "start": 0.0}
        self.timeline = entry
        self.total_frames = round(entry["duration"] * self.fps)
        self.frame_no = 0
        self._log = {"scene": sid, "fps": self.fps, "cues": [], "motion": [],
                     "anchors": {}, "camera": {}, "overlaps": [], "pops": [], "dim": []}

    # --- clock ---------------------------------------------------------------
    @property
    def now(self) -> float:
        return self.frame_no / self.fps

    def cue(self, name: str) -> float:
        try:
            return self.timeline["cues"][name]
        except KeyError:
            raise SyncError(f"no cue [[{name}]] in scene {self.timeline['id']}")

    def _frames(self, seconds: float) -> int:
        return max(1, round(seconds * self.fps))

    def play(self, *anims, run_time: float | None = None, **kw):
        anims = [prepare_animation(a) for a in anims]
        from .emphasis import pops
        for p in pops(anims):
            self._log.setdefault("pops", []).append({"what": p, "t": round(self.now, 2)})
        rt = run_time if run_time is not None else max(a.get_run_time() for a in anims)
        n = self._frames(rt)
        # Frames are drawn at k/fps, k = 0..n-1, so the last one would stop just
        # short of the end state and the next frame would snap to it. Stretch
        # every rate function so frame n-1 already shows the end state.
        if n >= 2:
            g = (n - 0.5) / (n - 1)
            for a in anims:
                rf = a.rate_func
                a.rate_func = (lambda f: (lambda u: f(min(1.0, u * g))))(rf)
        # manim renders frames at k/fps for k*dt < run_time: n - 0.5 gives n.
        super().play(*anims, run_time=(n - 0.5) / self.fps, **kw)
        self.frame_no += n
        self._check_overlaps()
        from . import dimcheck
        dimcheck.track(self, self.now)

    def _check_overlaps(self) -> None:
        """After every animation: no text on top of text or under an arrow (QA reads the log)."""
        from .overlap import find
        try:
            hits = find(self)
        except Exception as e:  # never let the check break a render
            hits = [f"overlap check failed: {e}"]
        for h in hits:
            last = self._log["overlaps"][-1] if self._log["overlaps"] else None
            if last and last["what"] == h and self.now - last["end"] < 1.0:
                last["end"] = round(self.now, 2)
            else:
                self._log["overlaps"].append({"what": h, "start": round(self.now, 2), "end": round(self.now, 2)})

    def wait(self, duration: float = 1.0, stop_condition=None, frozen_frame=None):
        n = round(duration * self.fps)
        if n <= 0:
            return
        if frozen_frame is None:
            frozen = not (self.always_update_mobjects or self.updaters or any(
                m.has_time_based_updater() for m in self.get_mobject_family_members()))
        else:
            frozen = frozen_frame
        # Frozen path writes int(duration * fps) frames; animated path ceil(...).
        rt = (n + 0.5) / self.fps if frozen else (n - 0.5) / self.fps
        super().play(Wait(run_time=rt, frozen_frame=frozen))
        self.frame_no += n

    def wait_until(self, t: float) -> None:
        target = round(t * self.fps)
        if target < self.frame_no:
            raise SyncError(f"{self.timeline['id']}: asked to wait until {t:.3f}s "
                            f"but the scene is already at {self.now:.3f}s; shorten "
                            f"earlier animations")
        self.wait((target - self.frame_no) / self.fps)

    LATE_OK = 0.35   # seconds an `at` may start late; QA flags anything over 0.2 s

    def at(self, cue: str, *anims, lead: float | None = None, **kw) -> None:
        """Start `anims` exactly at the narrated cue (minus an optional lead).

        If earlier animations ran a little long (up to LATE_OK), start now and
        shorten this animation by the same amount, so the scene is back on the
        clock when it ends. QA reports every late start."""
        t = max(0.0, self.cue(cue) - (self.cue_lead if lead is None else lead))
        late = self.now - t
        if 0 < late <= self.LATE_OK + 1e-9:
            if anims and "run_time" in kw:
                kw["run_time"] = max(kw["run_time"] - late, 0.5 * kw["run_time"], 1 / self.fps)
        else:
            self.wait_until(t)
        self._log["cues"].append({"cue": cue, "target": self.cue(cue),
                                  "lead": self.cue(cue) - t, "frame": self.frame_no,
                                  "animated": bool(anims)})
        if anims:
            self.play(*anims, **kw)

    def mark_cues(self, names) -> None:
        """Record cues that drive continuous motion (e.g. a path through knot
        times) so QA checks them like cues started with `at`."""
        for c in names:
            self._log["cues"].append({"cue": c, "target": self.cue(c), "lead": 0.0,
                                      "frame": round(self.cue(c) * self.fps), "animated": True})

    def fill(self, cue: str, *mobs, color=None, m: float = 0.05, scale: float = 1.06) -> None:
        """Keep the picture alive until a cue: gentle pulses on `mobs`, each in
        place, in chunks of at most 1.6 s (QA counts 2.5 s with no motion as still)."""
        from .emphasis import Indicate
        t = self.cue(cue) - self.now - m
        if t < 0.25 or not mobs:
            return
        n = max(1, int(-(-t // 1.6)))
        for _ in range(n):
            self.play(*[Indicate(x, color=color or theme.TEXT, scale_factor=max(scale, 1.06)) for x in mobs],
                      run_time=t / n)

    def remaining(self) -> float:
        """Seconds left before this scene's narration ends."""
        return max(0.0, (self.total_frames - self.frame_no) / self.fps)

    def hold(self, seconds: float, reserve: float = 0.0) -> None:
        """Wait up to `seconds`, but leave `reserve` seconds before the end."""
        if self.total_frames:
            seconds = min(seconds, self.remaining() - reserve)
        if seconds > 0:
            self.wait(seconds)

    def finish(self) -> None:
        """Hold the last frame until the narration for this scene ends."""
        if self.total_frames and self.frame_no > self.total_frames:
            raise SyncError(f"{self.timeline['id']} runs {self.frame_no - self.total_frames}"
                            f" frames longer than its narration")
        if self.total_frames:
            self.wait((self.total_frames - self.frame_no) / self.fps)
        from . import dimcheck
        dimcheck.track(self, self.now)
        self._log["dim"] = dimcheck.report(self)

    # --- captions ----------------------------------------------------------------
    def caption(self, text: str, cue: str | None = None, *extra, run_time: float = 0.5,
                color=None) -> None:
        """Show a short caption at the bottom; the previous one retires first.

        Starts at `cue` if given, otherwise now. Extra animations play along.
        """
        if not theme.CAPTIONS:
            # Captions are off (the narration is subtitled at assembly); the
            # accompanying animations still play at their cue.
            if cue:
                self.at(cue, *extra, run_time=run_time)
            elif extra:
                self.play(*extra, run_time=run_time)
            return
        from manim import DOWN, UP, FadeIn, FadeOut, Text
        new = Text(text, font_size=theme.CAPTION_SIZE, color=color or theme.TEXT)
        if new.width > 12.5:
            new.scale_to_fit_width(12.5)
        new.to_edge(DOWN, buff=0.35)
        anims = [FadeIn(new, shift=UP * 0.1)]
        old = getattr(self, "_caption", None)
        if old is not None:
            anims.insert(0, FadeOut(old, shift=DOWN * 0.1))
        if cue:
            self.at(cue, *anims, *extra, run_time=run_time)
        else:
            self.play(*anims, *extra, run_time=run_time)
        self._caption = new

    def clear_caption(self, run_time: float = 0.4) -> None:
        from manim import FadeOut
        old = getattr(self, "_caption", None)
        if old is not None:
            self.play(FadeOut(old), run_time=run_time)
            self._caption = None

    # --- QA hooks --------------------------------------------------------------
    def motion_window(self, name: str, start: float, end: float) -> None:
        """Register a transition for QA review (times in scene seconds)."""
        self._log["motion"].append({"name": name, "start": start, "end": end})

    def record_anchor(self, name: str, mobject, side: str) -> None:
        """Record the actual state of an anchor at a boundary ('start'/'end')."""
        self._log["anchors"].setdefault(side, {})[name] = snapshot(mobject)
        f = self.camera.frame
        self._log["camera"][side] = {"center": [round(v, 4) for v in f.get_center()],
                                     "width": round(f.width, 4)}

    def tear_down(self):
        super().tear_down()
        self._log["frames"] = self.frame_no
        self._log_dir.mkdir(parents=True, exist_ok=True)
        (self._log_dir / f"{self._log['scene']}.json").write_text(
            json.dumps(self._log, indent=1))
