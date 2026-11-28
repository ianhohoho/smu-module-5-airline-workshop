# Numbered practical sessions

Every session starts at the preceding checkpoint and ends at its own number. Save All before changing checkpoints.

| Session | Activity | Start | Finish |
| --- | --- | --- | --- |
| 1 | Make the first live model call | `catch-up 0` | `finish 1` |
| 2 | Build the booking lookup loop | `catch-up 1` | `finish 2` |
| 3 | Make booking errors easy to understand | `catch-up 2` | `finish 3` |
| 4 | Ask Codex for one small interface change | `catch-up 3` | `finish 4` |
| 5 | Turn a booking result into an itinerary card | `catch-up 4` | `finish 5` |
| 6 | Answer from a supplied fare-policy passage | `catch-up 5` | `finish 6` |
| 7 | Replace the raw loop with LangChain | `catch-up 6` | `finish 7` |
| 8 | Connect the supplied flight-status tool | `catch-up 7` | `finish 8` |
| 9 | Connect alternative-flight search through MCP | `catch-up 8` | `finish 9` |
| 10 | Make one flight full and check the options | `catch-up 9` | `finish 10` |
| 11 | Complete a change after the customer confirms | `catch-up 10` | `finish 11` |
| 12 | Test decline, confirm and repeated confirmation | `catch-up 11` | `finish 12` |
| 13 | Run the same journey through the Agents API | `catch-up 12` | `finish 13` |
| 14 | Configure the assistant without editing code | `catch-up 13` | `finish 14` |
| 15 | Find the failed tool in a trace | `catch-up 14` | `finish 15` |
| 16 | Explain a failure and improve the response | `catch-up 15` | `finish 16` |
| 17 | Run a small before-and-after experiment | `catch-up 16` | `finish 17` |
| 18 | Remove irrelevant context and measure the difference | `catch-up 17` | `finish 18` |
| 19 | Inspect ownership and data masking | `catch-up 18` | `finish 19` |
| 20 | Repair one missing protection and retest | `catch-up 19` | `finish 20` |
| 21 | Run the booking-agent regression scorecard | `catch-up 20` | `finish 21` |
| 22 | Rehearse the handover and access checks | `catch-up 21` | `finish 22` |

Prefix every command with `uv run workshop.py`. Run `uv run workshop.py run` after catch-up. Finish also restarts automatically.

Session 13 compares the managed API. Session 14 returns to LangChain for the local visual configuration lab. Sessions 15–22 continue on LangChain. Checkpoints remain sequential, even when the implementation changes.
