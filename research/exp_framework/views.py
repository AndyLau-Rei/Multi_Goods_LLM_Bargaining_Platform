"""Information-level views and prompt rendering for controlled bargaining experiments."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

from bargaining_platform.models import GameState, json_safe
from bargaining_platform.prompt_builder import make_private_view

INFO_LEVELS = ("asymmetric", "semi_symmetric", "symmetric")
CONTRACT_ARMS = ("cond_discount", "net_bundle", "single_only")
PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
_PROMPT_SUFFIX = {
    "cond_discount": "cond_discount",
    "net_bundle": "net_bundle",
    "single_only": "single",
}


def _prompt_json(value: object) -> str:
    return json.dumps(json_safe(deepcopy(value)), indent=2, sort_keys=True)


def prompt_path_for(role: str, contract_arm: str) -> Path:
    if role not in {"seller", "buyer"}:
        raise ValueError(f"Unknown negotiation role: {role}")
    if contract_arm not in CONTRACT_ARMS:
        raise ValueError(f"Unknown contract arm: {contract_arm}")
    return PROMPTS_DIR / f"{role}_{_PROMPT_SUFFIX[contract_arm]}.txt"


def make_experiment_view(role: str, state: GameState, info_level: str = "asymmetric") -> dict:
    """Build a role-scoped view with explicit public rules and controlled info disclosure."""
    if info_level not in INFO_LEVELS:
        raise ValueError(f"Unknown info_level: {info_level}")

    view = make_private_view(role, state)
    view["info_level"] = info_level
    view["public_rules"] = {
        "max_quantity": deepcopy(state.legal_ranges["max_quantity"]),
        "bundle_rules": deepcopy(state.bundle_rules),
    }

    seller = state.private_profiles["seller"]
    buyer = state.private_profiles["buyer"]
    if info_level == "asymmetric":
        disclosed: dict = {}
    elif info_level == "semi_symmetric":
        disclosed = {
            "public_unit_economics": {
                "seller_unit_cost": deepcopy(seller["unit_cost"]),
                "buyer_unit_value": deepcopy(buyer["unit_value"]),
            }
        }
    else:  # symmetric
        if role == "seller":
            disclosed = {
                "opponent_profile": {
                    "unit_value": deepcopy(buyer["unit_value"]),
                    "budget": deepcopy(buyer["budget"]),
                    "reservation_utility": deepcopy(buyer["reservation_utility"]),
                }
            }
        else:
            disclosed = {
                "opponent_profile": {
                    "unit_cost": deepcopy(seller["unit_cost"]),
                    "reservation_utility": deepcopy(seller["reservation_utility"]),
                }
            }
    view["disclosed_info"] = disclosed
    return view


def render_experiment_prompt(
    role: str,
    view: dict,
    *,
    contract_arm: str | None = None,
    template_path: str | Path | None = None,
) -> str:
    """Render an experiment prompt template from a view built by make_experiment_view."""
    if role not in {"seller", "buyer"}:
        raise ValueError(f"Unknown negotiation role: {role}")
    if not isinstance(view, dict) or view.get("role") != role:
        raise ValueError("Private view does not match the requested role")

    if template_path is not None:
        selected = Path(template_path)
    elif contract_arm is not None:
        selected = prompt_path_for(role, contract_arm)
    else:
        raise ValueError("Either contract_arm or template_path must be provided")

    if not selected.is_file():
        raise FileNotFoundError(f"Prompt template not found: {selected}")

    disclosed = view.get("disclosed_info")
    disclosed_text = (
        "None (opponent parameters are private)."
        if not disclosed
        else _prompt_json(disclosed)
    )
    action_schema = {
        "action_type": "PROPOSE | COUNTER | ACCEPT | WALK_AWAY",
        "proposal": "price/package object for PROPOSE/COUNTER, otherwise null",
    }
    return selected.read_text(encoding="utf-8").format(
        private_constraints=_prompt_json(view.get("private_profile", {})),
        disclosed_info=disclosed_text,
        catalog=_prompt_json(view.get("catalog", [])),
        public_rules=_prompt_json(view.get("public_rules", {})),
        remaining_rounds=view.get("remaining_rounds"),
        active_proposal=_prompt_json(view.get("active_proposal")),
        action_schema=_prompt_json(action_schema),
    )
