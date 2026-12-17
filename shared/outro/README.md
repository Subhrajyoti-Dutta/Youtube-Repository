# Shared outro

Used by every video (`outro = true` in a video's `video.toml`, the default).
Build it once per quality before assembling a video:

    python -m mathvid all shared/outro --quality draft

The right-hand half of the final frames is left empty on purpose: that is
where YouTube end-screen video cards go (they must be added in YouTube Studio).
