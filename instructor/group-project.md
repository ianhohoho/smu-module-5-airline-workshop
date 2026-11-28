# Group-project facilitation

## Before class

Use the Day 2 checkpoint 14 as the common LangChain baseline. All snapshots 0–22 remain available. Participants complete 14 practical segments across Days 1–2, then branch from checkpoint 14. Day 3 monitoring/performance/guardrail/evaluation demos use your separate instructor copy; never ask groups to catch up during those demos.

Read the [three track briefs](../group-project/README.md), [evidence template](../group-project/PROJECT-RESULTS-template.md) and [schedule](../SCHEDULE.md). Rehearse a reference extension for each track before teaching; these briefs are requirements, not prebuilt student solutions.

## Day 2 handoff · 15:15–15:30

1. Say: **Every group starts from the LAST participant checkpoint, 14.** Nominate one laptop/operator and choose one track. Multiple groups can use the same track.
2. Ask the operator to Save All and open the repository-root VS Code terminal.
3. Run `uv run workshop.py catch-up 14`, confirm `y`, then `uv run workshop.py run`.
4. Verify the banner is **Checkpoint 14 · Visual configuration lab** and `workspace/config.json` says `engine: langchain`.
5. Ask them to open the full chosen track file, save it as `PROJECT-BRIEF.md`, copy the evidence template to `PROJECT-RESULTS.md` and send its included prompt to Codex.
6. Say: **From now on, edit workspace/, Save All and run. Do not run catch-up or finish. Keep this copy on Day 3.**

## Development blocks

| When | Time | Inspect before moving on |
| --- | --- | --- |
| Day 2 15:30–17:00 | 90 min | First story works end to end; second started; new tool activity in chat; saved example and one issue. |
| Day 3 13:30–14:30 | 60 min | Both stories, ten cases, Day 3 operating steps, regression, injected failure/alert/recovery and synthetic-PII check. |
| Day 3 14:30–15:00 | 30 min peer test | Another group tries a normal and failed request; returns reproducible feedback. Five groups can form a ring. |
| Day 3 15:15–16:15 | 60 min | Fix main issue; same three prompts before/after; results and five slides. Freeze new features at 15:45. |

Use the trace, fault, privacy and evaluation tasks to apply the lectures to the group's new capability. Do not require a separate monitoring platform or replacement framework. Live evaluations need operator consent and the operator's own key. If time runs short, record incomplete requirements honestly; do not invent passing results.

## Presentations · 16:15–16:57

Reserve six seven-minute slots: five minutes for exactly five slides including a live demo of up to 90 seconds, one minute questions and one minute changeover. With five groups, use the sixth slot for feedback. Closing recap: 16:57–17:00.

Slides: (1) passenger/problem, (2) agent/integration and successful demo, (3) controls/recovery, (4) evaluation/improvement, (5) operating limits. Check that groups distinguish supplied baseline features from their own extension, and actual results from intended behaviour.

Collect changed source and fixtures/tests, brief, short handover README, PROJECT-RESULTS.md and five slides. Exclude keys, .env, dependencies, state databases and personal logs. There is **no final checkpoint command**.
