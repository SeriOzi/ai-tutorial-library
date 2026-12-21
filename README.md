# AI Tutorial Library

A skill for Claude and ChatGPT-style assistants that helps you **organize a
folder of AI courses, browse it with a searchable dashboard, and get coached on
what to learn next**.

- **Library setup**: a simple folder convention (one subfolder per course).
- **Course-finder dashboard**: search, tags, filters, folder sizes, stars,
  notes, "Surprise me", duplicate flags. One offline HTML file, no server.
- **Learning coach**: a staged AI roadmap, a plan sized to your weekly time,
  and an optional progress profile you own.

Works for any subject, not only AI.

> This repo contains the system, not courses. Never publish paid course files.

## Install

**Claude (claude.ai / desktop):** zip the `skills/ai-tutorial-library` folder
(so the folder itself is at the top of the zip) and upload it under
Settings > Capabilities > Skills.

**Claude Code:**
```bash
git clone https://github.com/SeriOzi/ai-tutorial-library
cp -r ai-tutorial-library/skills/ai-tutorial-library ~/.claude/skills/
```

**ChatGPT / Codex and other agents that read `SKILL.md`:** copy the same folder
into that tool's skills directory (for Codex this is `~/.codex/skills/` or a
repo's `.agents/skills/`; check your tool's docs for the current location).
Where skills are not supported, paste `SKILL.md` into a Project's or custom
GPT's instructions and upload the `references/` files; the assistant can then
run the interview and write `courses.json`, and you run the script yourself.

## Use

Say things like:

- "Index my courses folder" / "make me a course finder"
- "Rescan my tutorials, I added more"
- "I'm a beginner, what should I learn next in AI? I have 4 hours a week."

Or run the generator yourself:

```bash
python skills/ai-tutorial-library/scripts/build_dashboard.py \
  --root "/path/to/Tutorials" \
  --courses courses.json \
  --title "My Tutorials - Course Finder"
```

See `skills/ai-tutorial-library/examples/courses.example.json` for the
`courses.json` shape. Requires Python 3.8+ and nothing else.

## Layout

```
skills/ai-tutorial-library/
  SKILL.md              router + principles
  references/           library setup, dashboard, coach, roadmap
  scripts/              build_dashboard.py + HTML templates
  examples/             sample courses.json, learner profile
```

## License

MIT. See `LICENSE`.
