# <Video title>

Before working on this video, read the shared preferences:
[PREFERENCES](../../shared/preferences/PREFERENCES.md),
[LESSONS](../../shared/preferences/LESSONS.md),
[VISUAL_STYLE](../../shared/style/VISUAL_STYLE.md),
[QA](../../shared/style/QA.md), [VOICE](../../shared/style/VOICE.md).

| Step | Where | Status |
|---|---|---|
| 1. Research | `research/notes.md`, `research/claims.md` | |
| 2. Script | `narration.md` (owner sign-off) | |
| 3. Storyboard | `storyboard.md` (owner sign-off) | |
| 4. Narration | `python -m mathvid narrate .` | |
| 5. Alignment | `build/timeline.json` (made by narrate) | |
| 6. Animation | `scenes/*.py`, data from `math/` | |
| 7. QA | `python -m mathvid qa .` + human review | |
| 8. Assembly | `python -m mathvid assemble .` | |
| 9. Publishing | `python -m mathvid publish .` | |
