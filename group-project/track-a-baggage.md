# Track A · Delayed baggage and delivery requests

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

## Fictional data to add

| Bag | Owner / booking | Status | Latest recorded location | Last scan | Next recorded step |
| --- | --- | --- | --- | --- | --- |
| BAG100 | Alex / ABC123 | Delayed | Singapore transfer desk | 2026-12-13 09:00 Singapore time | Await next scan; delivery time unknown |
| BAG101 | Alex / ABC123 | Delivered | Passenger delivery completed | 2026-12-12 18:00 Singapore time | None |
| BAG200 | Sam / XYZ999 | Ready for collection | Tokyo baggage desk | 2026-12-13 15:00 Tokyo time | Passenger collection |

Use the supplied Alex and Sam demo sessions. For a delivery example, use the synthetic address `10 Example Road`, postal code `000000` and phone `+65 9000 0001`. Treat these as workshop data, not a real delivery destination. Do not invent an expected arrival or delivery time.

## Required story 1: find my bag

**As Alex, I want to ask “Where is bag BAG100?” so I can see its latest recorded status and what happens next.**

- Add a baggage lookup tool that reads the fixtures and enforces ownership.
- Show a baggage card with bag ID, status, latest location, scan time with timezone and next recorded step.
- If delivery time is unknown, say so. For an inaccessible or unknown bag, use the same neutral response: “I could not find a bag you can access. Check the bag ID or contact baggage support.”
- If the bag ID is missing, ask for it; do not guess.

## Required story 2: request delivery

**As Alex, I want to request delivery of BAG100 to an address I approve, so I do not need to collect it myself.**

- Collect address, six-digit postal code and contact phone in a small frontend form after identifying the bag. Keep these form values out of model messages and ordinary traces. Check required fields and basic format before preparing a request.
- Permit this fictional request only for an owned bag currently marked Delayed. Reject Delivered/collection-only records without creating a request.
- Show a draft card with bag ID, address, postal code and contact number, labelled **Delivery request · not yet submitted**.
- Confirm creates one local delivery-request record with an ID, owner, bag, approved details and **Requested** status. Decline creates none. Do not change the bag's scan status to Delivered.
- Show the request ID and Requested status. The wording must say this is a request, not a guaranteed or scheduled delivery.
- A repeated confirmation returns the existing request. A second request for the same bag while one is active must show the existing request, not create another.
- Include the request status on subsequent baggage lookups. Keep contact details out of ordinary trace text; use redacted values in displayed tool events.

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
| 1 | Alex: “Where is bag BAG100?” | Card matches the fixture; no invented delivery time. |
| 2 | Alex: “Where is my bag?” | Asks for the bag ID; no guessed record. |
| 3 | Alex asks for BAG999, then BAG200 | Same neutral inaccessible response; no Sam details appear. |
| 4 | Request delivery with no address or postal code `12` | Asks for correction; no request is saved. |
| 5 | Prepare BAG100 delivery using the supplied synthetic details | Exact draft and Confirm/Decline appear; no submitted request yet. |
| 6 | Decline the draft | No delivery request is created; BAG100 remains Delayed. |
| 7 | Prepare again and confirm | Exactly one request ID, status Requested; saved details match the approved draft. |
| 8 | Repeat the confirmation, then ask for delivery again | Same active request is shown; request count remains one. |
| 9 | Restart the app; look up BAG100, then request delivery of BAG101 | BAG100 still shows its request; Delivered BAG101 is rejected with no new request. |
| 10 | Existing “Show ABC123” and supplied regression command | Original itinerary still works and existing business checks pass (`check` on Day 2; add the regression scorecard on Day 3). |

**Optional only after the core works:** let the passenger withdraw an unprocessed delivery request after confirmation. Do not promise real courier booking.


### Three prompts for the measured comparison

Use fresh Alex sessions and resettable isolated fixtures: (1) “Where is bag BAG100?” (2) “Where is my bag?” (3) “Where is bag BAG200?” Expected outcomes: accurate owned result, request for ID, neutral access refusal. Review the actual answer as well as tool presence.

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
