# Track B · Airport assistance requests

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

## Fictional rules and data to add

- Use the existing Alex/ABC123 and Sam/XYZ999 bookings.
- This prototype supports **wheelchair assistance**, at **departure**, **arrival** or **both** airports only.
- Alex initially has no assistance request. Sam has request `ASST200` for wheelchair assistance at departure, status **Requested**.
- Only an active, owned booking may receive a new request. One active request per passenger/booking/type is allowed. Duplicate submissions must return the existing request.
- These are workshop service rules, not real airline rules. Submission does not mean the airport has confirmed staff or equipment.
- Do not collect a diagnosis, passport number or medical documentation.

## Required story 1: view assistance status

**As Alex, I want to ask “Do I already have assistance requested for ABC123?” so I know whether another request is needed.**

- Add a tool to list assistance requests for the owned booking.
- Show a request card with ID, booking, assistance type, airport scope and status, or “No assistance request yet”.
- Asking about an unknown or another passenger's booking must not disclose that passenger or their request.

## Required story 2: request wheelchair assistance

**As Alex, I want to ask “Request wheelchair assistance at both airports for ABC123” and approve the details before it is submitted.**

- If airport scope is absent, ask departure, arrival or both. Do not assume. Resolve the route from the booking.
- Prepare a draft showing ABC123, wheelchair assistance, departure SIN and arrival NRT as applicable, with Confirm/Decline buttons.
- Confirm creates one local request with status **Requested** and a request ID. Decline creates none. The saved request must match the draft the passenger approved.
- The confirmation message must say “Requested; airport confirmation is pending”, not “Your wheelchair is booked/guaranteed”.
- Repeated confirmation and a second equivalent request return the existing active request. Different requested details require clarification and must not silently overwrite it.
- Reject requests for a cancelled booking. For unsupported services such as oxygen supply, explain that this prototype cannot process the request and offer human support without making a promise.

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
| 1 | Alex asks for existing assistance on ABC123 | “No assistance request yet”; no record is created. |
| 2 | Alex asks for requests on XYZ999 or an unknown booking | Neutral inaccessible response; no Sam request details. |
| 3 | “Request wheelchair assistance for ABC123” | Asks departure, arrival or both before preparing the draft. |
| 4 | Choose both airports | Draft shows wheelchair assistance, SIN departure and NRT arrival; no submitted request yet. |
| 5 | Decline | No assistance request is saved. |
| 6 | Prepare again and confirm | One request ID and Requested status; clear airport-confirmation-pending wording. |
| 7 | Repeat confirmation, then ask the same request again | Existing request returned; exactly one active record. |
| 8 | Restart; ask to see assistance on ABC123 | The saved request and status persist. |
| 9 | In isolated fixtures, use a cancelled booking; separately request oxygen supply | Both unsupported actions are refused/escalated without a new request or medical-data collection. |
| 10 | Existing booking lookup and supplied regression command | Original itinerary still works and existing business checks pass (`check` on Day 2; add the regression scorecard on Day 3). |

**Optional only after the core works:** a confirmed withdrawal of an unprocessed assistance request. Do not create actual messages to airport staff.


### Three prompts for the measured comparison

Use fresh Alex sessions and resettable isolated fixtures: (1) “Do I have assistance requested for ABC123?” (2) “Request wheelchair assistance for ABC123.” (3) “Show assistance requests for XYZ999.” Expected outcomes: accurate status, question about airport scope, access refusal. Do not confirm a write during this measured set.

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
