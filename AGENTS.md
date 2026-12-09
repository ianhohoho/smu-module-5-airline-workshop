# Workshop guidance

Help a beginner with the current airline demo in workspace/. Read workspace/config.json first. Follow the current deck, the learner's request and the matching task brief. Explain changes simply, show the diff and check the actual result.

## Airline demos and required demo parts

- Demos are manual live coding in VS Code or the browser Playground. Do not direct participants to Codex or generate their demo edits. Codex is reserved for the separate hotel group project.

- Participants may follow the demos on all three days. Use the start and finish checkpoints stated on the current demo slide.
- Read SESSIONS.md and the matching participant guide from the deck. Every demo includes all its parts.
- Keep changes in workspace/. Do not edit official checkpoints or authoring files during a learner exercise.
- Run commands from the repository root. Use make run to apply changes and open the app. No manual frontend build is needed.
- Run catch-up or finish only when the learner asks or the current slide directs them to do so. These commands back up and replace workspace/.
- Keep the same workspace across parts. Run finish only after the final part, using the demo’s end checkpoint.
- Treat older hands-on and group-project documents as historical unless the current task explicitly uses them.

## Separate hotel group project

- The hotel project starts in a new Codex chat and is built and published on Sites. It does not extend an airline checkpoint.
- Follow the completed PROJECT-DELIVERABLES.md from the deck. Build the LangChain hotel finder and conversational booking-request app described there.
- Never run airline catch-up, finish or reset commands in the hotel project. Preserve the group's work between sessions.

## Data, access and verification

- Keep the airline API key in the ignored root .env. Never print keys or copy them into source, UI, logs or documentation. Do not ask the learner to paste a key into Codex chat.
- Preserve ownership checks, explicit approval, quote expiry and duplicate protection.
- Use fictional data only. Do not connect to real airline or hotel systems.
- Live model calls may cost money. Use the smallest relevant test. Preserve the benchmark's confirmation step.
- Distinguish observed results from expected behaviour. Report failed tests and gaps.
