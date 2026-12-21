---
name: ai-tutorial-library
description: >-
  Build and run a personal AI tutorial library: set up a folder of downloaded
  courses, generate a searchable course-finder dashboard (HTML, works offline),
  and act as an AI learning coach that plans what to learn next and tracks
  progress. Use this whenever the user wants to organize, catalog, or browse a
  folder of courses or tutorials, asks "what should I learn next" about AI or
  prompt engineering or agents or automation, wants a learning roadmap or study
  plan, wants to turn their learning into a project ("build path"), or says
  things like "rescan my courses folder", "index my Udemy downloads", "make me
  a course finder", or "coach me through learning AI" -- even if they never name
  this skill. Works for any subject, not only AI.
---

# AI Tutorial Library

Three jobs that fit together. Pick the one the user needs, or chain them.

| The user wants... | Mode | Read |
|---|---|---|
| A tidy folder system for their courses, from scratch | **Library setup** | `references/library-setup.md` |
| A searchable dashboard for a folder of courses | **Dashboard** | `references/dashboard.md` |
| Guidance on what to learn, in what order, and to stay on track | **Coach** | `references/coach.md` and `references/roadmap.md` |

If the request is vague ("help me with my courses"), ask one short question to
decide the mode. If they want everything, run Library setup, then Dashboard,
then Coach, in that order: each one feeds the next.

## Principles (why this skill behaves the way it does)

- **Interview before building.** The taxonomy (categories) and the learner's
  goal decide everything downstream, and both are expensive to redo. Confirm
  them with the user before generating files for a whole library.
- **Never touch the user's course files.** The skill only writes generated
  files (`course-home.html`, `index.html`, `course-finder.html`,
  `glossary.html`, and the learner's own `learner-profile.md`). It never
  deletes, renames or moves courses.
- **Respect copyright.** Course files are usually someone else's paid
  material. Never upload, publish or summarize their content beyond titles and
  structure. When the user wants to share their setup publicly, share the
  system and their own notes, not the courses.
- **Keep it generic.** Don't bring the user's employer, shop or personal
  projects into the library or roadmap unless they ask.
- **Verify before claiming done.** Generated HTML embeds big JSON; a stray
  character breaks it silently. Run the checks listed in
  `references/dashboard.md` before presenting results.

## Works in Claude and ChatGPT

This skill uses the open Agent Skills layout (a folder with `SKILL.md` and
optional `scripts/` and `references/`), so the same folder works anywhere
that format is supported. Where the assistant can run Python and read the
user's folder (Claude Code, Claude desktop with a connected folder, Codex),
use the scripts directly. Where it can't touch the filesystem (plain chat),
fall back to the no-code path: do the interview, produce `courses.json` and
the roadmap in the reply, and tell the user to run
`python scripts/build_dashboard.py` themselves (exact command in
`references/dashboard.md`).

## Quick start

1. Ask which mode (above) and, for Library/Dashboard, which folder.
2. Read the matching reference file and follow it.
3. Finish with: what was created, where it is, one suggested next step.
