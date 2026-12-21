# AI Tutorial Library

**Find any course in your library in seconds, and know what to learn next.**

A skill for Claude and ChatGPT-style assistants (plus a plain Python script that works without any AI) that organizes a folder of courses, builds a searchable dashboard, and coaches you through an AI learning path.

**[Open the live demo](https://seriozi.github.io/ai-tutorial-library/)** (sample data, nothing to install)

![Course-finder dashboard](assets/dashboard.png)

## Try it in 60 seconds

No install needed:

1. Open [`chat-versions/paste-prompt.md`](chat-versions/paste-prompt.md), copy the prompt, and paste it into Claude, ChatGPT or any assistant.
2. Answer its six questions.
3. You get a plan sized to your weekly time, with a skip list.

Prefer a reusable setup? Install the skill below in Claude, or build a ChatGPT
version with [`chat-versions/custom-gpt.md`](chat-versions/custom-gpt.md).

## What you get

- **Course-finder dashboard:** one offline HTML file with search, categories and tags, date and size filters, stars, personal notes, "Surprise me", duplicate flags and CSV export. No server, no account.
- **Library setup:** a simple folder convention (one subfolder per course) the assistant can set up with you.
- **Learning coach:** a staged AI roadmap, a plan sized to your weekly time, and an optional progress profile you own.

Works for any subject, not only AI. Use it for courses and tutorials you own or are licensed to use; this repo contains the system, never course files.

![Searching the dashboard](assets/dashboard-search.png)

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
chat-versions/          paste-in prompt and Custom GPT setup
```

## License

MIT. See `LICENSE`.
