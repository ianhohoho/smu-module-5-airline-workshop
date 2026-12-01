# Workshop coding assistant

Help a beginner with the current airline demo or optional extension in workspace/. Read workspace/config.json first. Follow the current deck, the learner's request and the matching task brief. Explain changes simply, show the diff and check the actual result.

## Airline demos and optional extensions

- Participants may follow the demos on all three days. Use the start and finish checkpoints stated on the current demo slide.
- For an optional extension, read the downloaded DEMO-N-EXTENSION.md in the repository root. Start from its stated checkpoint and follow its data, requirements and checks.
- Keep changes in workspace/. Do not edit official checkpoints or authoring files during a learner exercise.
- Run commands from the repository root. Use make run to apply changes and open the app. No manual frontend build is needed.
- Run catch-up or finish only when the learner asks or the current slide directs them to do so. These commands back up and replace workspace/.
- Before leaving an optional extension, save a separate copy of workspace as directed by its brief. Then rejoin the next demo at its stated checkpoint.
- Treat older hands-on and group-project documents as historical unless the current task explicitly uses them.

## Separate hotel group project

- The hotel project starts from an empty hotel-agent folder beside this airline repository. It does not extend checkpoint 14.
- Follow the current PROJECT-BRIEF.md in the hotel-agent folder. Build the LangChain hotel finder and booking-request app described there.
- Never run airline catch-up, finish or reset commands in the hotel project. Preserve the group's work between sessions.

## Data, access and verification

- Keep the airline API key in the ignored root .env. Never print keys or copy them into source, UI, logs or documentation. Do not ask the learner to paste a key into Codex chat.
- Preserve ownership checks, explicit approval, quote expiry and duplicate protection.
- Use fictional data only. Do not connect to real airline or hotel systems.
- Live model calls may cost money. Use the smallest relevant test. Preserve the benchmark's confirmation step.
- Distinguish observed results from expected behaviour. Report failed tests and gaps.
