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
│   ├── stage2_hypothesis_report.py # Stage 2A hypothesis tests and report generation
│   ├── stage2_crossplay_report.py  # Stage 2B H-CrossProvider 4x4 Type II ANOVA and cross-play reporting
│   ├── stage2_final_report.py      # Milestone 4 final synthesis (consolidated tables, figures, manuscript draft)
│   ├── stage2_reasoning_report.py  # Patch 2 reasoning-mode ablation & frontier comparison report
│   └── export_latex.py             # Patch 4 LaTeX booktabs table & metrics_macros.tex exporter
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

## Stage 2B cross-provider play completion summary (Milestone 4)

- Full matrix coverage: `1,440 / 1,440` slots across `72` cells (`12` directed pairs × `6` core cells × `20` reps) have valid runs in `research/runs/stage2_crossplay_v2.db` (`1,447` total rows including `7` isolated `ERROR` rows).
- Audit seals: `1,440 / 1,440` valid runs passed `replay_run` (0 divergences), `max |NPB - (0.5 - buyer_share)| = 0.00e+00`, `0` `net_bundle` condition interceptions, and `0` non-zero `reasoning_tokens` across all `17,607` `ACTION_ATTEMPT` events.
- `H-CrossProvider` highlights (`1,920` aligned `4×4` runs = `1,440` cross-play + `480` matched self-play; `446` agreements):
  - Two-way Type II ANOVA (`Seller × Buyer`) shows `buyer_model` dominates `deal_indicator` (`F(3, 1904) = 72.407`, `p = 2.41e-44`, `partial_eta_sq = 0.1024`) and `buyer_share` / `NPB` (`F(3, 430) = 9.925`, `p = 2.44e-06`), while both `seller_model` (`F(3, 430) = 11.828`, `p = 1.86e-07`) and `buyer_model` (`F(3, 430) = 16.086`, `p = 6.29e-10`) significantly shift feasible-interval position `tau`.
  - Role asymmetry: `gpt-5.4-nano` has a `0.050` cross-play deal rate as Buyer (`18 / 360`, `224` fatal `ACCEPT`s, `195` `BUDGET_EXCEEDED`) vs. `0.156` as Seller (`56 / 360`); `claude-haiku-5-5` reaches `0.419` as Buyer (`151 / 360`) vs. `0.228` as Seller (`82 / 360`).
- Reports and CSVs: `research/reports/stage2_crossplay/` (`report.md`, `diagnostics_report.md`, `stage2_crossplay_hypothesis_report.md`), generated via:

```powershell
python -m research.exp_framework.stage2_crossplay_report --crossplay-db research/runs/stage2_crossplay_v2.db --selfplay-db research/runs/stage2_main_v2.db --out research/reports/stage2_crossplay
```

## Milestone 4 final synthesis summary

- Study-wide audit seal (`Stage 0 + Stage 1 + Stage 2A + Stage 2B`): `5,986` total runs (`5,948` valid runs, `38` isolated `ERROR` runs), `5,948 / 5,948` `replay_run` passes (`0` divergences), `0 / 492` `R0` infeasible agreements, and `max |NPB - (0.5 - buyer_share)| = 0.00e+00`.
- Consolidated deliverables in `research/reports/stage2_final/`: `final_synthesis_report.md`, `manuscript_results_draft.md`, `master_audit_summary.csv`, `hypothesis_verdict_matrix.csv`, `table1_stage0_vs_stage2a_leaderboard.csv` through `table5b_crossplay_role_attribution.csv` (and optional 300-DPI `figures/` when `matplotlib` is installed), generated via:

```powershell
python -m research.exp_framework.stage2_final_report --out research/reports/stage2_final
python -m research.exp_framework.export_latex --out research/reports/stage2_final/latex
```

## Reasoning-mode diagnostic slice summary (Patch 2)

- Full coverage (`160 / 160` valid slots in `research/runs/stage2_reasoning_slice.db`; `160 / 160` `replay_run` passes; `max |NPB - (0.5 - buyer_share)| = 0.0`): `Qwen3.8-flash` (`enable_thinking=true`, `max_tokens=4096`) jumped from `0.425` to `0.800` deal rate (`p = 2.46e-08`) with `0.000` failed `ACCEPT`s (`p = 9.37e-09`) and `1.000` `impasse` deal rate, while `M2` (`cond_discount` `0.700` vs. `net_bundle` `0.900`, `p = 0.0482`) and `M1` (`p = 4.90e-07`) persisted. `kimi-k2.6` reached `0.212` (`0.487` failed `ACCEPT`, `reasoning_tokens=1` per turn). Reports: `research/reports/stage2_reasoning/` and `research/reports/stage2_final/latex/`.
