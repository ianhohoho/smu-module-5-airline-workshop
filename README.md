# Module 5 · Airline agent workshop

Build a fictional airline support assistant over three days: raw model calls, LangChain and MCP, a managed Agents API comparison, then tracing, performance and tests. The chat interface and business-data layer are supplied. Coding along is optional; every practical session has a completed checkpoint.

This repository is independent of the teaching slide deck. All passengers, bookings, prices and policies are fictional. No Singapore Airlines systems are connected. The app runs on your laptop and uses your own OpenAI API key for live model calls.

## Start in VS Code

1. Download this repository (Code → Download ZIP, then extract), or clone it. Open the extracted folder in VS Code.
2. Open **Terminal → New Terminal** in that folder.
3. Run the setup command for your laptop:

| Laptop | One-time command |
| --- | --- |
| macOS | `bash setup.sh` |
| Windows PowerShell | `powershell -File .\setup.ps1` |

The scripts install uv if needed, download the pinned Python version, and install locked dependencies. No Node, Docker or database server is required. Network access is required. If an organisation blocks script execution or software installation, ask the classroom helper; do not disable device security. Codespaces preparation is deferred.

4. Close and reopen the VS Code terminal if `uv` is not found, then run:

```sh
uv run workshop.py configure
uv run workshop.py run
```

Paste **your own** API key into the hidden terminal prompt. It is saved to ignored `.env`, outside the editable workspace. ChatGPT subscriptions and API usage are separate. The instructor's key is not distributed.

## The classroom routine

At the start of a session, load its starting checkpoint. For session 5:

```sh
uv run workshop.py catch-up 4
uv run workshop.py run
```

Edit files in **workspace/**. Save All in VS Code. Rerun `uv run workshop.py run` to apply changes. The app restarts the backend and serves the current interface; an already-open preview refreshes automatically. Ordinary reruns preserve your code and fictional booking data.

At the end, rejoin the official version:

```sh
uv run workshop.py finish 5
```

After the Save All confirmation, this backs up your attempt, loads completed checkpoint 5, resets its fictional data, and restarts the app. `.env`, installed dependencies and previous backups stay in place. Repeating `finish 5` while already on 5 only restarts; it does not advance again. No automatic timer can overwrite your work.

Checkpoints are full snapshots in `checkpoints/0/` through `checkpoints/22/`. Your working folder stays `workspace/`; no Git branching or folder switching is needed. Recover an earlier attempt by copying selected files from the printed `backups/` folder into `workspace/`, then rerun. Do not copy API keys into checkpoints.

## Frontend progression

The interface is part of every checkpoint. Capability flags in `workspace/config.json` reveal the matching view during live coding, before Finish changes the checkpoint number. See [Frontend progression](FRONTEND-PROGRESSION.md).

## Where to go

- [Session map](SESSIONS.md): all 22 numbered practical sessions.
- [Instructor runbooks](instructor/README.md): exact starting point, edits, commands and expected evidence for 14 demos.
- [Hands-on tasks](hands-on/README.md): eight independent Codex tasks, checks and catch-up commands.
- [Operating and sharing guide](instructor/publishing.md): local scope and future workspace sharing checks.
- [Verification record](VERIFICATION.md): what was tested and what still needs a classroom rehearsal.

## Useful commands

| Command | Purpose |
| --- | --- |
| `uv run workshop.py list` | Show available numeric checkpoints. |
| `uv run workshop.py doctor` | Check dependencies and key presence without making an API call. |
| `uv run workshop.py check` | Check current workspace syntax and deterministic business rules. |
| `uv run workshop.py regression` | Run the dedicated booking scorecard at checkpoint 21 or 22. |
| `uv run workshop.py cli` | Chat in the terminal. |
| `uv run workshop.py eval` | Run five live test cases after confirmation. |
| `uv run workshop.py benchmark` | Compare two configurations on the same five live cases. |
| `uv run workshop.py fault on` / `fault off` | Simulate or clear flight-search failure. |
| `uv run workshop.py reset` | Reset fictional data and traces after confirmation; retain code. |
| `uv run workshop.py stop` | Stop only this repository's app and child processes. |

## What is supplied

`agent.py` contains the visible agent implementation. `tools.py` describes and dispatches tools. `business.py` owns fictional records, identity checks, approvals, quote expiry and duplicate protection. `runner.py` supplies event handling, logs and metrics. `frontend/` displays chat, tool calls and confirmation buttons. SQLite is a local file, not a separate service.

The passenger selector simulates signing in; it is **not production authentication**. The app binds to loopback and is not designed for public hosting. Email/phone masking is a teaching example, not comprehensive PII protection. Live output varies; deterministic checks do not prove model quality.

## Instructor maintenance

Edit `authoring/`, `data/` and `frontend/`, then run `uv run python authoring/build_checkpoints.py`. This regenerates official snapshots, never the learner's workspace. Keep `uv.lock` committed. Then run `uv run python authoring/build_docs.py` to refresh runbook snippets. Group-project material and Codespaces configuration are intentionally deferred.
