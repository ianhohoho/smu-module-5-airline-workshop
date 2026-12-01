> Historical schedule. For the current sequence, optional extensions and hotel group project, use the [live deck](https://smu-module-5-workshop.ianhojy.chatgpt.site) and [session map](SESSIONS.md).

# Three-day course schedule

Times are Singapore time. Each lecture precedes its associated demo. The code-along and hands-on rows are separate. Lunch remains 12:30–13:30; tea breaks remain 10:30–10:45 and 15:00–15:15.

### Day 1 · From model call to LangChain

| Time | Section | Content / participant output |
| --- | --- | --- |
| 09:00–09:25 | Welcome and setup | Airline example; VS Code; starter; each participant's own API key; numeric checkpoint routine. |
| 09:25–09:40 | Lecture: Model Calls | Messages, instructions, replies; a reply does not change a booking. |
| 09:40–10:00 | Demo 1: First live reply | Follow the single model call. **0 → 1**. |
| 10:00–10:30 | Lecture: Tools and Agent Loops | Tool schemas; model requests versus application execution; permissions; stopping and errors. |
| 10:30–10:45 | Tea break | |
| 10:45–11:25 | Demo 2: Booking lookup | Follow the raw loop; inspect a tool request and returned booking. **1 → 2**. |
| 11:25–12:00 | Hands-on 1: Clear booking responses | Use Codex to improve valid, missing-reference and unknown-booking responses. **2 → 3**. |
| 12:00–12:15 | Lecture: Agent Interfaces | Messages, tool activity, working/failed states and keeping secrets on the backend. |
| 12:15–12:30 | Demo 3: One interface change | Ask Codex to improve error styling in the supplied chat scaffold. **3 → 4**. |
| 12:30–13:30 | Lunch | |
| 13:30–13:55 | Hands-on 2: Itinerary card | Display the tool's actual route, day, flight and seat. **4 → 5**. |
| 13:55–14:10 | Lecture: Retrieval and Knowledge | Policy passages, sources, fare matching and missing evidence. |
| 14:10–14:35 | Demo 4: Policy retrieval | Add the supplied policy-search tool and source cards. **5 → 6**. |
| 14:35–15:00 | Lecture: Frameworks and Memory | What LangChain replaces; conversation history versus saved records; passenger separation. |
| 15:00–15:15 | Tea break | |
| 15:15–15:45 | Demo 5: LangChain | Replace the raw loop while keeping the same tools and interface. **6 → 7**. |
| 15:45–16:25 | Hands-on 3: Flight status | Connect the supplied status tool and its card; test a follow-up and a new passenger session. **7 → 8**. |
| 16:25–16:45 | Participant consolidation | In pairs, run a lookup, a policy question and a flight-status follow-up; use Codex to investigate one failure. Stay at 8. |
| 16:45–17:00 | Recap and questions | Explain one request from passenger message through tool result to answer. |

### Day 2 · Booking actions, then group development

| Time | Section | Content / participant output |
| --- | --- | --- |
| 09:00–09:15 | Recap and readiness | Start from 8; check the existing LangChain app. |
| 09:15–09:35 | Lecture: Tool Integration | MCP client/server roles, tool discovery and failed connections. |
| 09:35–10:00 | Demo 6: MCP flight search | Connect the supplied local server; inspect Sunday options and cards. **8 → 9**. |
| 10:00–10:30 | Hands-on 4: Availability | Make one fictional flight full and verify that search excludes it. **9 → 10**. |
| 10:30–10:45 | Tea break | |
| 10:45–11:05 | Lecture: Confirmation and Actions | Quotes, approvals, fresh availability, ownership and duplicate protection. |
| 11:05–11:40 | Demo 7: Confirmed change | Quote a Sunday flight, confirm, inspect the saved booking and follow-up answer. **10 → 11**. |
| 11:40–12:15 | Hands-on 5: Confirmation checks | Use Codex to test decline, confirm and repeat against saved state. **11 → 12**. |
| 12:15–12:30 | Discussion: Failed actions | Compare unclear replies with actual saved records; explain why retries need care. |
| 12:30–13:30 | Lunch | |
| 13:30–13:45 | Lecture: Managed Execution | Where the loop runs, managed sessions and controls that remain in the app. |
| 13:45–14:10 | Demo 8: Agents API comparison | Compare the same journey and follow-up. **12 → 13**; copying the implementation remains optional. |
| 14:10–14:25 | Lecture: Visual Configuration | Instructions, previewing behaviour and the difference between local configuration and publishing. |
| 14:25–14:45 | Demo 9: Configuration panel | Return to LangChain; edit guidance through the supplied interface. **13 → 14**. |
| 14:45–15:00 | Project baseline preview | Show the **last participant checkpoint, 14**: existing booking functions, chat, tool cards and confirmations. Explain that groups add operating checks on Day 3 after the demos. |
| 15:00–15:15 | Tea break | |
| 15:15–15:30 | Group briefing and setup | Choose one track; nominate the operator; open the group copy; load **checkpoint 14**; verify its banner. |
| **15:30–17:00** | **Group work 1 · 90 minutes** | Paste the chosen requirements into Codex. Implement the first story end to end and scaffold the second. Show its tool activity in the existing chat; record a working example. Operating checks come after the Day 3 demos. Keep the same working copy for Day 3. |

### Day 3 · Instructor demonstrations, then group completion

**Every morning demo slide must say: “Watch Ian's demo. Keep your group project open. Do not run catch-up or finish.”** No participant checkpoint transition is assigned.

| Time | Section | Content / tangible instructor example |
| --- | --- | --- |
| 09:00–09:10 | Recap | Groups name one working feature and one unresolved issue. |
| 09:10–09:25 | Lecture: Monitoring and Alerts | Run IDs, failed steps, useful alerts and sensitive data in logs. |
| 09:25–09:45 | Instructor demo: Diagnose a failure | Turn on a simulated outage; inspect the tool failure, customer response and alert; recover. |
| 09:45–10:00 | Lecture: Performance and Cost | Same task and inputs; time, tokens, quality and configured cost estimates. |
| 10:00–10:25 | Instructor demo: Compare configurations | Run the five-case comparison; show shorter context, actual measurements and a keep/revert decision. |
| 10:25–10:30 | Pair discussion | Pick one measurement that would help your own project. |
| 10:30–10:45 | Tea break | |
| 10:45–11:00 | Lecture: Guardrails and Personal Data | Ownership, confirmation, untrusted text and masking limits. |
| 11:00–11:20 | Instructor demo: Test protections | Attempt another passenger's booking, an unapproved action and synthetic-PII exposure; inspect actual results. |
| 11:20–11:35 | Lecture: Evaluation and Regression | Expected outcomes, deterministic assertions, human judgement and evidence. |
| 11:35–12:00 | Instructor demo: Regression scorecard | Introduce a failing expectation, run the suite, restore it and refresh the scorecard. Contrast with live-answer review. |
| 12:00–12:15 | Lecture: Operations and Handover | Who uses the app, who supports it, access, stopping it and remaining limits. |
| 12:15–12:30 | Instructor demo: Handover rehearsal | Use the local guide and evidence views. Identify what still needs real hosting/authentication; do not imply the local app is deployed. |
| 12:30–13:30 | Lunch | |
| **13:30–14:30** | **Group work 2 · 60 minutes** | Complete both stories; follow the Day 3 operating guide in the existing workspace, then run the ten cases and regression scorecard. Inject one failure, inspect its trace/alert and recover; check synthetic-data masking. Record failures honestly. |
| 14:30–15:00 | Peer testing | Pair groups: another team tries one normal request and one failure case. Return one concrete issue with reproduction steps. For five groups, use a ring. |
| 15:00–15:15 | Tea break | |
| **15:15–16:15** | **Group work 3 · 60 minutes** | Fix the most important issue; compare the same three prompts before/after. Retest, complete the handover note and five slides, then rehearse. Freeze new features by 15:45. |
| **16:15–16:57** | **Group presentations** | Up to six slots: **5 minutes slides + demo, 1 minute questions, 1 minute handover**. With five groups, use the remaining slot for feedback. |
| 16:57–17:00 | Closing recap | What was added, what was tested and what remains limited. |


See [session mapping](SESSIONS.md) and [group instructions](group-project/README.md).
