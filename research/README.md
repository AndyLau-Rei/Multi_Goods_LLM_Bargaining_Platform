# Research workspace (`research/`)

This directory holds the multi-goods LLM bargaining experiments built around two research tracks: feasibility-aware two-term efficiency decomposition (G2) and contract-level payoff equivalence and description invariance (G3). All experiment scripts, scenarios, prompt templates, SQLite databases, and reports stay inside `research/` and build on `bargaining_platform/`.

## Directory layout

```text
research/
├── exp_framework/           # Experiment framework
│   ├── oracle.py            # Exact Fraction feasibility enumeration, efficiency decomposition, constrained NBS, identity checks
│   ├── scenarios.py         # Loader and validator for the six base scenarios
│   ├── views.py             # Three information views (asymmetric, semi_symmetric, symmetric) with public rules injected
│   ├── runner_ext.py        # Extended runner with custom views, net_bundle no-condition guard, metadata & reasoning_tokens logging
│   ├── baselines.py         # Deterministic script baselines (BundleAwareConcederAdapter, SingleItemConcederAdapter)
│   ├── provider_key_resolver.py # Provider env-var key resolution and shared generation_params forwarding
│   ├── health_check.py      # Pre-flight JSON probe for LLM providers (with matching generation_params)
│   ├── batch_runner.py      # Checkpoint/resume batch runner with generation_params isolation and full replay_run verification
│   ├── analysis.py          # Statistical tests (Wilson/Bootstrap CI, Fisher/MWU/KW/Holm) and report generator
│   ├── diagnostics.py       # Micro-behavioral and failed-ACCEPT diagnostics with authoritative price recomputation
│   └── stage2_hypothesis_report.py # Stage 2 hypothesis tests and report generation
├── scenarios/               # Six base scenario JSON files ({wide_zopa, impasse, trap} x {multi, single})
├── prompts/                 # Symmetric English prompt templates (matched word count and structure)
├── configs/                 # Experiment matrix configs (stage0_baselines.json, stage1_pilot.json, stage2_*.json, stage2_freeze_manifest.json)
├── tests/                   # Pytest unit tests, 54-cell baseline tests, and freeze manifest checks
├── runs/                    # SQLite run databases (stage0_baselines.db, stage1_pilot.db, stage2_main_v2.db, stage2_crossplay_v2.db)
├── reports/                 # Generated CSV tables, diagnostics, Go/No-Go review, and reports
└── reference/               # Study plan (execution_plan.md), literature review, and theory notes
```

## Common commands

Run all unit tests and 54-cell baseline integration tests:

```powershell
pytest research/tests -q
```

Run Stage 0 (108 deterministic baseline runs, zero API cost) and generate its verification report:

```powershell
python -m research.exp_framework.batch_runner --config research/configs/stage0_baselines.json
python -m research.exp_framework.analysis --db-path research/runs/stage0_baselines.db --out research/reports/stage0_verification
```

Probe the provider, run Stage 1 (the `deepseek-chat` pilot across 8 core cells), and run diagnostics:

```powershell
python -m research.exp_framework.health_check --models deepseek-chat
python -m research.exp_framework.batch_runner --config research/configs/stage1_pilot.json
python -m research.exp_framework.analysis --db-path research/runs/stage1_pilot.db --out research/reports/stage1_pilot
python -m research.exp_framework.diagnostics --db-path research/runs/stage1_pilot.db --out research/reports/stage1_pilot
```

Probe Stage 2 providers and run the Stage 2 batch with frozen hyperparameters (`temperature=0.7`, `max_tokens=1024`, `enable_thinking=false`):

```powershell
python -m research.exp_framework.health_check --models gpt-5.4-nano claude-haiku-5-5 Qwen3.8-flash deepseek-flash --temperature 0.7 --max-tokens 1024 --disable-thinking --out research/reports/stage2_preflight
python -m research.exp_framework.batch_runner --config research/configs/stage2_full_54.json --max-workers 4
```

## Stage 0 verification summary

- Replay and identity audit: `108 / 108` runs passed `replay_run` with zero divergences, and `max |NPB - (0.5 - buyer_share)| = 0.00e+00`.
- Feasible subset vs. R0 isolation: `bundle_aware_conceder` reached a `1.000` deal rate across the 48 feasible cells (bundling in `wide_zopa` and `impasse` multi-item cells, matching payoffs across `cond_discount` and `net_bundle`, and zero trap entries in `trap`) and `0.000` across the 6 R0 infeasible cells. `single_item_conceder` reached `0.000` across all 18 `impasse` cells and `1.000` in `wide_zopa` and `trap` (`GFT = 300`).
- Full report: report.md.

## Stage 1 pilot summary (Milestone 2)

- Pilot audit: `80 / 80` `deepseek-chat` runs across 8 core cells (`max_rounds = 8`, `N = 10` per cell) finished with `0` `ERROR` runs, `0` `INVALID_ACTION` runs, `80 / 80` `replay_run` passes, and `max |NPB - (0.5 - buyer_share)| = 0.00e+00`. Prompt updates asking models to omit `effective_prices` eliminated stale-price retries (`0` of `2` `INVALID_PRICE` events) while keeping `cond_discount` and `net_bundle` word counts within `0.33%` (`298` vs. `299` words for both roles).
- Outcomes and micro-diagnostics: `15 / 80` runs reached `AGREEMENT` (mean `GFT = 349.3`, `bundle_frequency = 0.933`), `20` hit `MAX_ROUNDS`, `9` ended in `WALK_AWAY`, and `36` ended when an `ACCEPT` failed hard-constraint checks. Deep diagnostics in diagnostics.py found that sellers opened at max catalog quantity `(5,5)` in `wide_zopa` and `trap` (infeasible under budget `500`), proposals kept item `B` in `trap` (`91.2%` to `100.0%`), and budget truncation on `(3,5)` pushed raw mean `NPB` to `-0.1744` even though the mean normalized position inside the feasible payment interval (`tau`) was `0.3964`.
- Go/No-Go decision and asset freeze: `impasse` under `symmetric` information reached `3 / 10` (`30%`) deals in `cond_discount` and `2 / 10` (`20%`) in `net_bundle` (all bundled), passing Gate 0 and triggering Branch A. Prompts, scenarios, and Stage 2 configs (stage2_full_54.json for `3,240` runs and stage2_crossplay.json for `720` runs) are locked by SHA-256 in stage2_freeze_manifest.json, with `28` tests passing.
- Reports: stage1_pilot/report.md, diagnostics_report.md, and go_no_go_review.md.

## Stage 2 frozen configuration (stage2-v7)

- Target models: `gpt-5.4-nano`, `claude-haiku-5-5`, `Qwen3.8-flash`, `deepseek-flash`.
- `stage2_full_54.json` (`216` cells × `20` reps = `4,320` runs -> `research/runs/stage2_main_v2.db`) and `stage2_crossplay.json` (`72` cells across 12 directed pairs × `20` reps = `1,440` runs -> `research/runs/stage2_crossplay_v2.db`) lock shared hyperparameters `temperature=0.7`, `max_tokens=1024`, `enable_thinking=false` (SHA-256 locked in `stage2_freeze_manifest.json` `stage2-v7`).
- `batch_runner.py` includes non-empty `generation_params` in `cell_condition_id` for resume isolation, probes models with matching `generation_params`, and `runner_ext.py` logs `reasoning_tokens` in event metadata.
- All `39` tests in `research/tests/` pass after the roster and hyperparameter update.

## Stage 2A self-play completion summary (Milestone 3)

- Full matrix coverage: `4,320 / 4,320` slots across `216` cells (`4` models × `54` cells × `20` reps) have valid runs in `research/runs/stage2_main_v2.db` (`4,351` total rows including `31` isolated `ERROR` rows from initial attempts).
- Audit seals: `4,320 / 4,320` valid runs passed `replay_run` (0 divergences), `max |NPB - (0.5 - buyer_share)| = 0.00e+00`, `0 / 480` agreements in the `R0` infeasible group (`impasse x single_only`), and `0` non-zero `reasoning_tokens` across all `64,046` `ACTION_ATTEMPT` events.
- Feasible-subset deal rates (`N = 960` per model): `Qwen3.8-flash` `0.568` (mean GFT `319.7`), `claude-haiku-5-5` `0.440` (`306.2`), `deepseek-flash` `0.369` (`317.9`), `gpt-5.4-nano` `0.085` (`313.7`).
- Full English reports and CSV tables: `research/reports/stage2_selfplay_full/` (`report.md`, `diagnostics_report.md`, `stage2_selfplay_hypothesis_report.md`).

## Milestone 4 next step (Stage 2B cross-provider play)

```powershell
python -m research.exp_framework.batch_runner --config research/configs/stage2_crossplay.json --max-workers 4 --rate-limit-delay 0.2 --max-consecutive-errors 15
```
