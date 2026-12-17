# Narration voice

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
| no punctuation      | up to 0.20 s   | 0.07 s                |
| comma               | 0.10 to 0.50 s | 0.22 s                |
| ; : or dash         | 0.15 to 0.60 s | 0.30 s                |
| sentence end        | set by the pipeline: 0.45 s |              |
| paragraph end       | set by the pipeline: 0.80 s |              |
| `[[pause 1.2]]`     | exactly what is written     |              |
