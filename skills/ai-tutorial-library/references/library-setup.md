# Library setup

Goal: a folder structure that a dashboard (and the user's future self) can
rely on. The only hard rule is **one subfolder per course** under one root.

## 1. Interview (ask, don't assume)

- Where should the library live? (a drive/folder path)
- Rough size: how many courses now, and does it grow constantly?
- Subjects: only AI, or mixed (design, coding, business)?
- Do they download from several platforms (Udemy, Coursera, YouTube, books)?
- Do they want incoming downloads kept apart until reviewed? (recommended)

## 2. Recommended layout

```
Tutorials/                  <- the root passed to the dashboard script
  _inbox/                   <- new downloads wait here, not scanned
  _archive/                 <- old/superseded courses, not scanned
  Prompt Engineering Basics/        <- one course = one folder
    1 - Introduction/
    2 - Techniques/
  Building AI Agents/
  ...
  course-finder.html        <- generated
  glossary.html             <- generated (optional)
```

Rules to explain briefly to the user:

- The dashboard script only processes folders listed in `courses.json`, and
  the workflow skips folders starting with `_` or `.` when listing courses,
  so `_inbox` and `_archive` are safe parking spots.
- A course folder name should be human-readable: it becomes the title shown
  in the dashboard. Drop platform junk like `[FreeCourseSite.com]` and
  trailing resolution tags when renaming (the user renames, never the skill).
- Sections inside a course (modules, weeks) get their own browse page one
  level deep; deeper nesting still works but links to the raw folder.
- Keep loose files out of the root.

## 3. Optional: audit before organizing

If the user already has a messy folder, list the top-level entries and report
(do not change anything): how many look like courses, which look like stray
files, and which names look duplicated. Let the user decide what moves.

## 4. Hand-off

When the layout is agreed, move on to `references/dashboard.md`. If the user
wants a learning plan next, continue with `references/coach.md`.
