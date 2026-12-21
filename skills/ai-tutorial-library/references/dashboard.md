# Dashboard mode

Builds `course-finder.html` (plus a `course-home.html` in each course and an
`index.html` in each section) for a folder where every subfolder is one
course. Everything is plain HTML that opens offline from `file://`.

## What the user gets

Search; sort; category and tag filters (rare tags auto-collapse); date-added
and folder-size filters; starring; personal notes per course; optional short
description per course; "Surprise me" random pick; recently opened strip;
duplicate and broken-link flags (review only, never auto-fixed); light/dark
theme; CSV export of the filtered list; print stylesheet; optional
`glossary.html`. Stars and notes live in the browser (localStorage) and can
be exported/imported as JSON.

## Workflow

### 1. Confirm the folder
Ask which folder to scan. Its immediate subfolders must each be one course.
A Downloads folder or mixed content is the wrong target.

### 2. Scan
List immediate subfolders; skip names starting with `.` or `_`, loose files,
and previously generated pages. If `course-finder.html` already exists this is
a **rescan**: extract its embedded catalog (regex `const courses = (\[.*?\]);`),
keep every existing category and tag unchanged (the user may have corrected
them), and only categorize folders that are new.

### 3. Agree the categories
Propose 5-12 broad categories that fit *this* folder, and confirm with the
user before tagging everything. Reuse an existing catalog's categories on
rescans.

### 4. Tag each course
Write `courses.json` (see `examples/courses.example.json`):
`[{"category": "...", "name": "<exact folder name>", "tags": ["<category>", "..."]}]`

- `tags[0]` must equal the category string.
- Mirror the category/tags of a similar, already-tagged course for consistency.
- Reuse the existing tag vocabulary; tags work best naming a tool, platform or
  technology from the title. Generic courses often need only the category tag.
- Never start a category or tag with `=`, `+`, `-` or `@` (spreadsheets read
  these as formulas when the CSV is opened).
- Don't treat "Level 2 / Level 3" series or per-audience packs as duplicates;
  the script flags true near-duplicates itself.
- Do not include `path`, `dateAdded`, `dupGroup`, `brokenLink`, `sizeBytes`;
  the script computes them. `desc` (1-3 sentences) is optional.

### 4b. Optional glossary
Write `glossary.json`:
```json
{
  "categories": {"Agents": "One-sentence description."},
  "tags": {"LangChain": ["Frameworks", "One-sentence description."]}
}
```
Partial glossaries are fine; missing entries show "No description yet."

### 4c. Optional course descriptions
Descriptions must be grounded in each course's real section/lesson titles.
Large single batches degrade into repeated boilerplate, so:
- Work in batches of about 40-50 courses.
- Feed a compact structure manifest (category, tags, section titles, a capped
  sample of lesson titles with extensions and numbering stripped).
- Ban filler such as "comprehensive", "professional-grade", "step-by-step".
- Never reuse the same opening across courses.
- Verify afterwards with a script: every course has exactly one description;
  no two are identical; no group shares the same first 5-6 words; no banned
  phrase appears; each description shares words with its course's own titles.
- Regenerate only the courses that fail. If a course is mostly placeholder
  lessons, say so plainly.

### 5. Run the generator

```bash
python scripts/build_dashboard.py \
  --root "/path/to/Tutorials" \
  --courses courses.json \
  --title "My Tutorials - Course Finder" \
  [--glossary glossary.json] \
  [--scan-root "/actual/path/readable/now"] \
  [--skip-sizes]
```

`--root` is the path the user's browser will resolve (it decides the
`file://` link style: `G:\Tutorials` on Windows, `/Users/me/Tutorials` on
macOS). `--scan-root` is only needed when the assistant sees the folder at a
different path than the user does (sandbox mount). `--skip-sizes` speeds up
rescans of very large libraries. Run `python scripts/build_dashboard.py --help`
for the current options.

### 6. Verify before saying "done"
- The embedded `const courses = [...]` re-parses as valid JSON with the
  expected length.
- If `node` exists: extract the `<script>` body and run `node --check`.
- The script's broken-link count should be 0 on a normal run.
- With `--scan-root`: open one `course-home.html` and confirm its links use
  the `--root` path, not the sandbox path.
- Sanity-check the printed course/category/tag counts.

### 7. Present
Hand over `course-finder.html` (and `glossary.html` if made). Mention that
stars/notes live in that browser, and call out any flagged duplicates or
broken links for the user to decide on.

## Safety notes
- Only writes `course-home.html`, `index.html`, `course-finder.html`,
  `glossary.html`. Never deletes, renames or moves course files.
- Re-running is safe and does not reset the user's stars or notes.
- "Date added" is the folder's modified time; on native Linux filesystems it
  can shift when files are added, so mention that if dates look off.
- Large libraries: size scanning and section pages are the slow parts; use
  `--skip-sizes` or run in chunks if a per-command timeout applies.
