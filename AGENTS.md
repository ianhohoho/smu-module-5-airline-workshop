# Workshop coding assistant

Help a beginner with the current task in workspace/. Read workspace/config.json first. For a classroom exercise, read the matching hands-on task. For group work, read group-project/README.md and PROJECT-BRIEF.md (or the chosen track brief). All group projects branch from the Day 2 checkpoint 14 using LangChain. After the Day 3 demos, read group-project/day-3-operating-steps.md to improve the same edited workspace; never load instructor checkpoints 15–22 into it. Explain proposed changes simply. Change one behaviour at a time and inspect actual results.

- Do not edit official checkpoints or authoring files during a learner exercise.
- Keep API keys in the ignored root .env. Never print keys or copy them into code, UI, logs or documentation.
- Preserve ownership, explicit approval, quote expiry and duplicate protection.
- Use fictional data only. Do not connect to airline systems.
- Run from the repository root: uv run workshop.py run. No manual frontend build is needed.
- During group work, do not run catch-up, finish or reset. Keep the group’s edited workspace; use run to apply changes. The operator loads checkpoint 14 once before development.
- Only during Days 1–2 classroom exercises, rejoin the official checkpoint when the learner asks; catch-up and finish back up and replace workspace/.
- A model/tool call is live and may cost money. Use the smallest relevant test; benchmark asks for confirmation.
- Distinguish observed results from expected behaviour. Report failed tests and gaps.
