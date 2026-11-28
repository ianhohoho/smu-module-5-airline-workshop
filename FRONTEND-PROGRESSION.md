# The interface evolves with the agent

Each checkpoint includes `frontend/` as well as the agent and configuration. Edit the working copy in `workspace/frontend/`. Save All, then run `uv run workshop.py run`; no Node install or build step is needed.

The shared scaffold contains the views. Capability flags in `workspace/config.json` reveal them when the matching code is added. Enable the matching flags as the capability is added; a view works while the banner still says checkpoint X−1. During Days 1–2 practicals, Finish installs the official X snapshot, including its frontend. Groups instead load the last participant checkpoint, 14, once and extend that full interface; do not run Finish or catch-up again over group edits. Day 3 demos use the instructor copy.

| Checkpoint | Participant-visible change | Setting / evidence |
| --- | --- | --- |
| 0–1 | Chat, working state, model reply | No tool or monitoring panels yet |
| 2–3 | Tool requests and returned data | `tool_ui`; expand the result |
| 4 | Clearer failure styling | Edit `frontend/style.css` with Codex |
| 5 | Booking itinerary card | `ui_cards`; details from get_booking |
| 6–7 | Retrieved policy passages and source IDs | `policy_ui`; search_policy result |
| 8 | Flight status card | `flight_ui`; get_flight_status |
| 9–10 | Available flight cards with seats and price | search_flights; MCP label in activity |
| 11–13 | Quote, Confirm/Decline, saved record | Actual quote result triggers the panel |
| 14 | Editable instruction panel | `builder` |
| 15–16 | Run history, tool steps and linked alerts | `trace`; Refresh after each request |
| 17–18 | Request metrics and saved evaluation comparisons | `metrics_ui`, `evaluation_ui`; benchmark/eval then Refresh |
| 19–20 | Masked identifiers in displayed events | `mask_input` and tool-result masking |
| 21 | Saved business-rule regression scorecard | `regression_ui`; regression then Refresh |
| 22 | Configuration panel plus operational evidence | `builder` returns for handover |

Refresh buttons only read saved local evidence. They do not call a model. Evaluation reports remain available separately for comparison until catch-up/reset clears the working state; those actions are confirmed and catch-up backs up your attempt. Tool presence is not an overall answer-quality score. Regression checks are deterministic and do not measure live model quality.
