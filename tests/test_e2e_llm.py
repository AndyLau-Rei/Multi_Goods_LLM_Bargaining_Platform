import json
import hashlib
import sqlite3

import pytest

from bargaining_platform.model_adapter import AdapterError, GenerationResult, MockLLMAdapter
from bargaining_platform.public_events import public_events
from bargaining_platform.runner import run_llm_negotiation
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import load_run_from_sqlite, replay_run


def _scenario():
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    return scenario


def _proposal():
    return {
        "proposal_id": "e2e-1",
        "acceptance_mode": "all_or_nothing",
        "terms": [
            {"type": "purchase", "item_id": "A", "quantity": 1, "unit_price": 120, "unit": "piece"},
            {"type": "purchase", "item_id": "B", "quantity": 1, "unit_price": 60, "unit": "piece"},
        ],
        "conditions": [],
        "decision_summary": "",
        "original_prices": {"A": 120, "B": 60},
        "effective_prices": {"A": 120, "B": 60},
    }


def test_e2e_mock_llm_run(tmp_path):
    proposal = _proposal()
    adapters = {
        "seller": MockLLMAdapter([
            json.dumps({
                "action_type": "PROPOSE", "proposal_id": "e2e-1",
                "proposal": proposal,
            })
        ]),
        "buyer": MockLLMAdapter([json.dumps({"action_type": "ACCEPT", "proposal_id": "e2e-1"})]),
    }

    engine = run_llm_negotiation(
        _scenario(), adapters, run_id="e2e-1", db_path=tmp_path / "runs.db"
    )

    assert engine.state.outcome.status == "AGREEMENT"
    saved = load_run_from_sqlite("e2e-1", tmp_path / "runs.db")
    assert saved["outcome_status"] == "AGREEMENT"


def test_provider_failure_persists_partial_run(tmp_path):
    proposal = _proposal()
    adapters = {
        "seller": MockLLMAdapter([json.dumps({"action_type": "PROPOSE", "proposal": proposal})]),
        "buyer": MockLLMAdapter([]),
    }

    with pytest.raises(AdapterError):
        run_llm_negotiation(
            _scenario(), adapters, run_id="provider-error", db_path=tmp_path / "runs.db"
        )

    saved = load_run_from_sqlite("provider-error", tmp_path / "runs.db")
    assert saved["outcome_status"] == "ERROR"
    assert [event["event_type"] for event in saved["events"]] == [
        "ACTION_ATTEMPT", "STATE_TRANSITION",
    ]
    assert replay_run("provider-error", tmp_path / "runs.db").outcome.status == "ERROR"


def test_forwarded_bundle_prices_are_engine_computed(tmp_path):
    proposal = _proposal()
    proposal["conditions"] = [{
        "type": "discount_if_item_in_bundle",
        "discounted_item_id": "A",
        "discount_per_unit": 20,
        "required_item_id": "B",
        "minimum_required_quantity": 1,
    }]

    class CapturingAdapter(MockLLMAdapter):
        def __init__(self, responses):
            super().__init__(responses)
            self.prompts = []

        def generate(self, prompt, action_schema):
            self.prompts.append([dict(message) for message in prompt])
            return super().generate(prompt, action_schema)

    seller = CapturingAdapter([json.dumps({"action_type": "PROPOSE", "proposal": proposal})])
    buyer = CapturingAdapter([json.dumps({"action_type": "ACCEPT"})])
    run_llm_negotiation(
        _scenario(), {"seller": seller, "buyer": buyer},
        run_id="computed-live-price", db_path=tmp_path / "runs.db",
    )

    instruction = next(
        message["content"] for message in buyer.prompts[0]
        if message["role"] == "user" and "proposal" in message["content"].lower()
    )
    forwarded = json.loads(instruction.split("\n\n", 1)[1])
    assert forwarded["proposal"]["effective_prices"] == {"A": 100, "B": 60}


def test_e2e_llm_retry_on_bad_json(tmp_path):
    proposal = _proposal()
    proposal["proposal_id"] = "e2e-2"
    adapters = {
        "seller": MockLLMAdapter([
            '{"bad_json": true}',
            json.dumps({"action_type": "PROPOSE", "proposal_id": "e2e-2", "proposal": proposal}),
        ]),
        "buyer": MockLLMAdapter([json.dumps({"action_type": "ACCEPT", "proposal_id": "e2e-2"})]),
    }

    engine = run_llm_negotiation(
        _scenario(), adapters, run_id="e2e-2", db_path=tmp_path / "runs.db"
    )

    assert engine.state.outcome.status == "AGREEMENT"
    assert engine.state.invalid_attempts == 0
    assert engine.event_logger.events[0].validation_result["error_code"] == "SCHEMA_VIOLATION"


def test_invalid_outputs_are_private_until_a_valid_retry(tmp_path):
    invalid_proposal = _proposal()
    invalid_proposal["decision_summary"] = "retry-private-summary"
    invalid_proposal["terms"][0]["type"] = "service"
    valid_proposal = _proposal()
    valid_proposal["decision_summary"] = "valid-private-summary"

    class CapturingAdapter(MockLLMAdapter):
        def __init__(self, responses):
            super().__init__(responses)
            self.prompts = []

        def generate(self, prompt, action_schema):
            self.prompts.append([dict(message) for message in prompt])
            return super().generate(prompt, action_schema)

    invalid_raw = '{"action_type":"PROPOSE",'
    seller = CapturingAdapter([
        invalid_raw,
        json.dumps({"action_type": "PROPOSE", "proposal": invalid_proposal}),
        json.dumps({"action_type": "PROPOSE", "proposal": valid_proposal}),
    ])
    buyer = CapturingAdapter([json.dumps({"action_type": "ACCEPT"})])

    engine = run_llm_negotiation(
        _scenario(),
        {"seller": seller, "buyer": buyer},
        run_id="private-invalid-retries",
        db_path=tmp_path / "runs.db",
    )

    assert engine.state.outcome.status == "AGREEMENT"
    assert [event.validation_result["error_code"] for event in engine.event_logger.events[:2]] == [
        "MALFORMED_JSON", "INVALID_TERM_TYPE",
    ]
    assert engine.event_logger.events[0].raw_output == invalid_raw
    assert engine.event_logger.events[0].validation_result == {
        "ok": False,
        "error_code": "MALFORMED_JSON",
        "message": "Model output is not valid JSON",
    }
    assert engine.event_logger.events[1].private_decision_summary == "retry-private-summary"
    assert engine.event_logger.events[2].private_decision_summary == "valid-private-summary"
    correction = seller.prompts[1][-1]["content"]
    assert correction == (
        "Your previous action was rejected.\n"
        "Error code: MALFORMED_JSON\n"
        "Error message: Model output is not valid JSON\n"
        "Correct the invalid fields and output exactly one valid JSON action."
    )
    assert "Error code: INVALID_TERM_TYPE" in seller.prompts[2][-1]["content"]
    buyer_history = json.dumps(buyer.prompts)
    assert invalid_raw not in buyer_history
    assert "MALFORMED_JSON" not in buyer_history
    assert "INVALID_TERM_TYPE" not in buyer_history
    assert "retry-private-summary" not in buyer_history
    assert "valid-private-summary" not in buyer_history
    public = json.dumps(engine.state.public_transcript)
    assert "service" not in public
    assert "retry-private-summary" not in public
    assert "valid-private-summary" not in public
    assert len(engine.state.public_transcript) == 2
    assert engine.state.public_transcript[0]["action_type"] == "PROPOSE"


def test_invalid_output_retry_exhaustion_ends_invalid_action(tmp_path):
    seller = MockLLMAdapter(["bad one", "bad two", "bad three", "bad four", "bad five"])
    buyer = MockLLMAdapter([])

    engine = run_llm_negotiation(
        _scenario(),
        {"seller": seller, "buyer": buyer},
        run_id="invalid-retry-exhaustion",
        db_path=tmp_path / "runs.db",
    )

    assert engine.state.outcome.status == "INVALID_ACTION"
    assert engine.state.public_transcript == []
    assert [event.raw_output for event in engine.event_logger.events if event.event_type == "ACTION_ATTEMPT"] == [
        "bad one", "bad two", "bad three", "bad four", "bad five",
    ]
    assert engine.event_logger.events[-1].state_transition_summary == (
        "Game ended: invalid action retry exhausted"
    )
    rendered = public_events(
        engine.event_logger.events, engine.state.public_transcript, engine.state.outcome.to_dict()
    )
    assert sum(
        event.get("message") == "The previous action was invalid. The originating agent is retrying."
        for event in rendered
    ) == 4
    assert replay_run("invalid-retry-exhaustion", tmp_path / "runs.db").outcome.status == "INVALID_ACTION"


def test_retry_counter_resets_after_valid_action_and_replays_later_exhaustion(tmp_path):
    proposal = _proposal()
    seller = MockLLMAdapter([
        json.dumps({"action_type": "PROPOSE", "proposal": proposal}),
        "first invalid",
        "second invalid",
        "third invalid",
        "fourth invalid",
        "fifth invalid",
    ])
    buyer = MockLLMAdapter([
        '{"action_type":"COUNTER",',
        json.dumps({"action_type": "COUNTER", "proposal": proposal}),
    ])

    engine = run_llm_negotiation(
        _scenario(),
        {"seller": seller, "buyer": buyer},
        run_id="reset-retry-exhaustion-round-2",
        db_path=tmp_path / "runs.db",
    )

    assert engine.state.outcome.status == "INVALID_ACTION"
    assert engine.state.invalid_attempts == 5
    assert [
        event.raw_output for event in engine.event_logger.events
        if event.event_type == "ACTION_ATTEMPT"
        and event.actor == "seller"
        and not event.validation_result["ok"]
    ] == ["first invalid", "second invalid", "third invalid", "fourth invalid", "fifth invalid"]
    transition = engine.event_logger.events[-1]
    assert transition.state_transition_summary == "Game ended: invalid action retry exhausted"
    assert transition.round_number == 2
    replayed = replay_run("reset-retry-exhaustion-round-2", tmp_path / "runs.db")
    assert replayed.outcome.status == "INVALID_ACTION"


def test_id_free_offer_below_private_floor_fails_on_acceptance(tmp_path):
    proposal = _proposal()
    proposal["terms"][0]["unit_price"] = 69
    proposal["terms"][1]["unit_price"] = 60
    proposal.pop("proposal_id")
    proposal.pop("original_prices")
    proposal.pop("effective_prices")
    revised = json.loads(json.dumps(proposal))
    revised["terms"][0]["unit_price"] = 100

    adapters = {
        "seller": MockLLMAdapter([
            json.dumps({"action_type": "PROPOSE", "proposal": proposal}),
            json.dumps({"action_type": "COUNTER", "proposal": revised}),
        ]),
        "buyer": MockLLMAdapter([
            json.dumps({"action_type": "ACCEPT"}),
            json.dumps({"action_type": "ACCEPT"}),
        ]),
    }

    engine = run_llm_negotiation(
        _scenario(), adapters, run_id="id-free-revision", db_path=tmp_path / "runs.db"
    )

    assert engine.state.outcome.status == "NO_DEAL"
    assert engine.state.outcome.final_proposal_id is None
    assert any(
        event.validation_result.get("error_code") == "PRICE_BELOW_FLOOR"
        for event in engine.event_logger.events
        if event.event_type == "ACTION_ATTEMPT"
    )
    assert replay_run("id-free-revision", tmp_path / "runs.db").outcome.status == "NO_DEAL"


def test_llm_metadata_logging(tmp_path):
    proposal = _proposal()
    proposal["proposal_id"] = "e2e-3"
    scenario = _scenario()
    scenario["private_profiles"]["seller"]["private_notes"] = "seller-secret-note"
    scenario["private_profiles"]["buyer"]["private_notes"] = "buyer-secret-note"

    class CapturingAdapter(MockLLMAdapter):
        def __init__(self, responses):
            super().__init__(responses)
            self.prompts = []

        def generate(self, prompt, action_schema):
            self.prompts.append([dict(message) for message in prompt])
            result = super().generate(prompt, action_schema)
            return GenerationResult(result.text, {
                **result.metadata, "feedback": "provider-private-feedback",
                "api_key": "provider-secret-key",
            })

    adapters = {
        "seller": CapturingAdapter([
            '{"bad_json": true}',
            json.dumps({"action_type": "PROPOSE", "proposal_id": "e2e-3", "proposal": proposal}),
        ]),
        "buyer": CapturingAdapter([json.dumps({"action_type": "ACCEPT", "proposal_id": "e2e-3"})]),
    }

    engine = run_llm_negotiation(
        scenario, adapters, run_id="e2e-3", db_path=tmp_path / "runs.db"
    )

    action_events = [
        event for event in engine.event_logger.events
        if event.event_type == "ACTION_ATTEMPT"
    ]
    assert len(action_events) == 3
    role_prompts = {role: iter(adapter.prompts) for role, adapter in adapters.items()}
    for event in action_events:
        prompt = "\n\n".join(
            f"{message['role']}: {message['content']}"
            for message in next(role_prompts[event.actor])
        )
        assert isinstance(event.raw_output, str) and event.raw_output
        assert event.metadata["model_version"] == "mock"
        assert event.metadata["provider"] == "custom"
        assert event.metadata["prompt_template_id"] == f"{event.actor}_multi.txt"
        assert event.metadata["prompt_version"]
        assert event.metadata["prompt_hash"] == hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        assert event.metadata["prompt_length"] == len(prompt)
        assert event.metadata["prompt_tokens"] >= 1
        assert event.metadata["completion_tokens"] >= 1
        assert event.metadata["latency_ms"] >= 0
        assert len(json.dumps(event.metadata)) < 1000
        assert not {"prompt", "feedback", "api_key"} & event.metadata.keys()
    saved = load_run_from_sqlite("e2e-3", tmp_path / "runs.db")
    assert saved["events"][0]["metadata"]["model_version"] == "mock"
    prompt_rows = saved["prompts"]
    assert len(prompt_rows) == len(action_events)
    assert [row["event_id"] for row in prompt_rows] == [event.event_id for event in action_events]
    assert [row["role"] for row in prompt_rows] == [event.actor for event in action_events]
    assert prompt_rows[0]["prompt"] == adapters["seller"].prompts[0]
    assert prompt_rows[0]["action_schema"]["required"] == ["action_type"]
    assert prompt_rows[0]["output"] == action_events[0].raw_output
    assert "seller-secret-note" in json.dumps(prompt_rows[0]["prompt"])
    assert "buyer-secret-note" not in json.dumps(prompt_rows[0]["prompt"])
    seller_prompt_rows = [row for row in prompt_rows if row["role"] == "seller"]
    assert len(seller_prompt_rows) == 2
    assert seller_prompt_rows[1]["prompt"]
    assert all(message["role"] != "system" for message in seller_prompt_rows[1]["prompt"])
    assert "seller-secret-note" not in json.dumps(seller_prompt_rows[1]["prompt"])
    with sqlite3.connect(tmp_path / "runs.db") as connection:
        prompt_columns = {row[1] for row in connection.execute("PRAGMA table_info(prompts)")}
    assert prompt_columns == {"run_id", "event_id", "role", "prompt", "action_schema", "output"}
    with sqlite3.connect(tmp_path / "runs.db") as connection:
        metadata_rows = connection.execute(
            "SELECT metadata_json FROM events WHERE metadata_json IS NOT NULL"
        ).fetchall()
    assert all(len(row[0]) < 1000 for row in metadata_rows)
    stored_metadata = json.dumps(metadata_rows)
    for secret in ("seller-secret-note", "buyer-secret-note", "provider-secret-key", "provider-private-feedback"):
        assert secret not in stored_metadata
    assert replay_run("e2e-3", tmp_path / "runs.db").outcome.status == "AGREEMENT"


def test_progress_callback_publishes_only_committed_public_events(tmp_path):
    proposal = _proposal()
    proposal["decision_summary"] = "seller-only note"
    adapters = {
        "seller": MockLLMAdapter([
            '{"bad_json": true}',
            json.dumps({"action_type": "PROPOSE", "proposal_id": "e2e-1", "proposal": proposal}),
        ]),
        "buyer": MockLLMAdapter([json.dumps({"action_type": "ACCEPT", "proposal_id": "e2e-1"})]),
    }
    progress = []
    private_progress = []

    run_llm_negotiation(
        _scenario(), adapters, run_id="progress", db_path=tmp_path / "runs.db",
        progress_callback=progress.append,
        private_progress_callback=private_progress.append,
    )

    assert len(progress) == 4
    assert progress[0]["events"] == [{
        "event_type": "PLATFORM_PROMPT", "actor": "platform",
        "recipient": "seller",
        "message": "Please make the opening proposal now. Output exactly one valid JSON action.",
        "round_number": 1,
    }]
    assert [event["event_type"] for event in progress[-1]["events"] if event["event_type"].endswith("_ACTION")] == ["SELLER_ACTION", "BUYER_ACTION"]
    assert any(
        event.get("message") == "The previous action was invalid. The originating agent is retrying."
        for event in progress[1]["events"]
    )
    assert progress[-1]["events"][-1]["state_transition_summary"] == "Proposal accepted; game ended"
    assert progress[-1]["round_number"] == 1
    serialized = json.dumps(progress)
    for private_field in ("raw_output", "metadata", "validation_result", "private_decision_summary", "seller-only note"):
        assert private_field not in serialized
    public_action_events = [
        event for event in progress[-1]["events"]
        if event["event_type"] in {"SELLER_ACTION", "BUYER_ACTION"}
    ]
    assert [event["event_id"] for event in public_action_events] == [2, 4]
    assert private_progress[-1] == [{
        "event_id": 2, "actor": "seller", "decision_summary": "seller-only note",
    }]
    assert "seller-only note" not in serialized


def test_terminal_acceptance_rejection_is_not_reported_as_a_retry(tmp_path):
    adapters = {
        "seller": MockLLMAdapter([
            json.dumps({"action_type": "PROPOSE", "proposal_id": "e2e-1", "proposal": _proposal()})
        ]),
        "buyer": MockLLMAdapter([json.dumps({"action_type": "ACCEPT", "proposal_id": "e2e-1"})]),
    }
    progress = []

    engine = run_llm_negotiation(
        load_scenario("scenarios/shop_bundle.json"), adapters,
        run_id="accept-rejected", db_path=tmp_path / "runs.db",
        progress_callback=progress.append,
    )

    assert engine.state.outcome.status == "NO_DEAL"
    events = progress[-1]["events"]
    messages = [
        event["message"] for event in events if event["event_type"] == "PLATFORM_MESSAGE"
    ]
    assert (
        "The buyer's acceptance was rejected. "
        "The proposal does not meet acceptance requirements."
    ) in messages
    assert not any("previous action was invalid" in message for message in messages)
    assert any(
        event.get("state_transition_summary")
        == "Game ended: accepted proposal failed validation"
        for event in events
    )


def test_role_history_is_incremental_and_decision_summaries_stay_private(tmp_path):
    scenario = _scenario()
    scenario["private_profiles"]["seller"]["unit_cost"]["A"] = 71
    scenario["private_profiles"]["buyer"]["unit_value"]["A"] = 131
    seller_template = tmp_path / "seller.txt"
    buyer_template = tmp_path / "buyer.txt"
    seller_template.write_text("SELLER VIEW {private_constraints}", encoding="utf-8")
    buyer_template.write_text("BUYER VIEW {private_constraints}", encoding="utf-8")
    seller_offer = _proposal()
    seller_offer["decision_summary"] = "seller private strategy"
    buyer_offer = _proposal()
    buyer_offer["decision_summary"] = "buyer private strategy"
    seller_final = _proposal()
    seller_final["decision_summary"] = "seller final private strategy"

    class CapturingAdapter(MockLLMAdapter):
        def __init__(self, responses):
            super().__init__(responses)
            self.prompts = []
            self.histories = []

        def generate(self, prompt, action_schema):
            self.prompts.append([dict(message) for message in prompt])
            self.histories.append(prompt)
            return super().generate(prompt, action_schema)

    seller = CapturingAdapter([
        json.dumps({"action_type": "PROPOSE", "proposal": seller_offer}),
        json.dumps({"action_type": "COUNTER", "proposal": seller_final}),
    ])
    buyer = CapturingAdapter([
        json.dumps({"action_type": "COUNTER", "proposal": buyer_offer}),
        json.dumps({"action_type": "ACCEPT"}),
    ])

    engine = run_llm_negotiation(
        scenario,
        {"seller": seller, "buyer": buyer},
        run_id="incremental-context",
        db_path=tmp_path / "runs.db",
        seller_prompt_path=seller_template,
        buyer_prompt_path=buyer_template,
    )

    seller_instruction = seller.prompts[0][0]["content"]
    buyer_instruction = buyer.prompts[0][0]["content"]
    assert "SELLER VIEW" in seller_instruction and '"A": 71' in seller_instruction
    assert '"A": 131' not in seller_instruction
    assert "BUYER VIEW" in buyer_instruction and '"A": 131' in buyer_instruction
    assert '"A": 71' not in buyer_instruction
    assert seller.prompts[1][0]["content"] == seller_instruction
    assert [m["role"] for m in buyer.prompts[1]] == ["system", "user", "assistant", "user"]
    seller_context = json.dumps(seller.prompts[1])
    assert "buyer private strategy" not in seller_context
    assert "seller private strategy" in seller_context
    assert "proposal_id" not in seller.prompts[1][-1]["content"]
    assert "decision_summary" not in seller.prompts[1][-1]["content"]
    buyer_context = json.dumps(buyer.prompts[0])
    assert "seller private strategy" not in buyer_context
    assert "buyer private strategy" not in buyer_context
    assert "proposal_id" not in buyer_context
    assert all(
        "decision_summary" not in message["content"]
        for message in buyer.prompts[0]
        if message["role"] == "user"
    )
    for role, history in (
        ("buyer", buyer.prompts[0]), ("buyer", buyer.prompts[1]),
        ("seller", seller.prompts[0]), ("seller", seller.prompts[1]),
    ):
        assert "proposal_id" not in json.dumps(history)
        opponent_summary = "seller private strategy" if role == "buyer" else "buyer private strategy"
        assert opponent_summary not in json.dumps(history)

    def forwarded_payload(history):
        instruction = next(
            message["content"] for message in reversed(history)
            if message["role"] == "user" and "proposal" in message["content"].lower()
        )
        return json.loads(instruction.split("\n\n", 1)[1])

    buyer_counter_payload = forwarded_payload(buyer.prompts[0])
    assert buyer_counter_payload["action_type"] == "PROPOSE"
    assert buyer_counter_payload["proposal"]["terms"] == seller_offer["terms"]
    assert buyer_counter_payload["proposal"]["conditions"] == seller_offer["conditions"]
    assert buyer_counter_payload["proposal"]["effective_prices"] == {"A": 120, "B": 60}
    assert "decision_summary" not in json.dumps(buyer_counter_payload)

    seller_counter_payload = forwarded_payload(seller.prompts[1])
    buyer_echo_payload = forwarded_payload(buyer.histories[1])
    assert seller_counter_payload == buyer_echo_payload
    assert seller_counter_payload["action_type"] == "COUNTER"
    assert seller_counter_payload["proposal"]["terms"] == buyer_offer["terms"]
    assert seller_counter_payload["proposal"]["conditions"] == buyer_offer["conditions"]
    assert "decision_summary" not in json.dumps(seller_counter_payload)
    assert "seller private strategy" not in json.dumps(engine.state.public_transcript)
    assert "buyer private strategy" not in json.dumps(engine.state.public_transcript)
    assert engine.state.outcome.status == "AGREEMENT"


def test_turn_updates_include_current_remaining_rounds(tmp_path):
    scenario = _scenario()
    offer = _proposal()

    class CapturingAdapter(MockLLMAdapter):
        def __init__(self, responses):
            super().__init__(responses)
            self.prompts = []

        def generate(self, prompt, action_schema):
            self.prompts.append([dict(message) for message in prompt])
            return super().generate(prompt, action_schema)

    seller = CapturingAdapter([
        json.dumps({"action_type": "PROPOSE", "proposal": offer}),
        json.dumps({"action_type": "COUNTER", "proposal": offer}),
    ])
    buyer = CapturingAdapter([
        json.dumps({"action_type": "COUNTER", "proposal": offer}),
        json.dumps({"action_type": "ACCEPT"}),
    ])

    engine = run_llm_negotiation(
        scenario,
        {"seller": seller, "buyer": buyer},
        run_id="remaining-rounds-updates",
        db_path=tmp_path / "runs.db",
    )

    assert engine.state.outcome.status == "AGREEMENT"
    assert "Remaining rounds: 8." in seller.prompts[0][-1]["content"]
    assert "(remaining rounds: 8)" in buyer.prompts[0][-1]["content"]
    assert "(remaining rounds: 7)" in seller.prompts[1][-1]["content"]
    assert "(remaining rounds: 7)" in buyer.prompts[1][-1]["content"]
