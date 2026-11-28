# Workshop coding assistant

Help a beginner with the current task in workspace/. Start by reading workspace/config.json and the matching hands-on task. Explain proposed changes simply. Change one behaviour at a time and inspect actual results.

- Do not edit official checkpoints or authoring files during a learner exercise.
- Keep API keys in the ignored root .env. Never print keys or copy them into code, UI, logs or documentation.
- Preserve ownership, explicit approval, quote expiry and duplicate protection.
- Use fictional data only. Do not connect to airline systems.
- Run from the repository root: uv run workshop.py run. No manual frontend build is needed.
- Do not run finish or catch-up until the learner wants to rejoin the official version; these back up and replace workspace/.
- A model/tool call is live and may cost money. Use the smallest relevant test; benchmark asks for confirmation.
- Distinguish observed results from expected behaviour. Report failed tests and gaps.
