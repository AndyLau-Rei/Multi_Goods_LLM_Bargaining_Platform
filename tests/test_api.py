import hashlib
import json
from pathlib import Path
from unittest.mock import patch

from fastapi import BackgroundTasks
from fastapi.testclient import TestClient

from bargaining_platform import api as api_module
from bargaining_platform.api import app
from bargaining_platform.model_adapter import MockLLMAdapter
from bargaining_platform.prompt_builder import render_platform_instruction
from bargaining_platform.runner import run_llm_negotiation
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import load_run_from_sqlite


def _test_adapters(proposal_id="api-test", decision_summary=""):
    proposal = {
        "proposal_id": proposal_id,
        "terms": [{"type": "purchase", "item_id": "A", "quantity": 1, "unit_price": 120, "unit": "piece"}],
        "conditions": [], "decision_summary": decision_summary,
        "effective_prices": {"A": 120},
    }
    return {
        "seller": MockLLMAdapter([json.dumps({
            "action_type": "PROPOSE", "proposal_id": proposal_id, "proposal": proposal,
        })]),
        "buyer": MockLLMAdapter([json.dumps({"action_type": "ACCEPT", "proposal_id": proposal_id})]),
    }


def test_start_run_and_get_status(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    monkeypatch.setattr(api_module, "create_role_adapters", lambda *_: (_test_adapters(), {"execution": "test"}))

    def test_scenario(path):
        scenario = load_scenario(path)
        scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
        scenario["private_profiles"]["seller"]["reservation_utility"] = 0
        return scenario

    monkeypatch.setattr(api_module, "load_scenario", test_scenario)
    scheduled = []

    def capture_task(_background_tasks, function, *args, **kwargs):
        scheduled.append((function, args, kwargs))

    client = TestClient(app)
    with patch.object(BackgroundTasks, "add_task", capture_task):
        response = client.post(
            "/runs",
            json={"scenario_id": "scenarios/shop_bundle.json"},
        )
    assert response.status_code == 202
    run_id = response.json()["run_id"]

    status = client.get(f"/runs/{run_id}/status")
    assert status.status_code == 200
    assert status.json()["status"] == "IN_PROGRESS"

    function, args, kwargs = scheduled.pop()
    function(*args, **kwargs)
    status = client.get(f"/runs/{run_id}/status")
    assert status.status_code == 200
    assert status.json()["outcome"]["status"] == "AGREEMENT"
    serialized = json.dumps(status.json(), sort_keys=True)
    assert "utility_metrics" not in serialized
    assert "buyer_utility" not in serialized
    assert "seller_utility" not in serialized
    assert "joint_utility" not in serialized
    assert "gft" not in serialized
    assert "npb" not in serialized


def test_web_runs_aggregate_by_condition(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    monkeypatch.setattr(api_module, "create_role_adapters", lambda *_: (_test_adapters(), {"execution": "test"}))

    def test_scenario(path):
        scenario = load_scenario(path)
        scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
        scenario["private_profiles"]["seller"]["reservation_utility"] = 0
        return scenario

    monkeypatch.setattr(api_module, "load_scenario", test_scenario)
    scheduled = []

    def capture_task(_background_tasks, function, *args, **kwargs):
        scheduled.append((function, args, kwargs))

    client = TestClient(app)
    run_ids = []
    for _ in range(2):
        with patch.object(BackgroundTasks, "add_task", capture_task):
            response = client.post(
                "/runs",
                json={"scenario_id": "scenarios/shop_bundle.json"},
            )
        assert response.status_code == 202
        run_ids.append(response.json()["run_id"])
        function, args, kwargs = scheduled.pop()
        function(*args, **kwargs)

    first = client.get(f"/runs/{run_ids[0]}/status").json()
    second = client.get(f"/runs/{run_ids[1]}/status").json()
    assert first["condition_id"] == second["condition_id"]
    assert first["run_metrics"]["run_count"] == 1
    assert second["run_metrics"]["run_count"] == 1
    assert second["condition_metrics"]["run_count"] == 2
    assert second["condition_metrics"]["agreement_count"] == 2
    assert second["condition_metrics"]["agreement_rate"] == 1.0
    assert second["condition_metrics"]["walk_away_rate"] == 0.0
    assert second["condition_metrics"]["buyer_surplus_share"] is not None
    assert second["condition_metrics"]["price_to_value_ratio"] is not None
    assert second["condition_metrics"]["trade_efficiency"] is not None


def test_background_failure_marks_run_error(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    monkeypatch.setattr(api_module, "create_role_adapters", lambda *_: (_test_adapters(), {"execution": "test"}))

    def fail_run(*args, **kwargs):
        raise RuntimeError("generation failed")

    monkeypatch.setattr(api_module, "run_llm_negotiation", fail_run)
    scheduled = []

    def capture_task(_background_tasks, function, *args, **kwargs):
        scheduled.append((function, args, kwargs))

    client = TestClient(app)
    with patch.object(BackgroundTasks, "add_task", capture_task):
        response = client.post(
            "/runs",
            json={"scenario_id": "scenarios/shop_bundle.json"},
        )
    run_id = response.json()["run_id"]
    function, args, kwargs = scheduled.pop()
    function(*args, **kwargs)

    status = client.get(f"/runs/{run_id}/status")
    assert status.status_code == 200
    assert status.json()["status"] == "ERROR"
    assert status.json()["error"] == "generation failed"
    assert run_id not in api_module._active_runs
    saved = load_run_from_sqlite(run_id, tmp_path / "runs.db")
    assert saved["outcome_status"] == "ERROR"
    assert saved["outcome"] == {"status": "ERROR"}
    assert saved["error_message"] == "generation failed"
    events = client.get(f"/runs/{run_id}/events")
    assert events.status_code == 200
    assert events.json()["events"] == []


def test_background_provider_failure_keeps_partial_events(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    adapters = _test_adapters("partial-error")
    adapters["buyer"] = MockLLMAdapter([])
    monkeypatch.setattr(api_module, "create_role_adapters", lambda *_: (adapters, {"execution": "test"}))
    scheduled = []

    def capture_task(_background_tasks, function, *args, **kwargs):
        scheduled.append((function, args, kwargs))

    client = TestClient(app)
    with patch.object(BackgroundTasks, "add_task", capture_task):
        response = client.post(
            "/runs",
            json={"scenario_id": "scenarios/shop_bundle.json"},
        )
    run_id = response.json()["run_id"]
    function, args, kwargs = scheduled.pop()
    function(*args, **kwargs)

    saved = load_run_from_sqlite(run_id, tmp_path / "runs.db")
    assert saved["outcome_status"] == "ERROR"
    assert "Mock response queue is empty" in saved["error_message"]
    assert saved["events"]
    status = client.get(f"/runs/{run_id}/status")
    assert status.status_code == 200
    assert status.json()["status"] == "ERROR"
    assert "Mock response queue is empty" in status.json()["error"]
    events = client.get(f"/runs/{run_id}/events")
    assert events.status_code == 200
    assert any(event["event_type"] == "SELLER_ACTION" for event in events.json()["events"])


def test_in_progress_status_and_events(monkeypatch):
    public_event = {
        "event_id": 2,
        "event_type": "STATE_TRANSITION",
        "actor": "seller",
        "round_number": 2,
        "state_transition_summary": "Proposal updated",
    }
    monkeypatch.setattr(api_module, "_active_runs", {
        "live": {"status": "IN_PROGRESS", "round_number": 2, "events": [public_event]}
    })
    client = TestClient(app)

    status = client.get("/runs/live/status")
    events = client.get("/runs/live/events")
    assert status.status_code == 200
    assert status.json()["status"] == "IN_PROGRESS"
    assert status.json()["round"] == 2
    assert events.json() == {
        "run_id": "live", "round_number": 2, "events": [public_event],
    }
    assert "private_decision_summary" not in json.dumps(events.json())


def test_private_summaries_link_to_action_but_stay_out_of_public_events(tmp_path, monkeypatch):
    db_path = tmp_path / "runs.db"
    monkeypatch.setenv("BARGAINING_DB_PATH", str(db_path))
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    run_llm_negotiation(
        scenario,
        _test_adapters("summary-link", "seller-only strategy"),
        run_id="summary-link",
        db_path=db_path,
    )
    client = TestClient(app)

    events = client.get("/runs/summary-link/events").json()["events"]
    seller_action = next(event for event in events if event["event_type"] == "SELLER_ACTION")
    assert seller_action["event_id"] == 1
    assert "seller-only strategy" not in json.dumps(events)
    response = client.get("/runs/summary-link/summaries")
    assert response.status_code == 200
    assert response.json()["summaries"] == [{
        "event_id": seller_action["event_id"],
        "actor": "seller",
        "decision_summary": "seller-only strategy",
    }]
def test_live_private_summaries_are_available_to_viewer(monkeypatch):
    monkeypatch.setattr(api_module, "_active_runs", {
        "live": {
            "status": "IN_PROGRESS", "round_number": 1, "events": [],
            "private_summaries": [{
                "event_id": 4, "actor": "buyer", "decision_summary": "live buyer note",
            }],
        },
    })
    client = TestClient(app)
    response = client.get("/runs/live/summaries")
    assert response.status_code == 200
    assert response.json()["summaries"][0]["event_id"] == 4


def test_view_privacy_isolation(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    monkeypatch.setenv("BUYER_API_SECRET", "buyer-secret")
    monkeypatch.setenv("SELLER_API_SECRET", "seller-secret")
    monkeypatch.setattr(api_module, "create_role_adapters", lambda *_: (_test_adapters(), {"execution": "test"}))
    client = TestClient(app)
    run_id = client.post(
        "/runs",
        json={"scenario_id": "scenarios/shop_bundle.json"},
    ).json()["run_id"]

    response = client.get(
        f"/runs/{run_id}/view",
        headers={"Authorization": "Bearer buyer-secret"},
    )
    assert response.status_code == 200
    serialized = json.dumps(response.json(), sort_keys=True)
    assert "unit_cost" not in serialized
    assert '"70"' not in serialized
    assert '"35"' not in serialized

    assert client.get(f"/runs/{run_id}/view").status_code == 403
    assert client.get(
        f"/runs/{run_id}/view",
        headers={"Authorization": "Bearer wrong"},
    ).status_code == 403
    assert client.get(
        f"/runs/{run_id}/view",
        params={"role": "seller"},
        headers={"Authorization": "Bearer buyer-secret"},
    ).json()["role"] == "buyer"
    assert client.get(
        f"/runs/{run_id}/view",
        headers={"Authorization": "Bearer seller-secret"},
    ).json()["role"] == "seller"

    monkeypatch.setenv("SELLER_API_SECRET", "buyer-secret")
    assert client.get(
        f"/runs/{run_id}/view",
        headers={"Authorization": "Bearer buyer-secret"},
    ).status_code == 403


def test_live_and_saved_rejections_hide_constraint_details(tmp_path, monkeypatch):
    db = tmp_path / "runs.db"
    monkeypatch.setenv("BARGAINING_DB_PATH", str(db))
    for price, code in [(501, "BUDGET_EXCEEDED"), (1, "PRICE_BELOW_FLOOR")]:
        proposal = {"terms": [{"type": "purchase", "item_id": "A", "quantity": 1,
                               "unit_price": price, "unit": "piece"}], "decision_summary": ""}
        updates = []
        run_llm_negotiation(load_scenario("scenarios/shop_bundle.json"), {
            "seller": MockLLMAdapter([json.dumps({"action_type": "PROPOSE", "proposal": proposal})]),
            "buyer": MockLLMAdapter(['{"action_type":"ACCEPT"}']),
        }, run_id=code, db_path=db, progress_callback=updates.append)
        stored = load_run_from_sqlite(code, db)
        assert stored["events"][-2]["validation_result"]["error_code"] == code
        events = api_module.run_events(code)["events"]
        assert events == updates[-1]["events"]
        assert [e["message"] for e in events if "rejected" in e.get("message", "")] == [
            "The buyer's acceptance was rejected. The proposal does not meet acceptance requirements."
        ]


def test_viewer_page_and_static_mount():
    client = TestClient(app)
    page = client.get("/")
    assert page.status_code == 200
    assert "Negotiation Viewer" in page.text
    assert 'id="seller-prompt"' in page.text
    assert 'id="buyer-prompt"' in page.text
    static = client.get("/static/app.js")
    assert static.status_code == 200
    assert "renderEvents" in static.text
    assert 'fetch("/prompts")' in static.text


def test_scenarios_endpoint_lists_available_scenarios():
    response = TestClient(app).get("/scenarios")
    assert response.status_code == 200
    scenarios = {scenario["id"]: scenario["name"] for scenario in response.json()}
    assert scenarios["scenarios/single_product.json"] == "single_product"
    assert scenarios["scenarios/shop_bundle.json"] == "shop-v1"


def test_scenarios_endpoint_is_independent_of_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    response = TestClient(app).get("/scenarios")

    assert response.status_code == 200
    assert {scenario["id"] for scenario in response.json()} >= {
        "scenarios/shop_bundle.json", "scenarios/single_product.json",
    }


def test_scenarios_endpoint_skips_invalid_scenario_files(tmp_path, monkeypatch):
    (tmp_path / "valid.json").write_text(
        Path("scenarios/single_product.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (tmp_path / "broken.json").write_text("{not valid json", encoding="utf-8")
    monkeypatch.setattr(api_module, "_SCENARIO_DIR", tmp_path)

    response = TestClient(app).get("/scenarios")

    assert response.status_code == 200
    assert response.json() == [{"id": "scenarios/valid.json", "name": "single_product"}]


def test_start_run_rejects_scenario_outside_repository_scenarios(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    response = TestClient(app).post("/runs", json={"scenario_id": "../README.md"})

    assert response.status_code == 400
    assert response.json()["detail"] == "INVALID_SCENARIO"


def test_prompt_selection_is_role_scoped_and_persisted(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    monkeypatch.setattr(api_module, "create_role_adapters", lambda *_: (_test_adapters("prompt-proposal"), {"execution": "test"}))
    client = TestClient(app)
    choices = client.get("/prompts")
    assert choices.status_code == 200
    assert choices.json()["defaults"] == {
        "seller": "seller_multi.txt", "buyer": "buyer_multi.txt",
    }
    assert {"seller_multi.txt", "seller_single.txt"} <= set(choices.json()["seller"])
    assert {"buyer_multi.txt", "buyer_single.txt"} <= set(choices.json()["buyer"])
    assert "private_constraints" not in choices.text

    for invalid in ("buyer_single.txt", "../buyer_single.txt", "missing.txt"):
        response = client.post("/runs", json={
            "scenario_id": "scenarios/shop_bundle.json",
            "seller_prompt": invalid,
        })
        assert response.status_code == 400
        assert response.json()["detail"] == "UNKNOWN_PROMPT"
        assert invalid not in response.text

    response = client.post("/runs", json={
        "scenario_id": "scenarios/shop_bundle.json",
        "seller_prompt": "seller_single.txt",
        "buyer_prompt": "buyer_multi.txt",
    })
    assert response.status_code == 202
    saved = load_run_from_sqlite(response.json()["run_id"], tmp_path / "runs.db")
    for role, name in (("seller", "seller_single.txt"), ("buyer", "buyer_multi.txt")):
        events = [event for event in saved["events"] if event["actor"] == role
                  and event["event_type"] == "ACTION_ATTEMPT"]
        assert events
        assert all(event["metadata"]["prompt_template_id"] == name for event in events)
        assert saved["model_config"]["roles"][role]["prompt_version"] == hashlib.sha256(
            (Path("prompts") / name).read_bytes()
        ).hexdigest()


def test_invalid_prompt_is_rejected_before_scheduling(tmp_path, monkeypatch):
    prompt_dir = tmp_path / "prompts"
    prompt_dir.mkdir()
    for role in ("seller", "buyer"):
        (prompt_dir / f"{role}_multi.txt").write_text("{objective}", encoding="utf-8")
    bad_prompt = prompt_dir / "seller_bad.txt"
    monkeypatch.setattr(
        api_module, "default_prompt_path", lambda role: prompt_dir / f"{role}_multi.txt"
    )
    client = TestClient(app)
    assert bad_prompt.name not in client.get("/prompts").json()["seller"]

    for template in ("{missing}", '{"action_type": "ACCEPT"}', "{}"):
        bad_prompt.write_text(template, encoding="utf-8")
        assert bad_prompt.name in client.get("/prompts").json()["seller"]
        with patch.object(BackgroundTasks, "add_task") as schedule:
            response = client.post("/runs", json={
                "scenario_id": "scenarios/shop_bundle.json",
                "seller_prompt": bad_prompt.name,
            })
        assert response.status_code == 400
        assert response.json()["detail"] == "INVALID_PROMPT"
        assert template not in response.text
        schedule.assert_not_called()


def test_model_whitelist_endpoint_and_run_selection_validation(tmp_path, monkeypatch, model_registry):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.delenv("SELLER_LLM_API_KEY", raising=False)
    monkeypatch.delenv("BUYER_LLM_API_KEY", raising=False)
    client = TestClient(app)

    response = client.get("/models")
    assert response.status_code == 200
    assert {item["provider"] for item in response.json()["models"]} == {
        "openai", "gemini", "deepseek", "qwen", "moonshot", "zhipu",
    }
    assert "base_url" not in json.dumps(response.json())
    assert "api_key" not in json.dumps(response.json()).lower()

    unknown = client.post("/runs", json={
        "scenario_id": "scenarios/shop_bundle.json",
        "seller_model": "unlisted-model",
    })
    assert unknown.status_code == 400
    assert unknown.json()["detail"] == "UNKNOWN_MODEL"
    assert "whitelist" in unknown.json()["message"].lower()
    assert "unlisted-model" not in unknown.text

    with_key = client.post("/runs", json={
        "scenario_id": "scenarios/shop_bundle.json",
        "api_key": "must-not-be-accepted",
    })
    assert with_key.status_code == 422
    assert "must-not-be-accepted" not in with_key.text

    missing_key = client.post("/runs", json={
        "scenario_id": "scenarios/shop_bundle.json",
        "seller_model": "gpt-4o-mini",
        "buyer_model": "gemini-2.0-flash",
    })
    assert missing_key.status_code == 400
    assert missing_key.json()["detail"] == "MISSING_API_KEY"
    assert "SELLER_LLM_API_KEY" in missing_key.json()["message"]
    assert "BUYER_LLM_API_KEY" in missing_key.json()["message"]


def test_events_show_authoritative_effective_bundle_price(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    scenario = load_scenario("scenarios/shop_bundle.json")
    proposal = {
        "proposal_id": "discounted",
        "terms": [
            {"type": "purchase", "item_id": "A", "quantity": 1, "unit_price": 120, "unit": "piece"},
            {"type": "purchase", "item_id": "B", "quantity": 1, "unit_price": 60, "unit": "piece"},
        ],
        "conditions": [{
            "type": "discount_if_item_in_bundle",
            "discounted_item_id": "A",
            "discount_per_unit": 20,
            "required_item_id": "B",
            "minimum_required_quantity": 1,
        }],
        "decision_summary": "",
        "effective_prices": {"A": 120, "B": 60},
    }
    actions = {
        "seller": MockLLMAdapter([
            json.dumps({
                "action_type": "PROPOSE", "proposal_id": "discounted",
                "proposal": proposal,
            })
        ]),
        "buyer": MockLLMAdapter([
            json.dumps({"action_type": "ACCEPT", "proposal_id": "discounted"})
        ]),
    }
    run_llm_negotiation(
        scenario, actions, run_id="discounted",
        db_path=tmp_path / "runs.db",
    )

    response = TestClient(app).get("/runs/discounted/events")
    assert response.status_code == 200
    action_event = next(event for event in response.json()["events"] if event["event_type"] == "SELLER_ACTION")
    proposal = action_event["public_proposal"]
    assert proposal["terms"][0]["unit_price"] == 120
    assert proposal["terms"][0]["effective_unit_price"] == 100
    assert "effective_unit_price" not in proposal["terms"][1]
    assert proposal["conditions"][0]["discount_per_unit"] == 20
    assert proposal["action_type"] == "PROPOSE"
    assert set(proposal) == {"action_type", "terms", "conditions"}
    assert set(action_event) == {"event_id", "event_type", "actor", "action_type", "public_proposal", "round_number"}
    assert {"event_type", "actor", "message", "round_number"} == set(
        next(event for event in response.json()["events"] if event["event_type"] == "PLATFORM_MESSAGE")
    )
    assert response.json()["round_number"] == 1
    serialized = json.dumps(response.json(), sort_keys=True)
    assert "validation_result" not in serialized
    assert "raw_output" not in serialized
    assert "metadata" not in serialized
    assert "private_decision_summary" not in serialized
    assert "decision_summary" not in serialized
    assert "proposal_id" not in serialized


def test_api_round_display_with_retries(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    scenario = load_scenario("scenarios/shop_bundle.json")
    proposal = {
        "proposal_id": "retry-round",
        "terms": [
            {
                "type": "purchase", "item_id": "A", "quantity": 1,
                "unit_price": 120, "unit": "piece",
            }
        ],
        "conditions": [], "decision_summary": "",
        "effective_prices": {"A": 120},
    }
    adapters = {
        "seller": MockLLMAdapter([
            json.dumps({
                "action_type": "PROPOSE", "proposal_id": "retry-round",
                "proposal": proposal,
            }),
            "bad", "still bad", json.dumps({"action_type": "WALK_AWAY"}),
        ]),
        "buyer": MockLLMAdapter([
            json.dumps({
                "action_type": "COUNTER", "proposal_id": "retry-round",
                "proposal": proposal,
            })
        ]),
    }
    engine = run_llm_negotiation(
        scenario, adapters, run_id="retry-round",
        db_path=tmp_path / "runs.db",
    )
    response = TestClient(app).get("/runs/retry-round/events")
    assert response.status_code == 200
    assert response.json()["round_number"] == 2
    seller_prompt = next(
        event for event in response.json()["events"]
        if event["event_type"] == "PLATFORM_PROMPT"
        and event["recipient"] == "seller"
        and event["message"].startswith("The following proposal")
    )
    buyer_action = next(action for action in engine.state.public_transcript if action["actor"] == "buyer")
    proposal = {
        key: value for key, value in buyer_action["proposal"].items()
        if key not in {"proposal_id", "decision_summary"}
    }
    assert seller_prompt["message"] == render_platform_instruction({
        "action_type": buyer_action["action_type"], "proposal": proposal,
    })
    assert '"effective_prices"' in seller_prompt["message"]
    assert "decision_summary" not in seller_prompt["message"]


def test_api_schema_corrections_do_not_emit_false_terminal_transition(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    scenario = load_scenario("scenarios/shop_bundle.json")
    proposal = {
        "terms": [{"type": "purchase", "item_id": "A", "quantity": 1, "unit_price": 120, "unit": "piece"}],
        "conditions": [], "decision_summary": "Opening offer",
    }
    adapters = {
        "seller": MockLLMAdapter([
            "bad", "still bad",
            json.dumps({"action_type": "PROPOSE", "proposal": proposal}),
        ]),
        "buyer": MockLLMAdapter([json.dumps({"action_type": "WALK_AWAY"})]),
    }
    run_llm_negotiation(
        scenario, adapters, run_id="empty-actions",
        db_path=tmp_path / "runs.db",
    )
    response = TestClient(app).get("/runs/empty-actions/events")
    assert response.status_code == 200
    public_actions = [event for event in response.json()["events"] if event["event_type"] in {"SELLER_ACTION", "BUYER_ACTION"}]
    assert len(public_actions) == 2
    assert [event["action_type"] for event in public_actions] == [
        "PROPOSE", "WALK_AWAY",
    ]
    assert any(event.get("message", "").startswith("The previous action was invalid") for event in response.json()["events"])
    assert all("public_transcript" not in event for event in response.json()["events"])
    attempts = load_run_from_sqlite("empty-actions", tmp_path / "runs.db")["events"]
    invalid_attempts = [
        event for event in attempts
        if event["event_type"] == "ACTION_ATTEMPT"
        and not event["validation_result"]["ok"]
    ]
    assert len(invalid_attempts) == 2
    assert [event["validation_result"]["error_code"] for event in invalid_attempts] == [
        "MALFORMED_JSON", "MALFORMED_JSON",
    ]
    assert all(
        event.get("state_transition_summary") != "Game ended: invalid action retry exhausted"
        for event in response.json()["events"]
    )


def test_active_run_status_queries_condition_metrics_outside_lock(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    monkeypatch.setitem(
        api_module._active_runs,
        "lock-check-run",
        {"status": "IN_PROGRESS", "round_number": 2, "events": [], "private_summaries": [], "condition_id": "cond-1"},
    )
    lock_states = []

    def fake_condition_metrics(db_path, condition_id):
        lock_states.append(api_module._active_runs_lock.locked())
        return {"run_count": 1}

    monkeypatch.setattr(api_module, "_condition_metrics", fake_condition_metrics)
    response = TestClient(app).get("/runs/lock-check-run/status")
    assert response.status_code == 200
    assert response.json()["round"] == 2
    assert response.json()["condition_metrics"] == {"run_count": 1}
    assert lock_states == [False]


def test_status_succeeds_when_db_directory_does_not_exist(tmp_path, monkeypatch):
    missing_db = tmp_path / "missing" / "runs.db"
    monkeypatch.setenv("BARGAINING_DB_PATH", str(missing_db))
    monkeypatch.setitem(
        api_module._active_runs,
        "fresh-run",
        {"status": "IN_PROGRESS", "round_number": 1, "events": [], "private_summaries": [], "condition_id": "cond-1"},
    )
    client = TestClient(app)

    active = client.get("/runs/fresh-run/status")
    assert active.status_code == 200
    assert active.json()["status"] == "IN_PROGRESS"
    assert active.json()["condition_metrics"] == {}
    assert client.get("/runs/unknown-run/status").status_code == 404
    assert not missing_db.exists()


def test_models_endpoint_exposes_supports_thinking_without_secrets(model_registry):
    response = TestClient(app).get("/models")
    assert response.status_code == 200
    by_alias = {item["alias"]: item for item in response.json()["models"]}
    assert by_alias["kimi-k2.6"]["supports_thinking"] is True
    assert by_alias["deepseek-chat"]["supports_thinking"] is False
    serialized = json.dumps(response.json()).lower()
    assert "base_url" not in serialized
    assert "api_key" not in serialized


def test_viewer_page_contains_hyperparameter_controls():
    client = TestClient(app)
    page = client.get("/")
    assert page.status_code == 200
    for element_id in (
        "param-temperature",
        "param-max-tokens",
        "param-thinking",
        "apply-recommended-params",
        "metric-params",
    ):
        assert f'id="{element_id}"' in page.text


def test_start_run_routes_and_persists_generation_params(tmp_path, monkeypatch, model_registry):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    captured = {}

    def fake_adapters(models, version, **kwargs):
        captured["kwargs"] = kwargs
        return _test_adapters("hp-run"), {
            "execution": "test",
            "generation_params": dict(kwargs.get("generation_params") or {}),
            "roles": {
                "seller": {"public_alias": models["seller"]["alias"], "generation_params": {"temperature": 0.7, "max_tokens": 1024}},
                "buyer": {"public_alias": models["buyer"]["alias"], "generation_params": {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False}},
            },
        }

    monkeypatch.setattr(api_module, "create_role_adapters", fake_adapters)

    def test_scenario(path):
        scenario = load_scenario(path)
        scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
        scenario["private_profiles"]["seller"]["reservation_utility"] = 0
        return scenario

    monkeypatch.setattr(api_module, "load_scenario", test_scenario)
    scheduled = []

    def capture_task(_background_tasks, function, *args, **kwargs):
        scheduled.append((function, args, kwargs))

    client = TestClient(app)
    with patch.object(BackgroundTasks, "add_task", capture_task):
        response = client.post("/runs", json={
            "scenario_id": "scenarios/shop_bundle.json",
            "seller_model": "deepseek-chat",
            "buyer_model": "kimi-k2.6",
            "temperature": 0.7,
            "max_tokens": 1024,
            "enable_thinking": False,
        })
    assert response.status_code == 202
    assert captured["kwargs"] == {
        "generation_params": {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False}
    }
    run_id = response.json()["run_id"]

    active_status = client.get(f"/runs/{run_id}/status")
    assert active_status.status_code == 200
    assert active_status.json()["generation_params"] == {
        "temperature": 0.7, "max_tokens": 1024, "enable_thinking": False,
    }
    assert active_status.json()["role_generation_params"]["buyer"]["enable_thinking"] is False

    function, args, kwargs = scheduled.pop()
    function(*args, **kwargs)

    done_status = client.get(f"/runs/{run_id}/status")
    assert done_status.status_code == 200
    assert done_status.json()["outcome"]["status"] == "AGREEMENT"
    assert done_status.json()["generation_params"] == {
        "temperature": 0.7, "max_tokens": 1024, "enable_thinking": False,
    }
    saved = load_run_from_sqlite(run_id, tmp_path / "runs.db")
    assert saved["model_config"]["generation_params"] == {
        "temperature": 0.7, "max_tokens": 1024, "enable_thinking": False,
    }


def test_start_run_rejects_invalid_and_unsupported_generation_params(tmp_path, monkeypatch, model_registry):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    client = TestClient(app)

    for bad_payload in (
        {"temperature": 2.5},
        {"temperature": -0.1},
        {"temperature": True},
        {"max_tokens": 0},
        {"max_tokens": 1.5},
        {"enable_thinking": "yes"},
    ):
        with patch.object(BackgroundTasks, "add_task") as schedule:
            resp = client.post("/runs", json={"scenario_id": "scenarios/shop_bundle.json", **bad_payload})
        assert resp.status_code == 400
        assert resp.json()["detail"] == "INVALID_GENERATION_PARAMS"
        schedule.assert_not_called()

    with patch.object(BackgroundTasks, "add_task") as schedule:
        unsupported = client.post("/runs", json={
            "scenario_id": "scenarios/shop_bundle.json",
            "seller_model": "deepseek-chat",
            "buyer_model": "kimi-k2.6",
            "enable_thinking": True,
        })
    assert unsupported.status_code == 400
    assert unsupported.json()["detail"] == "UNSUPPORTED_THINKING_MODE"
    schedule.assert_not_called()

    monkeypatch.setattr(api_module, "create_role_adapters", lambda *_, **__: (_test_adapters(), {"execution": "test"}))
    with patch.object(BackgroundTasks, "add_task"):
        supported = client.post("/runs", json={
            "scenario_id": "scenarios/shop_bundle.json",
            "seller_model": "kimi-k2.6",
            "buyer_model": "Qwen3.8-27B",
            "enable_thinking": True,
        })
    assert supported.status_code == 202


def test_web_condition_id_separates_distinct_generation_params(tmp_path, monkeypatch):
    monkeypatch.setenv("BARGAINING_DB_PATH", str(tmp_path / "runs.db"))
    monkeypatch.setattr(api_module, "create_role_adapters", lambda *_, **__: (_test_adapters(), {"execution": "test"}))
    client = TestClient(app)

    with patch.object(BackgroundTasks, "add_task"):
        r_default = client.post("/runs", json={"scenario_id": "scenarios/shop_bundle.json"}).json()["run_id"]
        r_temp07_a = client.post("/runs", json={"scenario_id": "scenarios/shop_bundle.json", "temperature": 0.7}).json()["run_id"]
        r_temp07_b = client.post("/runs", json={"scenario_id": "scenarios/shop_bundle.json", "temperature": 0.7}).json()["run_id"]
        r_temp02 = client.post("/runs", json={"scenario_id": "scenarios/shop_bundle.json", "temperature": 0.2}).json()["run_id"]

    cid_default = client.get(f"/runs/{r_default}/status").json()["condition_id"]
    cid_07_a = client.get(f"/runs/{r_temp07_a}/status").json()["condition_id"]
    cid_07_b = client.get(f"/runs/{r_temp07_b}/status").json()["condition_id"]
    cid_02 = client.get(f"/runs/{r_temp02}/status").json()["condition_id"]

    assert cid_07_a == cid_07_b
    assert len({cid_default, cid_07_a, cid_02}) == 3
