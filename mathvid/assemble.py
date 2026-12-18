"""Assembly: scenes + master narration (+ shared outro) -> one CFR video."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .project import SHARED, Video, load


def _encode_args(video: Video, quality: str) -> list[str]:
    """The one lossy encode of the whole pipeline (scene files are lossless).

    H.264 High, 4:2:0 (what YouTube asks for), constant frame rate, AAC 320k.
    final: CRF 12, visually lossless even after YouTube's own re-encode;
    draft: CRF 16 so small text stays crisp at 480p.
    """
    q = video.q(quality)
    return ["-c:v", "libx264", "-preset", "slow", "-profile:v", "high",
            "-crf", str(q["crf"]), "-pix_fmt", "yuv420p", "-r", str(q["fps"]), "-fps_mode", "cfr",
            "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart"]


def assemble_project(video: Video, quality: str, scenes: list[str] | None = None,
                     out: Path | None = None, burn: bool = True) -> Path:
    """Join scenes with the narration and burn in the subtitles.

    `scenes` (consecutive ids) builds a preview of part of the video.
    burn=False leaves the subtitles out of the picture (the upload copy; the
    .srt in publish/ goes to YouTube as real captions).
    """
    from . import subtitles
    tl = json.loads((video.build / "timeline.json").read_text())
    qd = video.qdir(quality)
    chosen = [s for s in tl["scenes"] if scenes is None or s["id"] in scenes]
    if not chosen:
        raise ValueError("no matching scenes")
    lo = chosen[0]["start"]
    hi = chosen[-1]["start"] + chosen[-1]["duration"]
    lst = qd / "concat.txt"
    lst.write_text("".join(f"file 'scenes/{s['id']}.mp4'\n" for s in chosen))
    _, ass = subtitles.write(video, qd / "subtitles", window=(lo, hi) if scenes else None)
    if scenes is None:
        subtitles.write(video, video.dir / "publish")  # .srt for YouTube
    out = out or qd / f"{video.slug}_body.mp4"
    # Narration + ducked background music for exactly this stretch of the video.
    from . import music
    audio = qd / f"{out.stem}_mix.wav"
    stats = music.mix(video, lo, hi, audio)
    (qd / f"{out.stem}_audio.json").write_text(json.dumps(stats, indent=1))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-i", str(audio),
                    "-map", "0:v", "-map", "1:a", *(["-vf", subtitles.burn_filter(ass)] if burn else []),
                    *_encode_args(video, quality), "-t", f"{hi - lo:.3f}", str(out)], check=True)
    return out


PREVIEWS_HOME = Path.home() / "Videos"


def preview_dir(video: Video) -> Path:
    """~/Videos/<folder>/: where the owner looks for review copies."""
    return PREVIEWS_HOME / video.preview_folder


def chapters(video: Video) -> list[tuple[str, list[str]]]:
    """(title, scene ids) for every `# chapter:` in narration.md, in order.
    Chapter 0 is the intro. A chapter's title card is its first scene."""
    from .script import chapter_list, title_id
    out = []
    for n, name, ids in chapter_list((video.dir / "narration.md").read_text()):
        out.append((name, ([title_id(n)] if video.title_cards and n >= 1 and ids else []) + ids))
    return out


def _fingerprint(video: Video, quality: str, scenes: list[str]) -> str:
    """Changes whenever anything in a chapter's preview would change."""
    import hashlib
    import tomllib
    from . import music, subtitles
    man = json.loads((video.qdir(quality) / "render_manifest.json").read_text())
    tl = json.loads((video.build / "timeline.json").read_text())
    h = hashlib.sha256()
    h.update(json.dumps([man.get(s) for s in scenes]).encode())
    h.update(json.dumps([e for e in tl["scenes"] if e["id"] in scenes], sort_keys=True).encode())
    h.update(json.dumps(tomllib.loads((video.dir / "video.toml").read_text()).get("music", {}),
                        sort_keys=True).encode())
    for mod in (music, subtitles):
        h.update(Path(mod.__file__).read_bytes())
    h.update(Path(__file__).read_bytes())
    return h.hexdigest()


def _same_file(a: Path, b: Path) -> bool:
    import hashlib
    h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
    return a.stat().st_size == b.stat().st_size and h(a) == h(b)


def chapter_previews(path: str, only: list[int] | None = None, quality: str = "draft") -> list[Path]:
    """One preview per chapter, copied to ~/Videos/<folder>/chapter N/vK.mp4.

    Every chapter counts its own versions from v1. A chapter whose preview
    would be identical to its latest version gets no new version. Chapters
    with scenes not yet animated are skipped. Old versions are never touched.
    """
    import shutil
    from .render import discover
    video = load(path)
    impls = discover(video)
    rec_path = video.qdir(quality) / "shared_versions.json"
    rec = json.loads(rec_path.read_text()) if rec_path.exists() else {}
    made = []
    for n, (title, scenes) in enumerate(chapters(video)):
        if only is not None and n not in only:
            continue
        if not scenes or any(s not in impls for s in scenes):
            print(f"chapter {n}: not animated yet, skipped")
            continue
        fp = _fingerprint(video, quality, scenes)
        d = preview_dir(video) / f"chapter {n}"
        last = rec.get(str(n), {})
        prev = d / f"v{last.get('version')}.mp4"
        if last.get("fingerprint") == fp and prev.exists():
            print(f"chapter {n}: unchanged, still {prev.as_uri()}")
            continue
        out = video.qdir(quality) / f"chapter_{n}.mp4"
        assemble_project(video, quality, scenes, out)
        if prev.exists() and _same_file(out, prev):
            # Inputs were re-rendered but the result is byte for byte the same:
            # no new version for the owner to look at.
            rec[str(n)] = {**last, "fingerprint": fp}
            rec_path.write_text(json.dumps(rec, indent=1))
            print(f"chapter {n}: unchanged, still {prev.as_uri()}")
            continue
        d.mkdir(parents=True, exist_ok=True)
        nums = [int(p.stem[1:]) for p in d.glob("v*.mp4") if p.stem[1:].isdigit()]
        k = max(nums, default=0) + 1
        dst = d / f"v{k}.mp4"
        shutil.copy2(out, dst)
        rec[str(n)] = {"version": k, "fingerprint": fp, "title": title}
        rec_path.write_text(json.dumps(rec, indent=1))
        print(f"chapter {n} ({title}): {dst.as_uri()}")
        made.append(dst)
    return made


def preview(path: str, scenes: list[str], quality: str = "draft") -> Path:
    """A quick look at any run of scenes (stays in the build folder)."""
    video = load(path)
    out = video.qdir(quality) / f"preview_{scenes[0]}__{scenes[-1]}.mp4"
    assemble_project(video, quality, scenes, out)
    print(f"wrote {out}")
    return out


def main(path: str, quality: str = "draft", burn: bool = True) -> Path:
    video = load(path)
    tag = "" if burn else "_clean"
    body = assemble_project(video, quality, out=video.qdir(quality) / f"{video.slug}{tag}_body.mp4", burn=burn)
    parts = [body]
    if video.outro:
        outro = SHARED / "outro" / "build" / quality / "outro_body.mp4"
        if not outro.exists():
            raise FileNotFoundError(
                f"{outro} missing: run `python -m mathvid all shared/outro "
                f"--quality {quality}` first")
        parts.append(outro)
    final = video.qdir(quality) / f"{video.slug}{tag}.mp4"
    if len(parts) == 1:
        body.replace(final)
    else:
        lst = video.qdir(quality) / f"parts{tag}.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        # Both parts were encoded with the same settings: join without re-encoding.
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                        "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(final)],
                       check=True)
    print(f"wrote {final}")
    return final
