"""Tests for experiment-context recovery from configs, scenarios, and prompts."""

import json

from bargaining_platform.context import (
    RunContext,
    discover_factors,
    load_context,
    load_experiment_configs,
    prompt_variants,
    scenario_profile,
)
from bargaining_platform.engine import NegotiationEngine
from bargaining_platform.experiments import condition_id_for
from bargaining_platform.models import Action, Proposal, Term
from bargaining_platform.provider_factory import resolve_models
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import save_run_to_sqlite


def _scenario(budget=500, discount=None, zero_reservations=True):
    scenario = load_scenario("scenarios/shop_bundle.json")
    if zero_reservations:
        scenario["private_profiles"]["seller"]["reservation_utility"] = 0
        scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["budget"] = budget
    if discount is not None:
        scenario["bundle_rules"]["max_discount_per_unit"] = discount
    return scenario


def _proposal() -> Proposal:
    return Proposal(
        "offer",
        [Term("purchase", "A", 1, 100, unit="piece")],
        [],
        "",
        {"A": 100},
    )


def _save_agreement(db_path, run_id, scenario, condition_id=None):
    proposal = _proposal()
    engine = NegotiationEngine(scenario)
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("ACCEPT", proposal.proposal_id))
    save_run_to_sqlite(
        run_id,
        scenario,
        engine.state.outcome,
        engine.event_logger.events,
        db_path,
        condition_id=condition_id,
    )


def _run(run_id, scenario, seller="seller-model", buyer="buyer-model", status="AGREEMENT"):
    return RunContext(
        run_id=run_id,
        condition_id=None,
        scenario_id=scenario["scenario_id"],
        scenario=scenario,
        model_config={},
        outcome_status=status,
        seller_model=seller,
        buyer_model=buyer,
    )


def _config_path(tmp_path, variations):
    config = {
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "variations": variations,
    }
    path = tmp_path / "experiment_test.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    return path


def test_config_variations_reverse_map_to_runner_condition_ids(tmp_path):
    path = _config_path(
        tmp_path,
        [
            {"private_profiles": {"buyer": {"budget": 450}}},
            {"private_profiles": {"buyer": {"budget": 500}}},
        ],
    )
    condition_map = load_experiment_configs([path])
    assert len(condition_map) == 2

    # Reproduce what ExperimentRunner hashes: resolved model aliases are part of
    # the condition identity, and the namespace defaults to the config stem.
    models, _ = resolve_models(None, None)
    variation = {"private_profiles": {"buyer": {"budget": 450}}}
    variation["seller_model"] = models["seller"]["alias"]
    variation["buyer_model"] = models["buyer"]["alias"]
    expected = condition_id_for(variation, "experiment_test")

    assert expected in condition_map
    info = condition_map[expected]
    assert info.index == 1
    assert "budget=450" in info.label
    assert info.config == str(path)


def test_coverage_distinguishes_unrun_orphan_and_unassigned(tmp_path):
    path = _config_path(
        tmp_path,
        [
            {"private_profiles": {"buyer": {"budget": 450}}},
            {"private_profiles": {"buyer": {"budget": 500}}},
        ],
    )
    condition_map = load_experiment_configs([path])
    configured = sorted(condition_map)
    db_path = tmp_path / "runs.db"
    _save_agreement(db_path, "run-configured", _scenario(500), condition_id=configured[1])
    _save_agreement(db_path, "run-orphan", _scenario(500), condition_id="condition-deadbeefdeadbeef")
    _save_agreement(db_path, "run-unassigned", _scenario(500))

    context = load_context(db_path, [path])
    statuses = {row["condition_id"]: row["status"] for row in context.coverage}
    assert statuses[configured[0]] == "not_run"
    assert statuses[configured[1]] == "run"
    assert statuses["condition-deadbeefdeadbeef"] == "orphan"
    assert statuses[""] == "unassigned"


def test_discover_factors_finds_budget_and_bundle_overrides():
    runs = [
        _run("r1", _scenario(450, 0)),
        _run("r2", _scenario(450, 0)),
        _run("r3", _scenario(500, 20)),
        _run("r4", _scenario(500, 20)),
    ]
    factors = {factor.path: factor for factor in discover_factors(runs)}

    budget = factors["private_profiles.buyer.budget"]
    assert budget.values == ["450", "500"]
    assert budget.run_ids_by_value["450"] == ["r1", "r2"]
    assert budget.run_ids_by_value["500"] == ["r3", "r4"]
    assert budget.numeric_values == [450.0, 500.0]
    assert budget.comparable is True

    bundle = factors["bundle_rules.max_discount_per_unit"]
    assert bundle.values == ["0", "20"]
    assert bundle.run_ids_by_value["20"] == ["r3", "r4"]

    # Fields that never differ between runs are not reported as factors.
    assert "catalog" not in factors
    assert "max_rounds" not in factors


def test_discover_factors_marks_structural_fields_as_not_comparable():
    base = _scenario(500, 0)
    wider = _scenario(500, 0)
    wider["catalog"][0]["seller_stock"] = 10
    factors = {factor.path: factor for factor in discover_factors([_run("r1", base), _run("r2", wider)])}

    catalog = factors["catalog"]
    assert catalog.structural is True
    assert catalog.comparable is False
    # Lists are compared whole, so no leaf path is created below the catalog.
    assert "catalog.seller_stock" not in factors


def test_scenario_profile_flags_structural_infeasibility():
    infeasible = scenario_profile(_scenario(200, zero_reservations=False))
    assert infeasible["reservation_sum"] == 250.0
    assert infeasible["max_joint_surplus"] == 80.0
    assert infeasible["feasible"] is False

    feasible = scenario_profile(_scenario(500, zero_reservations=False))
    assert feasible["reservation_sum"] == 250.0
    assert feasible["max_joint_surplus"] == 380.0
    assert feasible["feasible"] is True
    assert feasible["has_bundle_rules"] is True
    assert scenario_profile(_scenario(500, discount=0))["has_bundle_rules"] is False
    assert scenario_profile(load_scenario("scenarios/single_product.json"))["has_bundle_rules"] is False

    unaffordable = load_scenario("scenarios/single_product.json")
    unaffordable["private_profiles"]["buyer"]["budget"] = 500
    profile = scenario_profile(unaffordable)
    assert profile["max_joint_surplus"] is None
    assert profile["feasible"] is False

    budget_locked = _scenario(120, zero_reservations=False)
    budget_locked["catalog"] = budget_locked["catalog"][:1]
    budget_locked["legal_ranges"]["max_quantity"] = {"A": 1}
    budget_locked["private_profiles"]["seller"]["unit_cost"] = {"A": 100}
    budget_locked["private_profiles"]["seller"]["reservation_utility"] = 50
    budget_locked["private_profiles"]["buyer"]["unit_value"] = {"A": 300}
    budget_locked["private_profiles"]["buyer"]["reservation_utility"] = 0
    locked_profile = scenario_profile(budget_locked)
    assert locked_profile["max_joint_surplus"] is None
    assert locked_profile["feasible"] is False


def test_prompt_variants_group_by_version_and_degrade_to_unknown():
    known = _run("r1", _scenario())
    known.prompt_metadata = {
        "seller": {"template_id": "seller_single.txt", "prompt_version": "abc123456789"}
    }
    known.first_prompts = {"seller": "line one\nline two"}

    merged = _run("r2", _scenario())
    merged.prompt_metadata = {"seller": {"template_id": None, "prompt_version": "abc123456789"}}
    merged.first_prompts = {"seller": "line one"}

    missing = _run("r3", _scenario())

    variants = prompt_variants([known, merged, missing])
    seller = [variant for variant in variants if variant["role"] == "seller"]

    shared = [variant for variant in seller if variant["version"] == "abc123456789"]
    assert len(shared) == 1
    assert shared[0]["template"] == "seller_single.txt"
    assert shared[0]["run_count"] == 2
    assert shared[0]["prompt_length"] == len("line one\nline two")

    unknown = [variant for variant in seller if variant["version"] == "unknown"]
    assert len(unknown) == 1
    assert unknown[0]["template_known"] is False
    assert unknown[0]["diff_summary"] == "no prompt text persisted"


def test_load_experiment_configs_matches_runner_condition_ids_with_generation_params(tmp_path):
    config = {
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "generation_params": {"temperature": 1.0, "max_tokens": 1024},
        "variations": [
            {"private_profiles": {"buyer": {"budget": 450}}},
            {"private_profiles": {"buyer": {"budget": 500}}, "generation_params": {"temperature": 0.7, "enable_thinking": False}},
        ],
    }
    path = tmp_path / "experiment_hp.json"
    path.write_text(json.dumps(config), encoding="utf-8")

    condition_map = load_experiment_configs([path])
    models, _ = resolve_models(None, None)

    var1 = {
        "private_profiles": {"buyer": {"budget": 450}},
        "seller_model": models["seller"]["alias"],
        "buyer_model": models["buyer"]["alias"],
        "generation_params": {"temperature": 1.0, "max_tokens": 1024},
    }
    var2 = {
        "private_profiles": {"buyer": {"budget": 500}},
        "seller_model": models["seller"]["alias"],
        "buyer_model": models["buyer"]["alias"],
        "generation_params": {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False},
    }
    assert condition_id_for(var1, "experiment_hp") in condition_map
    assert condition_id_for(var2, "experiment_hp") in condition_map


def test_discover_factors_includes_varying_hyperparameters():
    r1 = _run("r1", _scenario())
    r1.model_config = {"generation_params": {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False}}
    r2 = _run("r2", _scenario())
    r2.model_config = {"generation_params": {"temperature": 1.0, "max_tokens": 1024, "enable_thinking": True}}
    r3 = _run("r3", _scenario())
    r3.model_config = {}

    factors = {factor.path: factor for factor in discover_factors([r1, r2])}
    temp = factors["generation_params.temperature"]
    assert temp.kind == "hyperparameter"
    assert temp.values == ["0.7", "1.0"]
    assert temp.numeric_values == [0.7, 1.0]
    assert temp.comparable is True

    thinking = factors["generation_params.enable_thinking"]
    assert thinking.kind == "hyperparameter"
    assert thinking.values == ["false", "true"]
    assert thinking.comparable is True

    # max_tokens is identical across r1 and r2, so it is omitted.
    assert "generation_params.max_tokens" not in factors

    # Mixing unset ("default") with numeric keeps numeric_values as None.
    mixed = {factor.path: factor for factor in discover_factors([r1, r3])}
    assert mixed["generation_params.temperature"].values == ["0.7", "default"]
    assert mixed["generation_params.temperature"].numeric_values is None
