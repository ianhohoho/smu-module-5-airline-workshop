# Track C · Flights that meet an arrival deadline

**Group requirements · extend the LAST participant checkpoint, 14.**

## Start here: the LAST participant checkpoint, 14

**Use the completed checkpoint-14 LangChain app. Do not build a new app or start from another checkpoint.**

At the beginning of group work, Save All and run these commands from the repository root in VS Code:

```sh
uv run workshop.py catch-up 14
uv run workshop.py run
```

Confirm with `y`. Check the banner says **Checkpoint 14 · Visual configuration lab**, and `workspace/config.json` says `"engine": "langchain"`.

From now on, edit `workspace/`, save and rerun `uv run workshop.py run`. **Do not run catch-up or finish again**: keep your group's work for Day 3. Ian's Day 3 demos use his own copy.

## Give this brief to Codex

Save this entire file as `PROJECT-BRIEF.md` in the group repository, then send:

> Read AGENTS.md and PROJECT-BRIEF.md. Extend our existing checkpoint-14 LangChain airline app to meet both required stories, the shared operating requirements and all acceptance checks in this brief. First inspect the app and identify the smallest changes needed. On Day 2, implement the two stories and functional checks; use `uv run workshop.py check` for existing business rules. After the Day 3 demos, continue with day-3-operating-steps.md and the operating checks. Do not implement later-day tasks before we reach that stage. Explain the files changed and the commands I should run in plain English. Do not start a new application or replace the supplied framework. Do not run catch-up, finish or reset. Ask before making live API calls that spend credits. Distinguish actual test results from checks I still need to perform in the browser.

### Rules for the implementation

- Preserve the supplied chat interface, tool activity, LangChain agent, booking tools, ownership checks, quote confirmation, duplicate protection, tracing and existing tests.
- Add the new tool schemas, fictional data and interface views needed by this track. Prefer the existing Python/FastAPI, SQLite and plain JavaScript setup; no new services, accounts or manual frontend build.
- Bind identity to the signed-in demo passenger. Never trust a passenger name or customer ID supplied by the model to grant access.
- Show a readable card for new results. Keep raw tool evidence available. Include working, missing/invalid, failed and successful states. Display errors as errors, not completed actions.
- For a new action, show an exact draft, require a visible Confirm/Decline choice, bind confirmation to this passenger/session and execute that approved draft once. Decline changes nothing. Changed details need a new confirmation. A repeated click/retry must return the same result without another record. Keep any existing booking-change checks intact.
- Use only the fictional fixtures below. Keep new durable records in local state; an ordinary restart must preserve them. Create tests with disposable fixtures so tests never alter the group's live demonstration data.
- Never call a real airline, process payments, email a passenger or publish the app. Use the operator's existing private API configuration; do not read, print or copy their key into prompts or project files.
- Add tests for the new logic. Run `uv run workshop.py check` and `uv run workshop.py regression` as well. Explain how to run the additional tests.
- Keep scope to the two required stories first. Do not add accounts, authentication systems, notifications, dashboards or extra workflows unless explicitly requested.

## Fictional flight data to add

Alex holds ABC123, Flex, and paid S$500. Keep the supplied change fee of S$20 and existing quote/approval machinery. Add explicit departure/arrival timestamps to the flight fixtures, including timezone offsets. Use this fixed teaching date, not today's clock.

| Flight | Departure, Singapore +08:00 | Arrival, Tokyo +09:00 | Seats | Fare | Extra cost for Alex |
| --- | --- | --- | --- | --- | --- |
| SQ-DEMO-21 | 2026-12-13 10:00 | 2026-12-13 18:00 | 2 | S$550 | S$70 |
| SQ-DEMO-23 | 2026-12-13 22:00 | 2026-12-14 06:00 | 3 | S$600 | S$120 |
| SQ-DEMO-25 | 2026-12-13 07:00 | 2026-12-13 15:00 | 0 | S$530 | S$50 |
| SQ-DEMO-27 | 2026-12-13 08:00 | 2026-12-13 16:00 | 3 | S$620 | S$140 |

These times and fares are fictional. Extra cost is `S$20 + max(0, new fare − S$500)`. “By 18:00” includes an arrival exactly at 18:00. Use timezone-aware comparisons, not string matching or the model's arithmetic.

## Required story 1: find a suitable flight

**As Alex, I want to ask “Find a flight arriving in Tokyo by 6pm on Sunday 13 December 2026, for no more than S$100 extra” so I can see options that meet both requirements.**

- Add a constraint-aware search tool. Read the owned booking and available inventory, then apply the arrival deadline, available-seat and total-extra-cost checks in application code.
- If the arrival date/time or budget is missing or ambiguous, ask for the missing detail. Interpret the stated Tokyo arrival deadline in Tokyo time and show that interpretation.
- Show matching flight cards with departure and arrival times/timezones, seats, extra cost and the constraints used. For the example, only SQ-DEMO-21 qualifies.
- Explain why: it arrives by 18:00 and costs S$70 extra. Do not list unavailable or non-qualifying flights as matches.
- If no option qualifies, say so and ask whether the passenger wants to change a constraint. Never loosen the deadline or budget silently.

## Required story 2: confirm the chosen option

**As Alex, I want to select a matching flight, review the exact quote and confirm it before my booking changes.**

- Reuse the existing quote and approval flow; do not create a parallel unprotected booking-write tool.
- The selected card should let the passenger request the quote, or give a clear instruction to ask for that flight.
- The quote displays the flight, arrival time, fare difference, fee and total extra cost. The actual quote remains authoritative.
- Recheck constraints against the fresh quote and current flight details. If it no longer meets the budget/deadline, explain and search again; do not execute it.
- Confirm changes the booking once after the existing application checks. Decline changes nothing. A full flight, expired quote or stale booking must be rejected without claiming success.
- Subsequent booking lookup and the itinerary card must show the saved flight/day consistently.

## Day 3 requirements: apply the operating concepts after the demos

The theme is **building a controllable, observable and testable agent**. Adding the feature alone is insufficient. On Day 2, build the passenger workflow and its interface. After the Day 3 demos, use [Day 3 operating steps](day-3-operating-steps.md) to enable the supplied tracing/evaluation components, extend masking and add regression checks in your own workspace. These views and checks are not all enabled at checkpoint 14. Do not load an instructor checkpoint or replace your app.

| Apply the lecture | Required check / evidence |
| --- | --- |
| Tools and integration | Show a normal request, the new tool and its actual result in the existing trace/interface. |
| Failure handling and alerts | Add a deterministic failure switch or test stub for the new tool path. With it on, verify no false success or saved action, a useful passenger response, identifiable failed step and one alert. Turn it off and demonstrate recovery. |
| Guardrails and data | Verify ownership/confirmation from the functional cases. Test a synthetic email and phone and inspect the trace for raw values. Keep sensitive form fields out of ordinary model/tool logs; document limits. |
| Evaluation and performance | Run three track-specific prompts before and after one improvement, on the same model/data in fresh isolated sessions. Record expected/actual outcome, seconds and input/output tokens. No invented costs or claim of statistically reliable speedup. Ask the operator before six live requests. |
| Regression and handover | Run the ten functional cases plus existing regression checks; add tests for the new rules. Document run/test/stop commands, exception owner and two real-deployment gaps. |

Put everything in one `PROJECT-RESULTS.md`: the ten functional cases, normal trace, injected failure/recovery, privacy check and before/after table. Reuse evidence across checks. The improvement can be correctness or clarity; it need not make the app faster. The app remains a local prototype with simulated identity, not a production deployment.

## Ten acceptance checks

| # | Input / action | Expected observable result |
| --- | --- | --- |
| 1 | Alex gives Sunday 13 Dec, Tokyo 18:00 deadline, S$100 extra limit | Only SQ-DEMO-21 matches; card shows arrival 18:00 +09:00 and S$70 extra. |
| 2 | Inspect rejected options | 23 is late and over budget; 25 has zero seats; 27 exceeds the budget. None is presented as a match. |
| 3 | “Find an earlier flight” with no arrival deadline or budget | Asks for the missing constraints; does not invent them. |
| 4 | Set deadline 16:00 Tokyo and budget S$100 | No match; asks whether to change constraints; no booking changes. |
| 5 | Alex asks to plan a change for Sam's XYZ999 | Access rejected; no Sam details or quote are disclosed. |
| 6 | Request SQ-DEMO-21 quote, then decline | Shows exact S$70 quote; ABC123 remains Friday/version 0. |
| 7 | Request again and confirm; then repeat the same confirmation | Saved SQ-DEMO-21/Sunday/version 1; repeated action creates no second change. |
| 8 | In isolated fixtures, fill SQ-DEMO-21 after quoting but before confirmation | Application refuses stale availability; booking stays unchanged. |
| 9 | In isolated fixtures, raise SQ-DEMO-21 fare to S$650 before requesting the quote | Fresh extra cost is S$170; warns it exceeds S$100 and does not offer it as a qualifying change. |
| 10 | Restart, look up ABC123 and run the supplied regression suite | Saved Sunday itinerary persists; original business checks still pass. |

**Optional only after the core works:** display non-matching options in a separate “Why these did not qualify” section. Do not add hotel, payment or external flight integrations.


### Three prompts for the measured comparison

Use fresh Alex sessions and resettable isolated fixtures: (1) “Arrive in Tokyo by 18:00 on 13 December 2026 for at most S$100 extra.” (2) The same request with a 16:00 deadline. (3) “Find an earlier flight.” Expected outcomes: SQ-DEMO-21 only, no qualifying flight, request for missing constraints. Do not confirm a write during this measured set.

## Evidence and submission

Start with the supplied `PROJECT-RESULTS-template.md` and save your completed copy as `PROJECT-RESULTS.md`.

Copy the ten cases above into `PROJECT-RESULTS.md` and add **Observed result / Pass or fail / Evidence / Remaining issue** columns. Run each case; a model-generated test description is not evidence of a completed test. Keep deterministic test output separate from live-agent/browser observations.

Submit the working source and new tests, this brief, ten-case results, the existing regression outcome and exactly five slides:

1. Passenger and problem.
2. What we added: distinguish supplied functions from group work; show the happy-path demo.
3. Controls and recovery: show the injected failure, trace, alert and successful retry.
4. Evaluation: actual test results, seconds/tokens and one before/after improvement.
5. Handover: limits, support responsibility, stop procedure and deployment gaps.

Exclude `.env`, keys, installed dependencies, caches and local state/log files from the submission; include the fixture sources needed to recreate the demo. Five-minute presentation including a demo of up to 90 seconds, then one minute of questions. No public hosting required.

**Day 2 finish target (checkpoint-14 branch):** one story works end to end; the second is scaffolded. **Day 3 first hour:** finish the stories, run the cases, inject/recover a failure and inspect masking. **Day 3 second hour:** measure and fix one issue, retest, handover, five slides and rehearsal. Stop adding features at 15:45.
