# Handover and future publishing

The local app is a teaching simulation. It is not a public service and the passenger selector is not authentication. The configuration panel demonstrates editing agent instructions without code; it does not publish an agent to OpenAI.

## Local rehearsal (works with this repo)

1. Finish at checkpoint 22 and start the local configuration panel.
2. Set the assistant's purpose and tone; start a new session and test ABC123.
3. Write a handover note: intended audience, supported requests, unsupported requests, policy owner, support owner, test results and unresolved gaps.
4. Demonstrate stopping access on this laptop with `uv run workshop.py stop`.

## Actual platform sharing (pending class workspace)

1. Confirm the chosen visual platform and the instructor/learner account permissions.
2. Configure instructions and upload only the fictional policy material. Connect only prepared, authenticated tools scoped to the signed-in passenger.
3. Restrict sharing to the intended classroom audience.
4. Use a separate authorised learner account to open and test the published agent. Also verify an unauthorised account cannot access it.
5. Show the disable/unshare control, identify the support owner, and retain observed evidence.

Do not expose the local FastAPI app on the internet to simulate this step. No workspace, user access or publishing permission is provisioned by these scripts. The course's group-project requirements will be developed separately.
