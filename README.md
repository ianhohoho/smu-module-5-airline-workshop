# Module 5 · Airline agent workshop

Build a fictional airline support assistant in Days 1–2, then extend and test it as a group: raw model calls, LangChain and MCP, a managed Agents API comparison, then tracing, performance and tests. The chat interface and business-data layer are supplied. Coding along is optional. Days 1–2 have nine demos and five hands-on exercises, ending at checkpoint 14. Every group then branches from the Day 2 app at **checkpoint 14**. Day 3 morning demos are instructor-only.

This repository is independent of the teaching slide deck. All passengers, bookings, prices and policies are fictional. No Singapore Airlines systems are connected. The app runs on your laptop and uses your own OpenAI API key for live model calls.

## Start in VS Code

1. Download this repository (Code → Download ZIP, then extract), or clone it. Open the extracted folder in VS Code.
2. Open **Terminal → New Terminal** in that folder.
3. Run the setup command for your laptop:

| Laptop | One-time command |
| --- | --- |
| macOS | `bash setup.sh` |
| Windows PowerShell | `powershell -File .\setup.ps1` |

The repository supplies a `make` shortcut for the VS Code **Workshop** terminal on Mac and Windows. It forwards commands to the Python launcher; GNU Make, Xcode and build tools are not needed. These terminal settings apply only to this folder. If VS Code asks, trust this workshop folder after reviewing its source.

The scripts install uv if needed, download the pinned Python version, and install locked dependencies. No Node, Docker or database server is required. Network access is required. If an organisation blocks script execution or software installation, ask the classroom helper; do not disable device security. Codespaces preparation is deferred.

4. Close the setup terminal. Choose **Terminal → New Terminal** and check its profile is **Workshop**. Then run:

```sh
make configure
make run
```

Paste **your own** API key into the hidden terminal prompt. It is saved to ignored `.env`, outside the editable workspace. ChatGPT subscriptions and API usage are separate. The instructor's key is not distributed.

## Group project: EVERY GROUP STARTS FROM CHECKPOINT 14

At the Day 2 group briefing, nominate one operator and open the workshop folder in VS Code. Save All. In the repository-root terminal, run **once**:

```sh
make catch-up 14
make run
```

Type `y`. Verify **Checkpoint 14 · Visual configuration lab** in the app and `"engine": "langchain"` in `workspace/config.json`.

Then follow the [group-project instructions](group-project/README.md): choose one track, implement both stories and keep one evidence sheet. **Edit workspace/, never checkpoints/14/.** After edits, Save All and run `make run`.

**Do not run catch-up or finish during group development or Day 3 demos.** They replace workspace/ with an official snapshot. Keep the same group copy on Day 3 and submit your actual changes; there is no final checkpoint command.

## Participant routine: Days 1–2 only

At the start of a participant practical, use the checkpoint shown on its slide. For the activity ending at checkpoint 5:

```sh
make catch-up 4
make run
```

Edit files in **workspace/**. Save All in VS Code. Rerun `make run` to apply changes. The app restarts the backend and serves the current interface; an already-open preview refreshes automatically if its port is unchanged. If the terminal prints a different URL, open that new URL. Ordinary reruns preserve your code and fictional booking data.

At the end, rejoin the official version:

```sh
make finish 5
```

After the Save All confirmation, this backs up your attempt, loads completed checkpoint 5, resets its fictional data, and restarts the app. `.env`, installed dependencies and previous backups stay in place. Repeating `finish 5` while already on 5 only restarts; it does not advance again. No automatic timer can overwrite your work.

Checkpoints are full snapshots in `checkpoints/0/` through `checkpoints/22/` (15–22 are instructor-only). Your working folder stays `workspace/`; no Git branching or folder switching is needed. Recover an earlier attempt by copying selected files from the printed `backups/` folder into `workspace/`, then rerun. Do not copy API keys into checkpoints.

## Frontend progression

The interface is part of every checkpoint. Capability flags in `workspace/config.json` reveal the matching view during live coding, before Finish changes the checkpoint number. See [Frontend progression](FRONTEND-PROGRESSION.md).

## Where to go

- [Session map](SESSIONS.md): 14 participant practicals, five instructor-only demos and the group branch from 14.
- [Course schedule](SCHEDULE.md): lecture, demo, hands-on and group blocks across three days.
- [Group project](group-project/README.md): start at 14; three complete briefs, acceptance cases and submission format.
- [Hands-on tasks](hands-on/README.md): five classroom tasks; three older exercises retained as optional instructor references.
- [Verification record](VERIFICATION.md): what was tested and what still needs a classroom rehearsal.

## If the shortcut is not found

Open the repository **root** in VS Code, close the old terminal and create a new **Workshop** terminal. If you choose a different terminal profile, call the shortcut directly: `./bin/make run` on Mac/Linux, or `.\bin\make.cmd run` in Windows PowerShell. Use the same path with `configure`, `catch-up 4` or another command. No shell-profile edits or global aliases are required.

## Useful commands

| Command | Purpose |
| --- | --- |
| `make list` | Show available numeric checkpoints. |
| `make doctor` | Check dependencies and key presence without making an API call. |
| `make check` | Check current workspace syntax and deterministic business rules. |
| `make check --confirmations` | Check decline, approval and duplicate protection in your current workspace. |
| `make regression` | Run the dedicated booking scorecard after adding it with group-project/day-3-operating-steps.md, or in instructor checkpoints 21–22. |
| `make cli` | Chat in the terminal. |
| `make eval` | Run five live test cases after confirmation. |
| `make benchmark` | Compare two configurations on the same five live cases. |
| `make fault on` / `make fault off` | Simulate or clear flight-search failure. |
| `make reset` | Reset fictional data and traces after confirmation; retain code. |
| `make stop` | Stop only this repository's app and child processes. |

## What is supplied

`agent.py` contains the visible agent implementation. `tools.py` describes and dispatches tools. `business.py` owns fictional records, identity checks, approvals, quote expiry and duplicate protection. `runner.py` supplies event handling, logs and metrics. `frontend/` displays chat, tool calls and confirmation buttons. SQLite is a local file, not a separate service.

The passenger selector simulates signing in; it is **not production authentication**. The app binds to loopback and is not designed for public hosting. Email/phone masking is a teaching example, not comprehensive PII protection. Live output varies; deterministic checks do not prove model quality.

## Instructor maintenance

Edit `authoring/`, `data/` and `frontend/`, then run `make python authoring/build_checkpoints.py`. This regenerates official snapshots, never the learner's workspace. Keep `uv.lock` committed. Then run `make python authoring/build_docs.py` to refresh the participant docs. Instructor scripts are local-only and excluded from this repository. Group-project briefs live in group-project/. Codespaces configuration remains deferred.
