# Group project · Merlion Stay hotel assistant

Build a new **LangChain agent** for customers of a fictional hotel chain. Help a guest **find a suitable hotel and submit a booking request**. Start in a new folder. Do not extend or copy an airline checkpoint.

## Get started in VS Code · no manual coding

1. Create an empty folder named `hotel-agent` beside your airline workshop folder. Open it using **File → Open Folder**.
2. Download this brief into that folder as `PROJECT-BRIEF.md`.
3. Open the Codex panel, start a new chat and paste the build prompt below. Codex creates the files, installs dependencies and starts the app. You do not need to write or edit code.
4. When the app opens, enter your own OpenAI API key in its **local setup screen**, not in Codex chat. The Python backend saves it in the ignored local `.env` file. The frontend must not store it in browser storage or include it in model calls, logs or subsequent responses.
5. Try the examples below in the app. Tell Codex what failed or what you want changed using the prompts in this brief.

## Paste into Codex · build the baseline

> - Read PROJECT-BRIEF.md and build this hotel assistant from scratch in this folder.
> - Use Python, LangChain's create_agent with ChatOpenAI, and a plain HTML/CSS/JavaScript chat frontend.
> - Use FastAPI to serve both the frontend and backend from one local process.
> - Keep all agent logic, tool execution and OpenAI calls in Python.
> - Use the fictional hotel data and two features below.
> - Show chat history, tool names/results and hotel cards.
> - Use tools for filtering hotel data and preparing a request. Require an explicit Confirm button before saving it locally.
> - Add a local setup screen for my own OpenAI API key: send it only to this app's Python backend, save it in an ignored .env file and never return, print or log it.
> - Do not put it in JavaScript or browser storage.
> - Bind the server to 127.0.0.1.
> - Create .env.example, .gitignore, pyproject.toml and a short README.
> - Provide a single `uv run app.py` command that installs declared dependencies, starts the server and opens the app in my browser on Windows or macOS.
> - No Node.js install or frontend build step.
> - Check my environment and handle the setup for me.
> - Run the app and tell me which local URL to open if the browser does not open automatically.
> - Keep this small: no real hotel API, payments, accounts, public deployment or airline workshop files.
> - Make the code changes yourself. Do not ask me to type code.
> - Run the checks you can and clearly identify any live checks that need my key or browser interaction.

## Ask Codex to change or fix the app

Paste one of these into the **Codex panel**, not the hotel chat:

- **Start / reopen:** “Start the hotel app in this folder and open its local page. If dependencies or setup are missing, fix them. Do not print my API key.”
- **Change the interface:** “Make hotel options easier to compare: show the area, room, nightly price, total stay cost and amenities together. Keep search rules and booking confirmation working. Implement and check the change, then restart the app if needed.”
- **Fix a failure:** “I entered [exact message] and saw [actual result]. The brief says I should see [expected result]. Find the cause, fix it, run the relevant checks and reopen the app. Keep the other requirements working.”
- **Check the work:** “Review the app against PROJECT-BRIEF.md. Run the checks you can. Give me exact messages and buttons to try for the remaining browser checks. Report failures honestly.”

Codex handles file edits and terminal commands. Your job is to choose the behaviour, try it, inspect the result and explain the design. If needed, the direct start command is `uv run app.py` in this folder's VS Code terminal.

## Feature 1 · Find a hotel

Ask for check-in, check-out, number of guests and maximum price per night if missing. Let the guest specify an area or an amenity. A search tool must filter the data in code. The model must not invent prices or availability. Show hotel name, area, room, price per night and total stay cost. If nothing fits, explain and ask whether the guest wants to change a requirement.

### Fictional hotel data

All properties are in Singapore and belong to **Merlion Stay**. One room accommodates at most two adults. The room counts below apply on **each night of 13 and 14 December 2026**, so the supported stay is check-in **13 Dec**, check-out **15 Dec**. Other dates are outside this prototype's data: explain that availability is unknown. Rates are in SGD, include all charges and stay fixed for this exercise.

| Hotel ID / name | Area | Room | Nightly price | Available rooms per night | Amenities |
| --- | --- | --- | ---: | ---: | --- |
| MS01 · Orchard | Orchard | Queen | S$180 | 2 | Wi-Fi, pool |
| MS02 · Airport | Changi | Twin | S$140 | 3 | Wi-Fi, airport shuttle |
| MS03 · Island | Sentosa | King | S$260 | 0 | Wi-Fi, pool, breakfast |

Calculate the number of nights and total in code. For two nights, Orchard costs S$360 and Airport S$280. A booking request is not a confirmed reservation and does not consume room inventory in this exercise.

## Feature 2 · Submit a booking request

When the guest chooses a matching hotel, show a request summary: hotel, room, dates, guests, nightly price and total. Present **Confirm request** and **Cancel** buttons. Do not save anything merely because the model says it has booked a room.

Confirm saves a local request with a request ID and status **Requested — hotel confirmation pending**. Cancel saves nothing. Repeated clicks must not duplicate the same request. Use a fictional guest name such as Alex. No passport, card or contact details are needed. Do not claim a room is reserved or paid for. Show the saved request after restarting the app.

## Try these examples

1. “Find a hotel in Singapore for two adults, 13–15 December 2026, under S$200 per night.” → Orchard and Airport. Correct two-night totals.
2. “I need a pool as well.” → Orchard only. The follow-up keeps the previous dates, guests and budget.
3. “Find a hotel under S$100 per night for those dates.” → no match. No invented hotel or relaxed budget.
4. Start a new chat: “Find me a hotel.” → asks for the missing details.
5. Choose Orchard, inspect S$360, then cancel → no request. Repeat and confirm → one saved Requested ID. A repeated click does not create a second record.

## Day 2 · Build the baseline (15:30–17:00)

Build the complete small journey: hotel search → select a stay → confirm or cancel a booking request. Use the concepts already taught: LangChain, prompts, typed tools, conversation history, fictional data, grounded replies and confirmed actions. Codex can write the code. Your group must run the app and inspect its result. Aim for one working end-to-end journey by the end of Day 2. Keep this folder for Day 3.

## Day 3 · Extend, test and present

| Time | What your group does | What to have by the end |
| --- | --- | --- |
| 13:30–14:30 · 1 hour | Extend the baseline using a concept from the morning. Choose one improvement below. Ask Codex to implement it and then test it in the browser. | A working improvement and an observed before/after example. |
| 14:30–15:00 | Continue working in your group. Try a search and a booking request. Fix a concrete problem. | One tested fix or recorded limitation. |
| 15:15–16:15 · 1 hour | Fix the issue, retest the journey and prepare the five slides below. Rehearse the demo. | Five slides and a short working demo. |

Choose one small extension linked to Day 3:

- **Monitoring and recovery:** show the tool name, duration and success/failure. Add a simulated search failure and a useful retry message. Never log the API key or unnecessary guest details.
- **Evaluation:** create repeatable checks for the five examples above. Show a failure, fix it and rerun. Distinguish tool-rule checks from live-model checks.
- **Safety:** validate the selected stay and total again before saving. Test Cancel, repeated Confirm and a manipulated or invalid selection. Ensure no unintended request is saved.
- **Performance:** compare the same three prompts before/after reducing irrelevant context. Record duration and answer correctness. Keep the change only if required behaviour still works.

Paste into Codex:

> - Read PROJECT-BRIEF.md.
> - We have built the baseline.
> - Add the [chosen extension] described in the Day 3 section.
> - Keep hotel search and confirmed booking requests working.
> - Make the edits yourself, run the relevant checks and launch the app.
> - Tell us exactly what to try in the browser. Do not ask us to type code.
> - Do not claim a test passed unless you ran it.

If the baseline is incomplete, first stabilise one working journey, then add a small improvement. No production monitoring service or public hosting is required.

## Deliver: your working app + exactly five slides

Include source, a short README and .env.example. Exclude .env, keys and installed dependencies. No separate report or scorecard is required.

| Slide | Exact content to include |
| --- | --- |
| **1 · User and journey** | Who uses the hotel agent. Their request. The steps from search to booking request. State what the prototype supports. |
| **2 · Agent architecture** | Draw chat UI → LangChain agent → tools → hotel data / saved requests. Label where OpenAI is called and where conversation history is kept. Explain what the model chooses and what code enforces. |
| **3 · Tools and controls** | Give one tool’s inputs and result. Show hotel filtering, calculated total and Confirm / Cancel. Explain when a request is saved and why it remains pending hotel confirmation. Demonstrate this journey. |
| **4 · Day 3 improvement** | Name the concept you applied, the problem it addressed and the change you made. Show a before/after example or test result. |
| **5 · Results and limitations** | Show one successful case and one edge/failure case with actual outcomes. State one remaining limitation and the next useful improvement. |

Each group has **10 minutes for five slides + demo, followed by 5 minutes for Q&A**: 15 minutes total. Presentations start at 16:15. Five groups take 75 minutes (until 17:30). Six groups take 90 minutes (until 17:45).

## Proposed grading · 100 marks

One shared group score. Codex can write all the code. Marks reward working behaviour, decisions, checks and understanding.

| Criterion | Marks |
| --- | ---: |
| User need and scope | 10 |
| Working hotel agent | 25 |
| Agent design and explanation | 15 |
| Safeguards and action controls | 15 |
| Day 3 improvement | 15 |
| Testing and limitations | 15 |
| Group presentation and understanding | 5 |
| **Total** | **100** |

Each criterion uses 0–4: no evidence, limited, developing, proficient, excellent. Marks = rating ÷ 4 × criterion maximum. Add first, then round the total once (0.5 up). Any one Day 3 extension can earn full marks. No extra features or report are required. Overall module weights and pass thresholds are separate.

## Keep the two folders separate

Use `smu-module-5-airline-workshop` for every class demo, including Day 3 follow-alongs. Its `make catch-up` and `make finish` commands apply only there. Use `hotel-agent` for the group project. It has no checkpoints. Keep working in the same hotel folder across both afternoons.
