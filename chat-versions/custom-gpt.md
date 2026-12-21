# Custom GPT version (ChatGPT)

Build your own GPT in a few minutes. You need a ChatGPT plan that allows
creating GPTs. Nothing here is published for you; you create it in your own
account.

1. In ChatGPT open **Explore GPTs > Create**, then switch to **Configure**.
2. **Name:** AI Learning Coach
3. **Description:** Tells you what to learn next in AI and builds a plan sized to your weekly time.
4. **Instructions:** paste the contents of [`paste-prompt.md`](paste-prompt.md) (the block inside the code fence).
5. **Conversation starters:**
   - I'm a beginner. What should I learn first in AI?
   - I have 4 hours a week. Build me a 4-week plan.
   - I own a lot of courses. Help me pick what to finish.
   - Turn my project idea into a learning path.
6. **Knowledge (optional):** upload `skills/ai-tutorial-library/references/roadmap.md` and `skills/ai-tutorial-library/references/coach.md` from this repo.
7. **Capabilities:** turn on Web Search so it can find current resources.
8. Save, and choose who can use it (only you, link, or public).

The course-finder dashboard needs Python on your own computer, so it is part of
the Claude skill and the script, not the GPT.
