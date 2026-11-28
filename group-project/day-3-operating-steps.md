# Day 3 · improve your existing group app

**Start with your group's edited Day 2 workspace, originally based on checkpoint 14.** Do not load checkpoints 15–22: those are Ian's demonstration copies. Do not run catch-up, finish or reset over your group work.

On Day 2, build the two passenger stories and their UI, confirmation and functional checks. These operating steps begin **after the Day 3 morning demos**. You do not need to type along with Ian.

## Open this in Codex

Keep the same VS Code folder. Save All and make a copy/commit of your group changes before editing. Ask:

> Read AGENTS.md, PROJECT-BRIEF.md, this Day 3 guide and our current workspace. Preserve our new workflow. Apply the monitoring, masking and evaluation ideas demonstrated this morning to this app. Use the existing runner and frontend components. Add the regression scorecard from instructor/13.md without replacing our tools, fixtures or business logic. Implement the project's operating checks, explain the files changed and run deterministic tests. Do not run catch-up, finish or reset. Ask before live API calls. Report actual results and remaining gaps.

## 1. Enable the supplied views in place

In `workspace/config.json`, keep `checkpoint: 14`, `engine: langchain` and your other settings. Set only these existing flags to `true`:

```json
{
  "trace": true,
  "metrics_ui": true,
  "evaluation_ui": true,
  "friendly_errors": true
}
```

The runner and frontend already contain the supporting components. Flags reveal those components; they do not by themselves verify your new tools. Preserve their `tool_start` / `tool_result` events and return a clear error on a failed operation. The supplied runner records events under one run ID and creates an alert for a failed tool result.

Save All, then run from the repository root:

```sh
uv run workshop.py run
```

Try your new tool, open **Local traces and alerts**, and refresh. Show the real tool name/result. Add a deterministic fault switch for **your new tool**; the supplied `fault on` command affects flight search only. Demonstrate failure, no false saved action, one alert, fault off and a successful retry.

## 2. Protect synthetic details before collecting evidence

Read `workspace/guardrails.py`, `runner.py` and `tools.py`. Ask Codex to enable the supplied phone masking and apply redaction to model-bound tool results as well as trace events. Set `mask_input: true` in config.json. Preserve your newly added tool dispatch; do not replace tools.py wholesale.

Use `alex@example.test` and `+65 9123 4567`, never real contact details. Inspect displayed and stored traces after a fresh run. Keep baggage addresses in the confirmation form and required request storage, outside ordinary model/tool trace text. Masking examples are limited; do not claim all personal data is detected.

## 3. Add regression checks without changing the app version

Open `instructor/13.md`. It is an instructor guide, so **ignore its checkpoint start/finish commands**. Ask Codex to create only the `workspace/regression.py` file from its exact code block, then add deterministic tests for your new rules. Keep the original checks. Adapt imports only if your group intentionally changed the app structure.

Set `regression_ui: true` in config.json after creating the file. Save and run:

```sh
uv run workshop.py check
uv run workshop.py regression
uv run workshop.py run
```

Open **Regression scorecard → Refresh scorecard**. The original suite uses disposable fixtures rather than your active booking. Keep any failures visible; investigate them instead of deleting tests. The phone-masking check should fail if step 2 is incomplete.

## 4. Measure one improvement on your own workflow

The root `evaluate.py` is a five-case example for the original booking agent. Ask Codex to add a separate three-case project evaluation using your track's three prompts, the current `workspace/runner.py` and disposable copies of your fictional fixtures. Do not replace the original cases or reset your active demo data.

After the operator agrees to the API usage, run those three prompts before and after one small change. Use the same model and data, with fresh sessions. Record actual answers, outcomes, duration and input/output tokens in `PROJECT-RESULTS.md`; six requests total. Keep or revert the change based on those results. No speed improvement is required. Leave cost blank unless verified rates are configured.

## Finish with the same working copy

Complete the ten track cases, one peer-reported issue and its retest. Save the handover note and five slides. Continue using **Save All → `uv run workshop.py run`**. Submit your edited source and evidence; **there is no final checkpoint command**.
