# Handover and future publishing

The local app is a teaching simulation. It is not a public service and the passenger selector is not authentication. The configuration panel demonstrates editing agent instructions without code; it does not publish an agent to OpenAI.

## Local rehearsal (works with this repo)

1. In the instructor copy only, load checkpoint 21, enable builder in workspace/config.json as shown in Demo 14, and run the app. Finish at 22 after the rehearsal.
2. Set the assistant's purpose and tone; start a new session and test ABC123.
3. Fill workspace/handover.md with the audience, supported requests, owner names, observed tests and unresolved gaps.
4. Demonstrate stopping access on this laptop with `uv run workshop.py stop`.

## Actual platform sharing (pending class workspace)

1. Confirm the chosen visual platform and the instructor/learner account permissions.
2. Configure instructions and upload only the fictional policy material. Connect only prepared, authenticated tools scoped to the signed-in passenger.
3. Restrict sharing to the intended classroom audience.
4. Use a separate authorised learner account to open and test the published agent. Also verify an unauthorised account cannot access it.
5. Show the disable/unshare control, identify the support owner, and retain observed evidence.

Do not expose the local FastAPI app on the internet to simulate this step. No workspace, user access or publishing permission is provisioned by these scripts. Groups extend the final checkpoint-14 local app. Follow [group-project instructions](../group-project/README.md); do not run this instructor rehearsal over group work.
