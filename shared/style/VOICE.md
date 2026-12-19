# Narration voice

## Final channel voice (owner decision, 2026-12-19)

- ElevenLabs library voice **"Tom - Balanced, Clean and Approachable"**,
  voice_id `jg80CzGPSxCeNz7dJVDZ`, model `eleven_v4` in the audition.
- Speed: original (no slowdown).
- Pitch: **-8 Hz** (from about 130 Hz to about 122 Hz), applied after
  generation because ElevenLabs has no pitch setting:
  `ffmpeg -i in.mp3 -af "rubberband=pitch=0.9385:formant=preserved:pitchq=quality" out.mp3`
- Why: the owner wants an older, deeper, "godly" narrator. Younger and
  higher voices sound like TikTok voices: annoying and obviously AI.
  Pitching up makes a voice sound younger, not older.
- Plan: keep Edge TTS below for drafts until the video is final, then
  revoice the whole video with this voice.

## Draft voice (Edge TTS)

- Engine: Edge TTS (`edge-tts` Python library).
- Channel voice: `en-US-AndrewMultilingualNeural` (warm, conversational). Change
  it here only, and only with the owner's agreement, so every video sounds the
  same.
- Rate: `-4%` (slightly slower than default for math). Pitch: default.

## Writing for the voice

- Write numbers as the narrator should say them when it matters
  ("two, three, and five"). Digits are fine for years.
- Use the Oxford comma in lists so the pause checker knows where pauses belong.
- Put pronunciation fixes in the `[pronounce]` table of the video's
  `video.toml` instead of misspelling the script.

## Pause rules (used by `mathvid/pauses.py`)

| After...            | Expected pause | Target when repairing |
|---------------------|----------------|-----------------------|
| no punctuation      | up to 0.15 s   | 0.04 s                |
| comma               | 0.10 to 0.50 s | 0.22 s                |
| ; : or dash         | 0.15 to 0.60 s | 0.30 s                |
| sentence end        | set by the pipeline: 0.45 s |              |
| paragraph end       | set by the pipeline: 0.80 s |              |
| `[[pause 1.2]]`     | exactly what is written     |              |
