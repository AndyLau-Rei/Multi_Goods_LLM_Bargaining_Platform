"""Command-line interface for running and inspecting negotiations."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .experiments import ExperimentRunner, compare_experiment_configs
from .metrics import calculate_metrics, format_failure_report, generate_failure_report
from .provider_factory import create_role_adapters, normalize_generation_params, resolve_models
from .reporting import generate_report
from .runner import run_llm_negotiation
from .scenario import load_scenario
from .storage import Event, export_run_to_jsonl, load_run_from_sqlite, replay_run


def _add_generation_param_args(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument(
        "--temperature", type=float, default=None,
        help="Shared sampling temperature (0.0-2.0).",
    )
    subparser.add_argument(
        "--max-tokens", type=int, default=None,
        help="Shared max output tokens (1-32768).",
    )
    thinking = subparser.add_mutually_exclusive_group()
    thinking.add_argument(
        "--enable-thinking", dest="enable_thinking", action="store_true", default=None,
        help="Enable thinking mode on supported models.",
    )
    thinking.add_argument(
        "--disable-thinking", dest="enable_thinking", action="store_false",
        default=argparse.SUPPRESS,
        help="Disable thinking mode on supported models.",
    )


def _generation_params_from_args(args: argparse.Namespace) -> dict:
    raw = {
        "temperature": getattr(args, "temperature", None),
        "max_tokens": getattr(args, "max_tokens", None),
        "enable_thinking": getattr(args, "enable_thinking", None),
    }
    return normalize_generation_params(raw)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m bargaining_platform.cli",
        description="Run deterministic bargaining negotiations and inspect their results.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="Run one negotiation from a scenario.")
    run.add_argument("--scenario", required=True, help="Path to the scenario JSON file.")
    run.add_argument("--seller-prompt", help="Optional seller prompt template path.")
    run.add_argument("--buyer-prompt", help="Optional buyer prompt template path.")
    run.add_argument("--seller-model", help="Seller model whitelist alias (LLM mode).")
    run.add_argument("--buyer-model", help="Buyer model whitelist alias (LLM mode).")
    run.add_argument(
        "--db-path", default=None,
        help="SQLite output path (default: results/runs.db).",
    )
    _add_generation_param_args(run)

    check = commands.add_parser(
        "check-scenario", help="Validate a scenario JSON file without running a negotiation."
    )
    check.add_argument("--scenario", required=True, help="Path to the scenario JSON file.")

    experiment = commands.add_parser("experiment", help="Run a batch experiment configuration.")
    experiment.add_argument("--config", required=True, help="Experiment configuration JSON path.")
    experiment.add_argument("--db-path", default=None, help="SQLite output path.")
    experiment.add_argument("--seller-prompt", help="Optional seller prompt template path.")
    experiment.add_argument("--buyer-prompt", help="Optional buyer prompt template path.")
    experiment.add_argument("--seller-model", help="Seller model whitelist alias for LLM runs.")
    experiment.add_argument("--buyer-model", help="Buyer model whitelist alias for LLM runs.")
    _add_generation_param_args(experiment)

    compare = commands.add_parser(
        "compare", help="Run and compare two single-condition experiments."
    )
    compare.add_argument(
        "--config-a", required=True,
        help="Baseline experiment configuration JSON path.",
    )
    compare.add_argument(
        "--config-b", required=True,
        help="Treatment experiment configuration JSON path.",
    )
    compare.add_argument("--db-path", default=None, help="SQLite output path.")

    metrics = commands.add_parser("metrics", help="Calculate metrics from persisted runs.")
    selection = metrics.add_mutually_exclusive_group(required=True)
    selection.add_argument("--run-id", help="Calculate metrics for one persisted run.")
    selection.add_argument("--condition-id", help="Calculate metrics for one experiment condition.")
    selection.add_argument(
        "--all", action="store_true",
        help="Calculate metrics for every condition.",
    )
    metrics.add_argument(
        "--db-path", default=None,
        help="SQLite input path (default: results/runs.db).",
    )

    failures = commands.add_parser(
        "failures", help="Generate a structured failure report for one run."
    )
    failures.add_argument("--run-id", required=True, help="Persisted run ID.")
    failures.add_argument("--db-path", default=None, help="SQLite input path.")

    replay = commands.add_parser("replay", help="Replay one persisted run without an LLM.")
    replay.add_argument("--run-id", required=True, help="Persisted run ID.")
    replay.add_argument("--db-path", default=None, help="SQLite input path.")

    export = commands.add_parser("export", help="Export one run's event log as JSONL.")
    export.add_argument("--run-id", required=True, help="Persisted run ID.")
    export.add_argument("--output", required=True, help="Destination JSONL file.")
    export.add_argument("--db-path", default=None, help="SQLite input path.")

    report = commands.add_parser(
        "report", help="Generate tables, figures, and a Markdown analysis report."
    )
    report.add_argument("--db-path", default=None, help="SQLite input path.")
    report.add_argument(
        "--out", default="results/report", help="Output directory (default: results/report)."
    )
    report.add_argument(
        "--config", action="append", default=[],
        help="Experiment config JSON used to label conditions (repeatable).",
    )
    report.add_argument(
        "--group-by", choices=("auto", "condition", "scenario_model"), default="auto",
        help="How runs are grouped in tables and figures.",
    )
    report.add_argument(
        "--condition-id", action="append", default=None,
        help="Restrict the report to one condition ID (repeatable).",
    )
    report.add_argument(
        "--no-figures", action="store_true", help="Skip PNG figure rendering."
    )

    return parser


def _run(args: argparse.Namespace) -> int:
    scenario = load_scenario(args.scenario)
    generation_params = _generation_params_from_args(args)
    models, registry_version = resolve_models(args.seller_model, args.buyer_model)
    if generation_params:
        adapters, model_config = create_role_adapters(
            models, registry_version, generation_params=generation_params
        )
    else:
        adapters, model_config = create_role_adapters(models, registry_version)
    engine = run_llm_negotiation(
        scenario,
        adapters,
        db_path=args.db_path or "results/runs.db",
        seller_prompt_path=args.seller_prompt,
        buyer_prompt_path=args.buyer_prompt,
        model_config=model_config,
    )
    print(f"Completed negotiation: {engine.state.outcome.status} (run_id: {engine.run_id})")
    return 0


def _events_from_run(run: dict) -> tuple[Event, ...]:
    return tuple(
        Event(**{key: value for key, value in event.items() if key != "run_id"})
        for event in run["events"]
    )


def main(argv: list[str] | None = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    # Keep the pre-T-701 ``--scenario ...`` form working for existing scripts.
    if raw_args and raw_args[0].startswith("-") and "--scenario" in raw_args:
        raw_args.insert(0, "run")
    args = _parser().parse_args(raw_args)
    database = getattr(args, "db_path", None) or "results/runs.db"
    try:
        if args.command == "run":
            return _run(args)
        if args.command == "check-scenario":
            scenario = load_scenario(args.scenario)
            print(
                f"Scenario is valid: {scenario['scenario_id']} "
                f"({len(scenario['catalog'])} catalog items)"
            )
            return 0
        if args.command == "experiment":
            generation_params = _generation_params_from_args(args)
            runner_kwargs = {
                "db_path": database,
                "seller_prompt_path": args.seller_prompt,
                "buyer_prompt_path": args.buyer_prompt,
                "seller_model": args.seller_model,
                "buyer_model": args.buyer_model,
            }
            if generation_params:
                runner_kwargs["generation_params"] = generation_params
            runner = ExperimentRunner(args.config, **runner_kwargs)
            results = runner.run()
            print(f"Completed {len(results)} experiment runs")
            return 0
        if args.command == "compare":
            print(compare_experiment_configs(args.config_a, args.config_b, db_path=database))
            return 0
        if args.command == "metrics":
            output = calculate_metrics(
                database,
                condition_id=args.condition_id,
                run_id=args.run_id,
            )
            print(json.dumps(output, indent=2, sort_keys=True))
            return 0
        if args.command == "failures":
            print(format_failure_report(generate_failure_report(args.run_id, database)))
            return 0
        if args.command == "replay":
            state = replay_run(args.run_id, database)
            status = state.outcome.status if state.outcome else "IN_PROGRESS"
            print(f"Replay successful: {args.run_id} ({status})")
            return 0
        if args.command == "export":
            run = load_run_from_sqlite(args.run_id, database)
            export_run_to_jsonl(args.run_id, _events_from_run(run), Path(args.output))
            print(f"Exported {len(run['events'])} events to {args.output}")
            return 0
        if args.command == "report":
            result = generate_report(
                database,
                args.out,
                config_paths=args.config,
                condition_ids=args.condition_id,
                group_by=args.group_by,
                render_figures=not args.no_figures,
            )
            print(f"Report written to {result['report']}")
            print(
                f"Groups: {len(result['groups'])}; tables: {len(result['tables'])}; "
                f"figures: {len(result['figures'])}"
            )
            for entry in result["skipped_figures"]:
                print(f"Skipped figure {entry['id']}: {entry['reason']}")
            if result["factors"]:
                print("Factors: " + ", ".join(result["factors"]))
            return 0
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
