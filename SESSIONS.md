# Course and checkpoint map

Checkpoint numbers identify saved app versions, not the number of classroom sessions. Keep snapshots 0–22.

## Days 1–2: 14 participant practicals

Nine demos + five hands-on exercises. Start at the checkpoint shown, then finish at the next. Save All first.

| Day | Activity | Start | Finish |
| --- | --- | --- | --- |
| 1 | Demo 1: Make the first live model call | `catch-up 0` | `finish 1` |
| 1 | Demo 2: Build the booking lookup loop | `catch-up 1` | `finish 2` |
| 1 | Hands-on 1: Make booking errors easy to understand | `catch-up 2` | `finish 3` |
| 1 | Demo 3: Ask Codex for one small interface change | `catch-up 3` | `finish 4` |
| 1 | Hands-on 2: Turn a booking result into an itinerary card | `catch-up 4` | `finish 5` |
| 1 | Demo 4: Answer from a supplied fare-policy passage | `catch-up 5` | `finish 6` |
| 1 | Demo 5: Replace the raw loop with LangChain | `catch-up 6` | `finish 7` |
| 1 | Hands-on 3: Connect the supplied flight-status tool | `catch-up 7` | `finish 8` |
| 2 | Demo 6: Connect alternative-flight search through MCP | `catch-up 8` | `finish 9` |
| 2 | Hands-on 4: Make one flight full and check the options | `catch-up 9` | `finish 10` |
| 2 | Demo 7: Complete a change after the customer confirms | `catch-up 10` | `finish 11` |
| 2 | Hands-on 5: Test decline, confirm and repeated confirmation | `catch-up 11` | `finish 12` |
| 2 | Demo 8: Run the same journey through the Agents API | `catch-up 12` | `finish 13` |
| 2 | Demo 9: Configure the assistant without editing code | `catch-up 13` | `finish 14` |

Prefix commands with `uv run workshop.py`. Run `uv run workshop.py run` after catch-up. Finish restarts automatically. Checkpoint 13 is the Agents API comparison; 14 returns to LangChain.

## Group project: branch from the Day 2 checkpoint, 14

Start group work from checkpoint 14. If loading a fresh group copy, use `uv run workshop.py catch-up 14` once, then `uv run workshop.py run`. If already editing a group copy based on 14, keep the files and use run only. This uses the same LangChain app completed on Day 2. Monitoring, masking and evaluation improvements are applied to group code after the Day 3 demos; do not load instructor snapshots 15–22.

Read [the group brief](group-project/README.md). From now on: edit workspace/, Save All and run. **Do not use catch-up or finish again during group work.**

## Day 3 morning: five instructor-only demos

Watch Ian. Keep the group copy unchanged. These checkpoint transitions are for the instructor’s separate copy only.

| Demo | Instructor snapshots |
| --- | --- |
| 10: Find the failed tool in a trace | 14 → 15 |
| 11: Run a small before-and-after experiment | 16 → 17 |
| 12: Inspect ownership and data masking | 18 → 19 |
| 13: Run the booking-agent regression scorecard | 20 → 21 |
| 14: Rehearse the handover and access checks | 21 → 22 |

Instructor snapshots 16, 18 and 20 retain completed failure-response, shorter-context and masking examples. Hands-on 6–8 are optional reference cards, not assigned classroom segments. The group requirements apply these concepts to your own new tool.
