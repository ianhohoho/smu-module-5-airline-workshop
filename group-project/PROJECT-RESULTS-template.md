# Group project evidence

Group:
Members:
Chosen track:
Operator / working copy:

**Starting point: last participant checkpoint, 14; LangChain.**

Supplied capabilities we reused:
New capabilities we added:

## Functional acceptance cases

Copy the exact inputs and expected results from your track brief. Fill observed results only after running the check. Identify whether it was a live-agent/browser check or a deterministic test.

| # | Input / action | Expected | Observed | Method | Pass / fail | Evidence / remaining issue |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |
| 6 | | | | | | |
| 7 | | | | | | |
| 8 | | | | | | |
| 9 | | | | | | |
| 10 | | | | | | |

Existing regression command and observed result:
New deterministic test command and observed result:

## Observe a normal request

- Passenger request:
- Run ID:
- New tool and actual result:
- Grounded reply / saved state:
- Redacted evidence location:

## Inject a failure, then recover

- Exact switch or test stub used:
- Failing request:
- Failed run ID and tool step:
- Alert shown for that run:
- Passenger response:
- Proof no unintended action was saved:
- How the fault was cleared:
- Retry outcome and evidence:

This was an injected test fault, not a real airline outage.

## Inspect synthetic data handling

- Synthetic email/phone used:
- Where input and tool events were inspected:
- Were raw values absent from displayed and saved traces?
- Other sensitive fields handled by this track:
- Remaining masking / access limitations:

Never put a real person's details, API key or credential in this document.

## Measure one improvement

Change tested:
Reason for change / failure or peer feedback that prompted it:
Model used:
Fixture version:
Three prompts used:

Use the same model, fixtures and three prompts, with a fresh session for each request. Record actual results. Six observations do not prove a reliable performance improvement. Cost may remain unconfigured.

| Configuration | Prompt # | Expected outcome | Actual outcome | Seconds | Input tokens | Output tokens | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Before | 1 | | | | | | |
| Before | 2 | | | | | | |
| Before | 3 | | | | | | |
| After | 1 | | | | | | |
| After | 2 | | | | | | |
| After | 3 | | | | | | |

Keep or revert, and why:
Retest result for the original issue:
Unresolved issues:

## Handover

- Supported workflow:
- Run command: `uv run workshop.py run`
- Project test command:
- Existing regression command: `uv run workshop.py regression`
- Stop command: `uv run workshop.py stop`
- Person/role responsible for exceptions:
- Deployment gap 1:
- Deployment gap 2:

## Final deliverables

- [ ] Working extension of checkpoint 14, both required stories.
- [ ] New readable UI and one confirmed action / handled exception.
- [ ] Source and fixture files, tests, brief and run instructions.
- [ ] This completed evidence sheet; recorded failures are visible.
- [ ] Exactly five slides; normal journey and operating evidence included.
- [ ] No `.env`, keys, installed dependencies, local state databases or personal logs in the submission.
