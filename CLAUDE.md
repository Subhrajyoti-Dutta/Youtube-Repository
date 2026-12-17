# Instructions for Claude (and any other assistant)

Before every task in this repository, read:

1. `shared/preferences/PREFERENCES.md`: what the owner wants.
2. `shared/preferences/LESSONS.md`: what went wrong before and the rules that
   prevent it. The most important lesson: keep it pop science, never too
   mathematical.
3. `shared/style/` (VISUAL_STYLE.md, QA.md, VOICE.md) when the task touches
   visuals, QA or narration.

When the owner gives feedback or changes a preference, update the files above
in the same change, and append a line to `shared/preferences/FEEDBACK_LOG.md`.

Every video lives in `videos/<slug>/` and its `README.md` links back to these
shared files. Start a new video by copying `videos/_template/`.

Workflow order: research, script, storyboard, narration, alignment,
animation, QA, assembly, publishing. Get the owner's sign-off on the script
and the storyboard before continuing.

Code rules:
- One central theme: `mathvid/theme.py`.
- Shared components in `mathvid/components.py` only after a pattern has
  proven reusable in at least two scenes or videos.
- Math calculations live in `videos/<slug>/math/`, are independent of Manim,
  and write JSON to `videos/<slug>/data/`. Scenes only read those files.
