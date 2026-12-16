# Multi-Goods LLM Bargaining Platform

This repository provides an LLM bargaining platform for a seller and buyer negotiating over one or more catalog items. It supports typed proposals, conditional bundle discounts, role-private prompts, event logging, SQLite persistence, JSONL export, replay, experiments, metrics, and failure reports.

## Install

From the repository root:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev,analysis]"
```

The editable install exposes the `bargaining_platform` package. The development extra installs pytest and the analysis extra installs matplotlib for report figures; `report` still runs without matplotlib and only skips the figures.

## CLI overview

Every operation is an explicit subcommand. Run `python -m bargaining_platform.cli --help` or append `--help` to any command for its options.

### Run one negotiation

Check a scenario JSON file without starting a negotiation:

```powershell
python -m bargaining_platform.cli check-scenario --scenario scenarios/shop_bundle.json
```

Run a negotiation and save it to `results/runs.db`:

```powershell
python -m bargaining_platform.cli run --scenario scenarios/shop_bundle.json
```

LLM runs use model aliases from the packaged whitelist at
`bargaining_platform/model_whitelist.v1.json`. Set separate role keys or a shared key:

```powershell
$env:SELLER_LLM_API_KEY = "seller-provider-key"
$env:BUYER_LLM_API_KEY = "buyer-provider-key"
python -m bargaining_platform.cli run --scenario scenarios/shop_bundle.json `
  --seller-model deepseek-flash `
  --buyer-model deepseek-flash
```

`LLM_API_KEY` is the optional shared key when a role-specific key is unset. Both
roles must resolve to a key; runs are rejected when either key is missing.
The whitelist currently includes GPT, Gemini, DeepSeek, Qwen, Kimi/Moonshot, and
GLM/Zhipu aliases, and declares per-model `capabilities.thinking_param` support.
Keys are read from the process environment and are not stored.
The web UI loads enabled aliases (including `supports_thinking`, without private
provider details) from `GET /models` and role-specific prompt filenames from
`GET /prompts`. For each run, `/runs` accepts independent `seller_model`,
`buyer_model`, `seller_prompt`, and `buyer_prompt` selections, plus optional
shared generation hyperparameters (`temperature`, `max_tokens`, and
`enable_thinking`). On the CLI (`run` and `experiment`), pass `--temperature`,
`--max-tokens`, and `--enable-thinking` / `--disable-thinking`. The Web UI
exposes these three controls with a one-click recommended preset (`0.7 / 1024 / Off`)
and disables `On` when either selected model does not support thinking.
`enable_thinking=false` is omitted on non-thinking models (semantically equivalent),
while `enable_thinking=true` is rejected on unsupported models.
Prompt selections must be listed files in `prompts/`; the default for each role
is `{role}_multi.txt`. Place additional role-prefixed `.txt` templates there to
make them available in the web UI. Only filenames, never prompt contents, are listed.

Role-specific prompt templates can be selected at runtime:

```powershell
python -m bargaining_platform.cli run --scenario scenarios/shop_bundle.json `
  --seller-prompt prompts/seller_single.txt `
  --buyer-prompt prompts/buyer_single.txt
```

CLI prompt options continue to accept explicit file paths, including older
`*_prompt_*.txt` templates.

### Run an experiment matrix

```powershell
python -m bargaining_platform.cli experiment `
  --config configs/experiment_baseline.json `
  --db-path results/baseline.db
```

An experiment config contains `repetitions`, `scenario_path`, and a `variations`
list. Each variation receives a stable condition ID and each repetition receives
its own run ID. Set `seller_model` and `buyer_model` at the top level or on
each variation, or pass the equivalent `--seller-model` and `--buyer-model` CLI
options. Model selections are part of the condition identity. Optional
`generation_params` (`temperature`, `max_tokens`, `enable_thinking`) may also be
set at the top level, per variation, or via CLI flags; when specified, they are
included in the `condition_id` (and omitted when unset to preserve backward
compatibility).

### Compare baseline and treatment

```powershell
python -m bargaining_platform.cli compare `
  --config-a configs/ablation_no_bundle.json `
  --config-b configs/ablation_with_bundle.json `
  --db-path results/ablation.db
```

The comparison prints agreement rate, mean joint utility, GFT, and bundle frequency. Each config must contain exactly one variation.

### Calculate metrics

For every condition:

```powershell
python -m bargaining_platform.cli metrics --all --db-path results/baseline.db
```

For one condition:

```powershell
python -m bargaining_platform.cli metrics --condition-id CONDITION_ID --db-path results/baseline.db
```

For one run:

```powershell
python -m bargaining_platform.cli metrics --run-id RUN_ID --db-path results/runs.db
```

Metrics are calculated from persisted structured runs and events. They include agreement and no-deal rates, role and joint utility, rounds, hard-constraint compliance, concessions, bundle frequency and composition, per-unit discounts, retries, GFT, normalized price bias, and individual rationality.

### Generate a failure report

```powershell
python -m bargaining_platform.cli failures --run-id RUN_ID --db-path results/runs.db
```

The report links parser, hard-constraint, bundle, walk-away, and timeout failures to their event, actor, round, and attempted action.

### Generate figures and tables

Reports are not written automatically when a run or an experiment finishes.
Generate them manually after the runs are persisted:

```powershell
python -m bargaining_platform.cli report `
  --db-path results/runs.db `
  --out results/report `
  --config configs/experiment_baseline.json
```

Options: `--config` may be repeated; `--group-by auto|condition|scenario_model`
selects how runs are grouped; `--condition-id` may be repeated to restrict the
report; `--no-figures` writes tables only. The command writes one Chinese
Markdown report plus CSV tables and PNG figures into the `--out` directory.
That output is local only and is not tracked by Git. Re-running into the same
directory overwrites files with the same name but leaves behind figures the
new data no longer produces, so prefer a fresh `--out` directory per
experiment.

Grouping labels are derived rather than configured. A condition ID found in a
`--config` variation is reverse-mapped to its label (for example
`experiment_baseline#2 private_profiles.buyer.budget=500`); runs without a
condition ID fall back to a label inferred from the scenario differences
(only the fields that actually differ between runs) plus the model pair, and
finally to `legacy:<scenario_id>`. Runs that a config declares but the database
does not contain are reported as `not_run`, and runs the config does not cover as
`orphan`, so unexecuted conditions are never scored as failures.

Experiment factors are discovered by recursively diffing every persisted
`scenario_json`, collecting the seller/buyer model and prompt template
versions, and extracting varying `generation_params` (`temperature`,
`max_tokens`, `enable_thinking`). Each comparable factor (at least two values,
every value backed by runs) automatically gets a response figure; single-valued
or structural fields
such as the catalog are listed in `factor_matrix.csv` without a figure. Adding a
scenario, a variation field, or a prompt template therefore requires no code
changes. Scenario feasibility (the maximum joint surplus enumerated under
inventory, quantity, and budget limits versus the sum of reservation utilities)
is derived from the scenario snapshot itself.

Groups with fewer than 10 runs or a Wilson interval wider than 0.3 are marked
`sample_too_small` / `interval_too_wide` in `data_sufficiency.csv`; treat those
numbers as directional only.

### Replay a run

Replay uses the saved scenario and action log without calling an LLM:

```powershell
python -m bargaining_platform.cli replay --run-id RUN_ID --db-path results/runs.db
```

The command reports success or returns an error when the persisted run diverges from deterministic engine behavior.

### Export events as JSONL

```powershell
python -m bargaining_platform.cli export `
  --run-id RUN_ID `
  --output results/RUN_ID.jsonl `
  --db-path results/runs.db
```

Each event is written on one line. Decimal monetary values are serialized as strings so exact precision and typed conditions survive export.

## Scenario essentials

`scenarios/shop_bundle.json` demonstrates products A and B, seller stock and unit costs, buyer values and budget, legal quantity limits, reservation utilities, and a capped `discount_if_item_in_bundle` condition. The engine accepts `PROPOSE`, `COUNTER`, `ACCEPT`, and `WALK_AWAY`; acceptance commits the complete current proposal atomically.

Private profiles are isolated by role. The seller's costs never enter the buyer view, and the buyer's values and budget never enter the seller view. Agent output is checked against the action schema, including a required `decision_summary` on proposals. Invalid output is logged and returned to the same agent for correction; five consecutive invalid outputs end the conversation, and valid output resets the retry count. Proposal prices may fall outside private constraints; those constraints are checked when a proposal is accepted, and a failed acceptance ends the negotiation as `NO_DEAL`.

Event records include the current round number and are ordered by `event_id`; timestamps are not recorded. A round is one valid response from each role; invalid output and acceptance do not advance the round.

LLM runs store each generation in the SQLite `prompts` table, keyed by run and event. `prompt` contains only messages added since that agent's previous generation (including its initial instructions on the first generation), alongside the action schema and raw model output.

## Tests

```powershell
pytest -q
```

The suite covers schema validation, state transitions, bundle discounts, hard constraints, privacy, utility and reservation checks, event storage, replay, LLM adapter behavior, experiments, metrics, failure analysis, and CLI routing.

On Windows, if pytest cannot clean its default temporary directory, use a workspace-local directory:

```powershell
$env:TEMP = "$PWD\.tmp"
$env:TMP = "$PWD\.tmp"
New-Item -ItemType Directory -Force $env:TEMP | Out-Null
pytest -q
```

## Package layout

- `bargaining_platform/cli.py` — explicit local CLI commands.
- `bargaining_platform/runner.py` — role-scoped model loop and persistence.
- `bargaining_platform/engine.py` — authoritative state machine.
- `bargaining_platform/models.py` — typed scenario, action, proposal, and outcome models.
- `bargaining_platform/validator.py` — structural, hard-constraint, and bundle validation.
- `bargaining_platform/prompt_builder.py` — private views and external prompt templates.
- `bargaining_platform/storage.py` — event logging, SQLite, JSONL, and replay.
- `bargaining_platform/experiments.py` — repeated runs and config comparison.
- `bargaining_platform/metrics.py` — aggregate and per-run metrics with failure reports.
- `bargaining_platform/context.py` — experiment context: config condition mapping, scenario profiles, factor discovery, prompt variants.
- `bargaining_platform/reporting.py` — dataset assembly, CSV tables, and the Chinese Markdown report.
- `bargaining_platform/figures.py` — availability-driven matplotlib figure registry.

The negotiation viewer is available at `http://127.0.0.1:8000/` while the backend server is running.

## Backend API

Install the development dependencies, then start the API with:

```powershell
uvicorn bargaining_platform.api:app --reload
```

Start an LLM run and inspect it:

```powershell
curl.exe -X POST http://127.0.0.1:8000/runs `
  -H "Content-Type: application/json" `
  -d '{"scenario_id":"scenarios/shop_bundle.json"}'
curl.exe http://127.0.0.1:8000/runs/RUN_ID/status
curl.exe http://127.0.0.1:8000/runs/RUN_ID/view `
  -H "Authorization: Bearer $env:BUYER_API_SECRET"
curl.exe http://127.0.0.1:8000/runs/RUN_ID/events
```

`POST /runs` returns `202 Accepted` with a run ID immediately and accepts optional
`temperature`, `max_tokens`, and `enable_thinking` fields. The viewer polls
status and public events every second while the run is active, and `/runs/{run_id}/status`
exposes the run's non-sensitive `generation_params` summary for the sidebar. Live
progress is kept in one API worker's memory; completed runs are read from SQLite.

Set `BARGAINING_DB_PATH` to use a different SQLite file. Agent-to-agent privacy
isolation is strictly enforced in `make_private_view` and `runner.py`, and
role-scoped `/view` requests require `BUYER_API_SECRET` and `SELLER_API_SECRET`
(requests are rejected when either secret is missing or both secrets are
identical). The unauthenticated `/status` endpoint omits raw role utilities
(`buyer_utility`, `seller_utility`, `joint_utility`, `gft`, `npb`) while exposing
normalized analysis ratios (`buyer_surplus_share`, `price_to_value_ratio`,
`trade_efficiency`) for the local researcher viewer. The web viewer (`/`,
`/status`, `/summaries`) is an operator-facing local inspection tool intended for
`127.0.0.1` only, not for untrusted opponents. Full utility metrics remain
available through the local CLI and persisted run records.

### Public conversation example

The viewer renders structured public events returned by `/runs/{run_id}/events`.
For a seller proposal followed by a buyer acceptance, the conversation appears as:

```text
Platform: Please make the opening proposal.
Seller · PROPOSE
  A: 2 box at 100 per box (effective 90 per unit)
  B: 1 piece at 50 per piece
  Bundle condition: A receives 10 off per unit when B quantity is at least 1.
Platform: The seller submitted a proposal. Buyer is reviewing it.
Platform: Please review the seller's proposal and choose COUNTER, ACCEPT, or WALK_AWAY.
Buyer · ACCEPT
  Buyer accepted the current proposal.
Platform: The proposal was accepted.
```

The public conversation includes only action, proposal, and sanitized platform
message fields. Private profiles, role background prompts, raw model output,
proposal IDs, and provider details are not rendered in the transcript; the local
viewer optionally displays per-turn `decision_summary` notes on hover via
`/runs/{run_id}/summaries` for researcher inspection.
