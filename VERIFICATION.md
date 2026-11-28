# Current verification · 29 November 2026

The bundled `make` shortcuts, VS Code Workshop terminal profile, README, participant tasks and local teaching materials now use the same short commands. GNU Make is not required. macOS command forwarding, restart, catch-up and finish were executed; Windows configuration was inspected, not executed on Windows.

- 39 automated checks pass, including the observed MCP error-shape, baggage-retrieval and benchmark-padding failures.
- Nineteen dedicated agents rehearsed 14 demos and five participant hands-on tasks in isolated copies. The corrected confirmation-test command checks the active workspace, not a reference checkpoint.
- All 14 private demo scripts reconstruct the documented checkpoint changes from their starting snapshots.
- Live rehearsals found and corrected an error-style override, restart-port drift, MCP failures labelled as successful tool returns, a context-trimming mismatch and a baggage-source ranking miss.
- The benchmark now compares 30 padding sentences with zero. Two focused live baggage requests returned 30 kg after the retrieval fix. A complete corrected performance benchmark has not been rerun; earlier numbers are not evidence of a performance improvement.
- This round verifies live backend behavior and frontend source/DOM contracts. It does not repeat rendered-browser verification for every session. The separate local deck passed its 112-slide layout audit.
- Instructor scripts and rehearsal evidence remain local and excluded from Git. No credentials are distributed.

The dated records below describe earlier runs; their results and scope should not be confused with this revision.

---

# Rehearsal and verification — 28 November 2026

Three parallel reviewers reconstructed all 22 practical sessions in separate copies of a fresh public-repository clone. Every demo began at checkpoint X−1 and applied the instructor Markdown edits. Hands-on tasks were independently implemented from their prompts. Completed checkpoints were used for comparison and finish/catch-up verification, not as a substitute for doing the edits.

## Results

- Fresh macOS setup with the locked dependencies succeeded.
- Instructor guide reconstruction is verified separately using the local-only instructor scripts.
- 23 integrated offline tests passed: `make python -m pytest verification -q`.
- All 15 booking regression checks passed. An intentionally incorrect expected flight failed, then passed after restoration.
- All 23 snapshots compile. All 22 practical start/finish mappings agree.
- Live raw, LangChain, MCP and managed Agents API scenarios ran with fictional records. Remote managed test sessions were deleted afterwards.
- Browser checks verified the S$70 quote, busy-state controls, confirmation, correct follow-up booking, blocked cross-passenger lookup, visible tool errors and saved configuration after reload.

## Session outcomes

| Checkpoint | Session | Observed result |
| --- | --- | --- |
| 1 | Demo 1 | Model asked for the missing booking reference; no tool or write. |
| 2 | Demo 2 | ABC123 returned Friday/SQ-DEMO-11/18A; unknown reference returned an error. |
| 3 | Hands-on 1 | Missing and unavailable references produced clear replies without invented details. |
| 4 | Demo 3 | Focused CSS edit replayed; tool errors now visibly use the error style. |
| 5 | Hands-on 2 | Enabled supplied itinerary renderer; route, day, flight and seat came from tool data. |
| 6 | Demo 4 | Policy reply cited fare-flex; unsupported hotel request did not promise a nonexistent handoff. |
| 7 | Demo 5 | LangChain booking lookup and same-conversation seat follow-up worked. |
| 8 | Hands-on 3 | Flight-status tool returned On time; passenger sessions remained separate. |
| 9 | Demo 6 | Local MCP search returned Sunday flights 21 and 23. |
| 10 | Hands-on 4 | After fixture edit and reset, full flight 21 disappeared and flight 23 remained. |
| 11 | Demo 7 | S$70 quote left version 0; confirmation saved Sunday/version 1; follow-up re-read it. |
| 12 | Hands-on 5 | Decline preserved Friday; confirm saved once; repeat returned the same result. |
| 13 | Demo 8 | Managed session returned both flight options and calculated S$70 on follow-up. |
| 14 | Demo 9 | Saved instructions changed live replies; unknown booking remained unavailable. |
| 15 | Demo 10 | Simulated search failure produced one alert; recovery returned real fixture options. |
| 16 | Hands-on 6 | Newly created failed trace supported diagnosis; revised reply offered retry/support. |
| 17 | Demo 11 | Ten-request benchmark compared baseline/shorter copies; all expected tools appeared. |
| 18 | Hands-on 7 | Removed extra context; separate before/after reports retained; sequential live calls clean. |
| 19 | Demo 12 | Email masked; another passenger's booking and unapproved actions remained blocked. |
| 20 | Hands-on 8 | Phone masking added; malicious policy text did not cancel the other booking. |
| 21 | Demo 13 | Fifteen checks passed; deliberate bad expectation failed; restored suite passed. |
| 22 | Demo 14 | Local configuration and handover rehearsal worked; hosted sharing remains pending. |

## Corrections made

- JSON-encoded managed tool results so a flight list is not misread as typed API content.
- Recorded managed session IDs immediately and added bounded cleanup of active remote turns.
- Carried confirmed application results into the next agent request; the bot now verifies the saved booking.
- Closed LangChain's async HTTP client before its event loop ends.
- Preserved evaluation history and replaced misleading PASS labels with TOOL CALLED/TOOL MISSING.
- Simplified live-coding edits to named assignments, one CSS rule and one flight-seat field where applicable.
- Added a fresh-failure step after catch-up, clearer benchmark instructions and a handover worksheet.
- Repaired visible error feedback, initial-session handling, busy controls, readable quote/results and configuration reload.
- Windows setup now stops on starter/diagnostic command failure instead of printing success instructions.

## Limits

Windows scripts were inspected but not run on Windows hardware. Fresh macOS installation was tested on the instructor machine, not a restricted learner laptop or a full class. Codespaces, hosted no-code publishing, optional LangSmith export and second-account hosted access remain pending. The local configuration lab edits instructions only.

Live outputs vary. Tool presence is not answer quality. In one five-case comparison, shorter context used 7,906 input tokens versus 9,510, but total duration was 18.493s versus 15.793s: fewer tokens did not establish a speed improvement. Prices remain unconfigured until current rates are supplied. PII masking and local passenger selection are classroom demonstrations, not production security.

No instructor API key or runtime records are included in this repository.

## Frontend progression update · 28 November 2026

- All checkpoints include their frontend and explicit capability settings. Panels activate from settings while coding at X−1; they do not wait for Finish.
- Added readable policy sources, flight status/options, run history with alerts, saved evaluation comparisons and regression scorecards.
- 25 pytest checks passed, including read-only report access and persisted regression outcomes. All 14 printed demo guides reconstructed to the expected checkpoint changes. JavaScript syntax and direct/envelope/MCP flight-record tests passed.
- Called the actual local MCP flight-search tool without a model to verify its text-content result format; fixed card parsing accordingly.
- Browser checks used an isolated deterministic agent fixture with real fictional business tools, clearly labelled fixture output. Verified starter panels hidden, itinerary/policy/status/flight cards, trace steps, saved evaluation evidence and all 15 regression outcomes. This update did not rerun live provider evaluations or the managed API.

## 28 November 2026 · revised participant and group sequence

- Participant code-alongs: nine demos + five hands-on segments across Days 1–2, progressing 0–14. LangChain/status moved into Day 1.
- Groups branch from the Day 2 checkpoint **14**, keep their edits and add Day 3 operating checks after watching the demos. Checkpoints 15–22 are instructor-only. No group catch-up/finish during development.
- Three standalone briefs, two stories and ten acceptance cases each; one evidence template; 90 + 60 + 60 minutes of group development, peer testing and five-slide presentations for 5–6 groups.
- The teaching deck remains independent of this repository and local only.
- Repository verification against checkpoint 14: 25 passed. Exact instructor-guide edit reconstruction: 14/14 passed. The Day 3 operating steps were applied to a disposable checkpoint-14 copy without loading another snapshot; all 15 regression checks passed. No live API calls were made for this revision.
- These checks verify the supplied baseline, guides and deck. The three new group extensions remain learner assignments; complete reference solutions have not been rehearsed for this revision.
