# Run the workshop in GitHub Codespaces

Use VS Code in your browser if you cannot set up the workshop on your laptop.

## 1. Open your own Codespace

1. Sign in to GitHub and open [the workshop repository](https://github.com/ianhohoho/smu-module-5-airline-workshop).
2. Choose **Code → Codespaces → Create codespace on main**.
3. Wait for browser VS Code to open.
4. Open **Terminal → New Terminal**. Keep the repository root open.

Each participant uses their own Codespace and API key.

## 2. Set up the workshop

In the VS Code terminal, run:

```sh
bash setup.sh
```

This installs the Python environment and workshop packages. Wait for setup to finish.

Close that terminal. Open **Terminal → New Terminal** and select the **Workshop** profile if needed.

Run:

```sh
make doctor
make run --no-browser
```

If `make` is not recognised or runs GNU Make, use the repository shortcut directly:

```sh
./bin/make doctor
./bin/make run --no-browser
```

## 3. Open the app

1. Wait for the app to start. The first run may take up to 90 seconds while packages load.
2. Read the port printed in the terminal. The usual port is **8765**.
3. Open VS Code's **Ports** tab next to Terminal.
4. If the port is missing, choose **Forward a Port** and enter the printed port.
5. Keep **Port Visibility → Private**.
6. Choose **Open in Browser** for that port.

Use the forwarded browser link from the Ports tab. The terminal's `127.0.0.1` address refers to the remote Codespace.

At checkpoint 0, send a message to the starter app. This checks the interface without making a model call. A starter reply does not prove that your API key or later checkpoints work.

## 4. Add your own OpenAI API key

In the Workshop terminal, run:

```sh
make configure
```

Paste your own key into the hidden terminal prompt and press Enter. No characters appear while you paste.

- The key is saved in the Codespace's ignored `.env` file.
- It stays outside `workspace/` and survives catch-up commands.
- Do not paste the key into Codex chat, source code or a GitHub commit.
- `make doctor` checks key presence, not whether the key can make a successful API call.

Restart after configuring the key:

```sh
make run --no-browser
```

Follow the demo slide to load the required checkpoint. Live model requests use your OpenAI account's API access and billing.

## 5. Follow each demo

Use the starting checkpoint shown on the slide. For example:

```sh
make catch-up 5
make run --no-browser
```

Save All before catch-up. Confirm the prompt when you are ready for the command to back up and replace `workspace/`.

Install the official **Codex – OpenAI’s coding agent** extension from publisher **OpenAI** through the Extensions panel and sign in with your own account. The account-loading limitation observed in this test is recorded below.

Once Codex is working, ask it for the change shown in the demo. Save the files, then run:

```sh
make run --no-browser
```

The existing app tab refreshes after restart when its port is unchanged. If a different port is printed, forward and open that port.

At the end, follow the slide's finish command. Add `--no-browser` in Codespaces, for example:

```sh
make finish 6 --no-browser
```

Use the exact checkpoint number on the slide. Catch-up and finish replace workshop files after confirmation. Keep any separate hotel group project outside the airline workshop folder.

## 6. Check and stop

Run the local checks without making model requests:

```sh
make check
```

When finished:

```sh
make stop
```

Then open [your Codespaces](https://github.com/codespaces), find this Codespace and choose **Stop codespace**. Closing the browser tab does not itself stop the Codespace.

## Verification status · 1 December 2026

Verified in a real browser Codespace after the compatibility fixes:

- Setup and `make doctor` succeeded.
- The private port 8765 preview created a conversation and returned the checkpoint 0 starter answer.
- Catch-up loaded checkpoint 9 and returned to checkpoint 0 with backups.
- LangChain's MCP adapter started the supplied server over stdio and returned the Sunday flights.
- All 79 deterministic checks passed in Linux.
- The startup grace period is now 90 seconds. The original 12-second first start timed out. Later starts succeeded.

The official OpenAI Codex extension installed, but its account panel showed “We couldn’t load your account” after retry. Codex sign-in and prompt-based editing are not verified in this browser setup. Resolve that account issue before using Codespaces as the sole classroom option.

No OpenAI API key was uploaded for this test. Live model calls and the managed Agents API demo remain untested here. Participants need their own working API key and applicable account access.

No custom devcontainer is required. This uses the repository's setup script and Linux terminal profile.
