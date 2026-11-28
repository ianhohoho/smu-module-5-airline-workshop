# Group project · START FROM CHECKPOINT 14

Extend the final LangChain airline assistant with one new passenger workflow. Reuse the supplied booking controls. Add operating checks to your own code after the Day 3 demos. This is a local prototype using fictional data.

## Starting the group project: exact instructions

**Start from the last participant checkpoint, 14.** All groups use the same complete LangChain app. The Agents API checkpoint is not the project base.

**“Branch” means continuing from the Day 2 app in your group working copy; no Git branch command is required. If the group already has edits based on 14, keep them and skip catch-up.**

1. Nominate one group operator's laptop as the working copy. Use the workshop repository already set up in VS Code; if making a separate group copy, set it up before the 90-minute block.
2. Save All. Open **Terminal → New Terminal** in the repository root.
3. Run the following **once, at the start of group work**:

```sh
uv run workshop.py catch-up 14
uv run workshop.py run
```

4. Type `y` at the save/backup confirmation. Check the app says **Checkpoint 14 · Visual configuration lab**. `workspace/config.json` should say `"engine": "langchain"`.
5. Copy the chosen track's requirements into Codex, or save the complete brief as `PROJECT-BRIEF.md` in the group repository and ask Codex to implement it.
6. Edit **`workspace/`**, not `checkpoints/14/`. Use **Save All → `uv run workshop.py run`** to apply changes. Restarting preserves the group's code and saved fictional records.
7. **Do not run `catch-up` or `finish` again during the project.** They load an official version and can replace the group's edits. Do not reset data while collecting evidence unless intentionally using disposable test fixtures.
8. Keep the same group copy on Day 3. Ian's demonstrations use his own copy. At submission, hand over the work; there is no final checkpoint command.

Each operator uses their own API key. Do not put a key in Codex, slides, shared files or the submission. No real passenger data, payments, airline APIs, external messages or public deployment are required.

## When to build what

- **Day 2:** branch from checkpoint 14 and build the two passenger stories, UI, confirmation and functional checks. Use `uv run workshop.py check` for existing rules.
- **Day 3 morning:** watch Ian using his separate checkpoints 15–22. Keep your own project unchanged.
- **Day 3 afternoon:** follow [Day 3 operating steps](day-3-operating-steps.md) to add traces, masking, evaluation and regression to your existing files. Do not load another checkpoint.

## Choose one extension track

Each group implements **both required user stories in one track plus the shared operating requirements in the selected brief**. Multiple groups may choose the same track. Supplied baseline features do not count as newly built work.

| Track | New capability beyond checkpoint 14 | Main learning task | Complete brief |
| --- | --- | --- | --- |
| **A · Delayed baggage** | Look up a bag's latest scan and request delivery after confirmation | New data, a read tool, a confirmed write and status display | [Track A](track-a-baggage.md) |
| **B · Airport assistance** | View assistance requests and submit a wheelchair-assistance request | A clear form/conversation, confirmation, duplicate handling and truthful status | [Track B](track-b-assistance.md) |
| **C · Arrive on time** | Find flights meeting an arrival deadline and extra-cost limit, then reuse the existing change flow | Structured constraints, filtering, time zones and explaining why an option qualifies | [Track C](track-c-arrival.md) |

These are three contexts for the same engineering lesson: add a bounded capability without losing control or operational visibility. A and B add a service workflow. C adds planning constraints to an existing booking action. All tracks require the interface to show their new capability, including working, empty, failed and completed/requested states.

## Explicit submission

Use the [single evidence-sheet template](PROJECT-RESULTS-template.md) for functional cases and operating checks.

| Deliverable | Required contents |
| --- | --- |
| **Working extension** | Same checkpoint-14 app, both track stories, one confirmed action, a visible new card/panel and an exception path. |
| **Changed source + run instructions** | Group's `workspace/` source, new tests, the chosen brief and a short README naming the start command and files changed. Include needed fixture files. Exclude `.env`, credentials, dependencies, caches, local state databases and personal logs. |
| **Ten-case evidence sheet** | Use the track's exact ten cases. For each: input/action, expected result, observed result, pass/fail, evidence file or screenshot and remaining issue. Distinguish live-agent checks from deterministic tests. |
| **Existing regression check** | After the Day 3 demos, add the supplied scorecard using the operating guide; run it and retain the result. This is additional to the ten project cases, not a substitute for them. |
| **Operating evidence and one improvement** | One trace, injected failure/alert/recovery, synthetic-PII check and three-prompt before/after table. Initial failure or peer feedback → change → retest → keep/revert decision. Faster performance is not required. |
| **Handover note** | Run/test/stop commands, supported scope, exception owner and two specific deployment gaps. |
| **Exactly five slides** | Use the format below. Include the group name and members. |

A feature is not complete merely because Codex says it is. The group must run it and inspect the user interface and saved result. Record unresolved failures; do not invent successful tests or hide limitations. Scope completion and honest evidence are both visible in the presentation.

### Five-slide presentation

| Slide | Include | Show rather than describe |
| --- | --- | --- |
| **1 · Passenger and problem** | Track, exact passenger request, why the existing app could not handle it | One concrete user story |
| **2 · Agent and integration** | Two required capabilities; what was supplied versus built; request → tool → saved result | Brief live demo of the successful journey |
| **3 · Controls and recovery** | Ownership/confirmation, an injected failure and recovery | Failed trace/run ID, alert and honest response; show that no false action was saved |
| **4 · Evaluation and improvement** | Ten-case results, regression outcome and three-prompt before/after comparison | Outcome, seconds/tokens, fix/retest and remaining failures |
| **5 · Operating limits** | What remains simulated/unsupported, who would review exceptions and the next change | A specific limitation, not “make it production-ready” |

Keep the live demo within 90 seconds of the five-minute presentation. Have screenshots or a short recording ready if the network fails, clearly identified as a recorded run.
