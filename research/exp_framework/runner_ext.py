"""Extended experiment runner with info-level views and strict contract-arm guards."""

from __future__ import annotations

import hashlib
import json
import threading
import uuid
from copy import deepcopy
from pathlib import Path
from typing import Any

from bargaining_platform.engine import NegotiationEngine
from bargaining_platform.model_adapter import BaseLLMAdapter
from bargaining_platform.models import Action, GameState, Outcome, ValidationResult, validate_scenario
from bargaining_platform.prompt_builder import render_platform_instruction
from bargaining_platform.runner import (
    _MAX_INVALID_ACTION_ATTEMPTS,
    LLMAgent,
    _action_schema,
    _adapter_model_config,
    _failure_message,
    _prompt_version,
)
from bargaining_platform.storage import DEFAULT_DB_PATH, save_run_to_sqlite

from .views import (
    CONTRACT_ARMS,
    INFO_LEVELS,
    make_experiment_view,
    prompt_path_for,
    render_experiment_prompt,
)


def prepare_cell_scenario(
    base_scenario: dict,
    *,
    contract_arm: str,
    max_rounds: int | None = None,
) -> dict:
    """Return a validated scenario copy configured for the target contract arm and rounds."""
    if contract_arm not in CONTRACT_ARMS:
        raise ValueError(f"Unknown contract arm: {contract_arm}")
    scenario = deepcopy(base_scenario)
    if max_rounds is not None:
        scenario["max_rounds"] = max_rounds
    if contract_arm in {"net_bundle", "single_only"}:
        scenario["bundle_rules"]["max_discount_per_unit"] = 0
    return validate_scenario(scenario)


def experiment_action_schema(contract_arm: str) -> dict:
    """Return the JSON action schema, forbidding conditions in net_bundle/single_only."""
    if contract_arm not in CONTRACT_ARMS:
        raise ValueError(f"Unknown contract arm: {contract_arm}")
    schema = deepcopy(_action_schema())
    # Platform computes effective_prices; exposing it in schema causes models to echo stale values.
    schema["properties"]["proposal"]["properties"].pop("effective_prices", None)
    if contract_arm in {"net_bundle", "single_only"}:
        schema["properties"]["proposal"]["properties"]["conditions"]["maxItems"] = 0
    return schema


class ExperimentAgent(LLMAgent):
    """LLMAgent that initializes its system prompt using make_experiment_view."""

    def __init__(
        self,
        role: str,
        adapter: BaseLLMAdapter,
        *,
        info_level: str = "asymmetric",
        contract_arm: str = "cond_discount",
        prompt_path: str | Path | None = None,
    ):
        if info_level not in INFO_LEVELS:
            raise ValueError(f"Unknown info_level: {info_level}")
        if contract_arm not in CONTRACT_ARMS:
            raise ValueError(f"Unknown contract arm: {contract_arm}")
        self.info_level = info_level
        self.contract_arm = contract_arm
        resolved_prompt = prompt_path if prompt_path is not None else prompt_path_for(role, contract_arm)
        super().__init__(role, adapter, resolved_prompt)

    def initialize(self, state: GameState) -> None:
        view = make_experiment_view(self.role, state, self.info_level)
        view["active_proposal"] = None
        view["public_transcript"] = []
        view["remaining_rounds"] = state.max_rounds
        self.messages.append({
            "role": "system",
            "content": render_experiment_prompt(
                self.role, view, template_path=self.prompt_path
            ),
        })

    def decide(self, state: GameState, action_schema: dict):
        parsed, logged_prompt, new_messages, generated = super().decide(state, action_schema)
        if isinstance(parsed, Action) and parsed.proposal is not None:
            data = json.loads(self.messages[-1]["content"])
            data["proposal"].pop("effective_prices", None)
            self.messages[-1]["content"] = json.dumps(data)
        return parsed, logged_prompt, new_messages, generated


def _is_degenerate_condition_violation(parsed: Any, contract_arm: str) -> bool:
    """Detect non-empty conditions with discount_per_unit == 0 in no-condition arms."""
    if contract_arm not in {"net_bundle", "single_only"}:
        return False
    if not isinstance(parsed, Action) or parsed.action_type not in {"PROPOSE", "COUNTER"}:
        return False
    if parsed.proposal is None or not parsed.proposal.conditions:
        return False
    return all(cond.discount_per_unit == 0 for cond in parsed.proposal.conditions)


def _persist_run(
    db_lock: threading.Lock | None,
    *args: Any,
    **kwargs: Any,
) -> None:
    if db_lock is None:
        save_run_to_sqlite(*args, **kwargs)
    else:
        with db_lock:
            save_run_to_sqlite(*args, **kwargs)


def run_experiment_negotiation(
    scenario: dict,
    adapters: BaseLLMAdapter | dict[str, BaseLLMAdapter],
    *,
    info_level: str = "asymmetric",
    contract_arm: str = "cond_discount",
    run_id: str | None = None,
    db_path: str | Path = DEFAULT_DB_PATH,
    condition_id: str | None = None,
    seller_prompt_path: str | Path | None = None,
    buyer_prompt_path: str | Path | None = None,
    model_config: dict | None = None,
    experiment_meta: dict[str, Any] | None = None,
    db_lock: threading.Lock | None = None,
) -> NegotiationEngine:
    """Run an experiment negotiation with info-level views and replay-safe persistence."""
    if info_level not in INFO_LEVELS:
        raise ValueError(f"Unknown info_level: {info_level}")
    if contract_arm not in CONTRACT_ARMS:
        raise ValueError(f"Unknown contract arm: {contract_arm}")

    prepared_scenario = prepare_cell_scenario(scenario, contract_arm=contract_arm)
    engine = NegotiationEngine(prepared_scenario)
    run_id = run_id or f"run-{uuid.uuid4().hex}"
    engine.run_id = run_id

    role_adapters = (
        dict(adapters)
        if isinstance(adapters, dict)
        else {"seller": deepcopy(adapters), "buyer": deepcopy(adapters)}
    )
    if role_adapters["seller"] is role_adapters["buyer"]:
        role_adapters["buyer"] = deepcopy(role_adapters["buyer"])
    if role_adapters["seller"] is role_adapters["buyer"]:
        raise ValueError("Seller and buyer require independent adapters")

    agents = {
        "seller": ExperimentAgent(
            "seller",
            role_adapters["seller"],
            info_level=info_level,
            contract_arm=contract_arm,
            prompt_path=seller_prompt_path,
        ),
        "buyer": ExperimentAgent(
            "buyer",
            role_adapters["buyer"],
            info_level=info_level,
            contract_arm=contract_arm,
            prompt_path=buyer_prompt_path,
        ),
    }
    for agent in agents.values():
        agent.initialize(engine.state)

    persisted_model_config = deepcopy(model_config or {"version": None, "roles": {}})
    persisted_model_config.setdefault("roles", {})
    for role, agent in agents.items():
        role_config = persisted_model_config["roles"].setdefault(
            role, _adapter_model_config(agent.adapter)
        )
        role_config["prompt_version"] = _prompt_version(agent.prompt_path)
        agent.model_metadata = deepcopy(role_config)
    persisted_model_config["experiment_meta"] = {
        **(experiment_meta or {}),
        "info_level": info_level,
        "contract_arm": contract_arm,
        "condition_interceptions": 0,
    }

    action_schema = experiment_action_schema(contract_arm)
    prompt_records: list[dict] = []
    interception_streak = 0

    while engine.state.outcome is None:
        role = engine.state.current_actor
        agent = agents[role]
        event_count = len(engine.event_logger.events)
        try:
            prev_logged_count = agent.logged_message_count
            parsed, prompt, new_messages, generated = agent.decide(engine.state, action_schema)
            if _is_degenerate_condition_violation(parsed, contract_arm):
                persisted_model_config["experiment_meta"]["condition_interceptions"] += 1
                interception_streak += 1
                if engine.state.invalid_attempts + interception_streak >= _MAX_INVALID_ACTION_ATTEMPTS:
                    raise RuntimeError("Non-empty conditions rejected in no-condition contract arm")
                agent.logged_message_count = prev_logged_count
                agent.report_validation(
                    ValidationResult(
                        False,
                        "CONDITIONS_NOT_ALLOWED",
                        "Conditions are disabled in this protocol; set conditions to [].",
                    )
                )
                continue
        except Exception as exc:
            engine.state.outcome = Outcome("ERROR")
            error_message = _failure_message(role, exc)
            try:
                _persist_run(
                    db_lock,
                    run_id,
                    prepared_scenario,
                    engine.state.outcome,
                    engine.event_logger.events,
                    db_path,
                    condition_id=condition_id,
                    model_config=persisted_model_config,
                    error_message=error_message,
                    prompts=prompt_records,
                )
            except Exception as save_exc:
                raise RuntimeError("Could not persist failed run") from save_exc
            raise

        prompt_records.append({
            "event_id": event_count + 1,
            "role": role,
            "prompt": new_messages,
            "action_schema": action_schema,
            "output": generated.text,
        })
        result = engine.step(
            parsed,
            role=role,
            raw_output=generated.text,
            metadata={
                "role": role,
                "prompt_template_id": Path(agent.prompt_path).name,
                **{
                    key: agent.model_metadata[key]
                    for key in ("public_alias", "provider", "model_id", "prompt_version", "adapter_version")
                    if key in agent.model_metadata
                },
                "prompt_hash": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
                "prompt_length": len(prompt),
                **{
                    key: generated.metadata[key]
                    for key in (
                        "model_version",
                        "prompt_tokens",
                        "completion_tokens",
                        "reasoning_tokens",
                        "latency_ms",
                        "api_attempts",
                    )
                    if key in generated.metadata
                },
            },
        )
        if (
            isinstance(parsed, Action)
            and parsed.action_type in {"PROPOSE", "COUNTER"}
            and not isinstance(result, ValidationResult)
        ):
            public_proposal = engine.state.active_proposal.to_dict()
            public_proposal.pop("proposal_id", None)
            public_proposal.pop("decision_summary", None)
            if contract_arm in {"net_bundle", "single_only"}:
                public_proposal.pop("effective_prices", None)
            public_action = {"action_type": parsed.action_type, "proposal": public_proposal}
            remaining_rounds = max(0, engine.state.max_rounds - engine.state.round_number + 1)
            update = render_platform_instruction(public_action, remaining_rounds=remaining_rounds)
            opponent = agents["buyer" if role == "seller" else "seller"]
            opponent.messages.append({"role": "user", "content": update})

        if isinstance(result, ValidationResult) and not result.ok and engine.state.outcome is None:
            agent.report_validation(result)
            engine.state.invalid_attempts += 1
            if engine.state.invalid_attempts >= _MAX_INVALID_ACTION_ATTEMPTS:
                engine.state.outcome = Outcome("INVALID_ACTION")
                engine.event_logger.append(
                    "STATE_TRANSITION",
                    role,
                    state_transition_summary="Game ended: invalid action retry exhausted",
                    round_number=engine.state.round_number,
                )
        else:
            interception_streak = 0

    _persist_run(
        db_lock,
        run_id,
        prepared_scenario,
        engine.state.outcome,
        engine.event_logger.events,
        db_path,
        condition_id=condition_id,
        model_config=persisted_model_config,
        prompts=prompt_records,
    )
    return engine
