# Research workspace (`research/`)

This directory holds the multi-goods LLM bargaining experiments built around two research tracks: feasibility-aware two-term efficiency decomposition (G2) and contract-level payoff equivalence and description invariance (G3). All scripts, scenarios, prompt templates, SQLite databases, and reports stay inside `research/` and import `bargaining_platform/` without modifying it.

## Directory layout

```text
research/
├── exp_framework/           # Experiment framework
│   ├── oracle.py            # Exact Fraction feasibility enumeration, efficiency decomposition, constrained NBS, identity checks
│   ├── scenarios.py         # Loader and validator for the six base scenarios
│   ├── views.py             # Three information views (asymmetric, semi_symmetric, symmetric) with public rules injected
│   ├── runner_ext.py        # Extended runner with custom views, net_bundle no-condition guard, and metadata logging
│   ├── baselines.py         # Deterministic script baselines (BundleAwareConcederAdapter, SingleItemConcederAdapter)
│   ├── health_check.py      # Pre-flight JSON probe for LLM providers
│   ├── batch_runner.py      # Checkpoint/resume batch runner with full replay_run verification
│   └── analysis.py          # Statistical tests (Wilson/Bootstrap CI, Fisher/MWU/KW/Holm) and report generator
├── scenarios/               # Six base scenario JSON files ({wide_zopa, impasse, trap} x {multi, single})
├── prompts/                 # Symmetric English prompt templates (matched word count and structure)
├── configs/                 # Experiment matrix configs (stage0_baselines.json, stage1_pilot.json)
├── tests/                   # Pytest unit tests and 54-cell baseline integration tests
├── runs/                    # SQLite run databases (such as stage0_baselines.db)
├── reports/                 # Generated CSV tables and English Markdown reports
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

Probe the provider and run Stage 1 (the `deepseek-chat` pilot across 8 core cells):

```powershell
python -m research.exp_framework.health_check --models deepseek-chat
python -m research.exp_framework.batch_runner --config research/configs/stage1_pilot.json
python -m research.exp_framework.analysis --db-path research/runs/stage1_pilot.db --out research/reports/stage1_pilot
```

## Stage 0 verification summary

- Replay and identity audit: `108 / 108` runs passed `replay_run` with zero divergences, and `max |NPB - (0.5 - buyer_share)| = 0.00e+00`.
- Feasible subset vs. R0 isolation: `bundle_aware_conceder` reached a `1.000` deal rate across the 48 feasible cells (bundling in `wide_zopa` and `impasse` multi-item cells, matching payoffs across `cond_discount` and `net_bundle`, and zero trap entries in `trap`) and `0.000` across the 6 R0 infeasible cells. `single_item_conceder` reached `0.000` across all 18 `impasse` cells and `1.000` in `wide_zopa` and `trap` (`GFT = 300`).
- Full report: [report.md](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/reports/stage0_baselines/report.md).
