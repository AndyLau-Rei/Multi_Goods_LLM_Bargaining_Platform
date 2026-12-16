import json
import sqlite3
from types import SimpleNamespace

import pytest

from bargaining_platform import experiments as experiment_module
from bargaining_platform.model_adapter import MockLLMAdapter
from bargaining_platform.experiments import ExperimentRunner, condition_id_for


def test_experiment_matrix_runs(tmp_path, monkeypatch):
    config = {
        "repetitions": 2,
        "scenario_path": "scenarios/shop_bundle.json",
        "variations": [
            {"private_profiles": {"buyer": {"budget": 150}}},
            {"private_profiles": {"buyer": {"budget": 200}}},
        ],
    }
    proposal = {
        "proposal_id": "matrix-proposal",
        "terms": [{"type": "purchase", "item_id": "A", "quantity": 1, "unit_price": 120, "unit": "piece"}],
        "conditions": [], "decision_summary": "",
        "effective_prices": {"A": 120},
    }
    def adapters(*_args):
        return ({
            "seller": MockLLMAdapter([json.dumps({
                "action_type": "PROPOSE", "proposal_id": "matrix-proposal", "proposal": proposal,
            })]),
            "buyer": MockLLMAdapter([json.dumps({"action_type": "WALK_AWAY"})]),
        }, {"execution": "test"})

    monkeypatch.setattr(experiment_module, "create_role_adapters", adapters)
    database = tmp_path / "runs.db"
    results = ExperimentRunner(config, db_path=database).run()

    assert len(results) == 4
    assert len({result.run_id for result in results}) == 4
    assert len({result.condition_id for result in results}) == 2
    with sqlite3.connect(database) as connection:
        rows = connection.execute("SELECT run_id, condition_id FROM runs").fetchall()
    assert len(rows) == 4
    assert {(run_id, condition_id) for run_id, condition_id in rows} == {
        (result.run_id, result.condition_id) for result in results
    }


def test_condition_ids_are_stable():
    variation = {"private_profiles": {"buyer": {"budget": 150}}}
    assert condition_id_for(variation) == "condition-1cc8f7cf2a3244a2"


def test_experiment_config_selects_models_per_role(tmp_path, monkeypatch, model_registry):
    monkeypatch.setenv("SELLER_LLM_API_KEY", "seller-key")
    monkeypatch.setenv("BUYER_LLM_API_KEY", "buyer-key")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    captured = {}

    def fake_run(scenario, adapters, **kwargs):
        captured["adapters"] = adapters
        captured["kwargs"] = kwargs
        return SimpleNamespace(state=SimpleNamespace(outcome=SimpleNamespace(status="AGREEMENT")))

    monkeypatch.setattr(experiment_module, "run_llm_negotiation", fake_run)
    runner = ExperimentRunner({
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "seller_model": "gpt-4o-mini",
        "buyer_model": "gemini-2.0-flash",
        "variations": [{}],
    }, db_path=tmp_path / "unused.db")

    results = runner.run()

    assert results[0].outcome_status == "AGREEMENT"
    assert captured["adapters"]["seller"].model == "gpt-4o-mini"
    assert captured["adapters"]["buyer"].model == "gemini-2.0-flash"
    assert captured["adapters"]["seller"] is not captured["adapters"]["buyer"]
    assert captured["kwargs"]["model_config"]["roles"]["buyer"]["public_alias"] == "gemini-2.0-flash"


def test_blank_cli_model_alias_is_rejected_instead_of_using_config_default(tmp_path, model_registry):
    runner = ExperimentRunner({
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "seller_model": "gpt-4o-mini",
        "variations": [{}],
    }, seller_model="", db_path=tmp_path / "unused.db")

    with pytest.raises(ValueError, match="^UNKNOWN_MODEL$"):
        runner.run()


def test_experiment_runner_hashes_custom_prompts_into_condition_id(tmp_path, monkeypatch):
    monkeypatch.setattr(
        experiment_module,
        "run_llm_negotiation",
        lambda *_args, **_kwargs: SimpleNamespace(
            state=SimpleNamespace(outcome=SimpleNamespace(status="AGREEMENT"))
        ),
    )
    monkeypatch.setattr(
        experiment_module,
        "create_role_adapters",
        lambda *_args: ({"seller": object(), "buyer": object()}, {"execution": "test"}),
    )
    prompt_a = tmp_path / "seller_a.txt"
    prompt_b = tmp_path / "seller_b.txt"
    prompt_a.write_text("prompt A", encoding="utf-8")
    prompt_b.write_text("prompt B", encoding="utf-8")
    config = {
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "variations": [{}],
    }

    res_a = ExperimentRunner(config, db_path=tmp_path / "a.db", seller_prompt_path=prompt_a).run()
    res_b = ExperimentRunner(config, db_path=tmp_path / "b.db", seller_prompt_path=prompt_b).run()
    assert res_a[0].condition_id != res_b[0].condition_id


def test_experiment_runner_merges_and_persists_generation_params(tmp_path, monkeypatch):
    captured_calls = []
    proposal = {
        "proposal_id": "hp-proposal",
        "terms": [{"type": "purchase", "item_id": "A", "quantity": 1, "unit_price": 120, "unit": "piece"}],
        "conditions": [], "decision_summary": "",
        "effective_prices": {"A": 120},
    }

    def fake_adapters(models, version, **kwargs):
        captured_calls.append(kwargs.get("generation_params"))
        params = kwargs.get("generation_params") or {}
        model_config = {"execution": "test", "roles": {"seller": {}, "buyer": {}}}
        if params:
            model_config["generation_params"] = dict(params)
        return ({
            "seller": MockLLMAdapter([json.dumps({
                "action_type": "PROPOSE", "proposal_id": "hp-proposal", "proposal": proposal,
            })]),
            "buyer": MockLLMAdapter([json.dumps({"action_type": "WALK_AWAY"})]),
        }, model_config)

    monkeypatch.setattr(experiment_module, "create_role_adapters", fake_adapters)
    config = {
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "generation_params": {"temperature": 1.0, "max_tokens": 512},
        "variations": [
            {"generation_params": {"temperature": 0.7}},
            {"generation_params": {"max_tokens": None}},
        ],
    }
    db_path = tmp_path / "hp.db"
    results = ExperimentRunner(
        config,
        db_path=db_path,
        generation_params={"enable_thinking": False},
    ).run()

    assert len(results) == 2
    assert results[0].condition_id != results[1].condition_id
    assert captured_calls == [
        {"temperature": 0.7, "max_tokens": 512, "enable_thinking": False},
        {"temperature": 1.0, "enable_thinking": False},
    ]
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT model_config_json FROM runs ORDER BY rowid").fetchall()
    assert json.loads(rows[0][0])["generation_params"] == {
        "temperature": 0.7, "max_tokens": 512, "enable_thinking": False,
    }
    assert json.loads(rows[1][0])["generation_params"] == {
        "temperature": 1.0, "enable_thinking": False,
    }


def test_experiment_runner_condition_id_backward_compatible_and_validates_params(tmp_path, monkeypatch):
    monkeypatch.setattr(
        experiment_module,
        "run_llm_negotiation",
        lambda *_args, **_kwargs: SimpleNamespace(
            state=SimpleNamespace(outcome=SimpleNamespace(status="AGREEMENT"))
        ),
    )
    monkeypatch.setattr(
        experiment_module,
        "create_role_adapters",
        lambda *_args: ({"seller": object(), "buyer": object()}, {"execution": "test"}),
    )
    base_cfg = {
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "variations": [{}],
    }
    empty_cfg = {
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "generation_params": {"temperature": None},
        "variations": [{"generation_params": {}}],
    }
    res_base = ExperimentRunner(base_cfg, db_path=tmp_path / "a.db").run()
    res_empty = ExperimentRunner(empty_cfg, db_path=tmp_path / "b.db").run()
    assert res_base[0].condition_id == res_empty[0].condition_id

    with pytest.raises(ValueError, match="^INVALID_GENERATION_PARAMS$"):
        ExperimentRunner(base_cfg, db_path=tmp_path / "c.db", generation_params={"temperature": 2.5})
