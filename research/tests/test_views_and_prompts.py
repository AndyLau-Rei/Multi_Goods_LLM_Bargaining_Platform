"""Unit tests for research/exp_framework/views.py and D1/D3 prompt templates."""

from __future__ import annotations

import pytest

from bargaining_platform.models import GameState, Proposal, Term
from research.exp_framework.scenarios import load_all_scenarios
from research.exp_framework.views import (
    INFO_LEVELS,
    make_experiment_view,
    prompt_path_for,
    render_experiment_prompt,
)

_PLACEHOLDERS = (
    "{private_constraints}",
    "{disclosed_info}",
    "{catalog}",
    "{public_rules}",
    "{remaining_rounds}",
    "{active_proposal}",
    "{action_schema}",
)


def _sentinel_state() -> GameState:
    active = Proposal(
        proposal_id="prop-secret-1",
        terms=[Term(type="purchase", item_id="A", quantity=2, unit_price=900, unit="piece")],
        conditions=[],
        decision_summary="SECRET_OPPONENT_NOTE",
        effective_prices={"A": 900},
    )
    transcript = [
        {
            "action_type": "PROPOSE",
            "proposal_id": "prop-secret-0",
            "proposal": {
                "proposal_id": "prop-secret-0",
                "terms": [{"type": "purchase", "item_id": "A", "quantity": 2, "unit_price": 950, "unit": "piece"}],
                "conditions": [],
                "decision_summary": "SECRET_TRANSCRIPT_NOTE",
                "effective_prices": {"A": 950},
            },
        }
    ]
    return GameState(
        current_actor="buyer",
        round_number=2,
        active_proposal=active,
        public_transcript=transcript,
        catalog=[
            {"id": "A", "type": "product", "unit": "piece", "seller_stock": 20},
            {"id": "B", "type": "product", "unit": "piece", "seller_stock": 20},
        ],
        private_profiles={
            "seller": {
                "unit_cost": {"A": 711, "B": 355},
                "reservation_utility": 54321,
                "allowed_actions": ["PROPOSE", "COUNTER", "ACCEPT", "WALK_AWAY"],
            },
            "buyer": {
                "unit_value": {"A": 1311, "B": 755},
                "budget": 98765,
                "reservation_utility": 43210,
                "allowed_actions": ["ACCEPT", "COUNTER", "WALK_AWAY"],
            },
        },
        max_rounds=8,
        legal_ranges={"max_quantity": {"A": 5, "B": 5}},
        bundle_rules={"max_discount_per_unit": 30, "allowed_condition_types": ["discount_if_item_in_bundle"]},
    )


def test_privacy_isolation_and_public_rules_across_info_levels():
    state = _sentinel_state()
    for info_level in INFO_LEVELS:
        for role in ("seller", "buyer"):
            view = make_experiment_view(role, state, info_level)
            prompt = render_experiment_prompt(role, view, contract_arm="cond_discount")

            for secret in ("SECRET_OPPONENT_NOTE", "SECRET_TRANSCRIPT_NOTE", "prop-secret-1", "prop-secret-0"):
                assert secret not in str(view)
                assert secret not in prompt

            assert "max_quantity" in prompt
            assert "bundle_rules" in prompt

            if info_level == "asymmetric":
                assert view["disclosed_info"] == {}
                if role == "seller":
                    for val in ("98765", "43210", "1311", "755"):
                        assert val not in prompt
                else:
                    for val in ("54321", "711", "355"):
                        assert val not in prompt
            elif info_level == "semi_symmetric":
                for val in ("711", "355", "1311", "755"):
                    assert val in prompt
                if role == "seller":
                    assert "98765" not in prompt
                    assert "43210" not in prompt
                else:
                    assert "54321" not in prompt
            else:  # symmetric
                if role == "seller":
                    for val in ("98765", "43210", "1311", "755"):
                        assert val in prompt
                else:
                    for val in ("54321", "711", "355"):
                        assert val in prompt


def test_d1_prompt_symmetry_for_cond_discount_and_net_bundle():
    for role in ("seller", "buyer"):
        t_cond = prompt_path_for(role, "cond_discount").read_text(encoding="utf-8")
        t_net = prompt_path_for(role, "net_bundle").read_text(encoding="utf-8")

        p_cond = t_cond.split("\n\n")
        p_net = t_net.split("\n\n")
        assert len(p_cond) == len(p_net)

        diffs = [i for i, (a, b) in enumerate(zip(p_cond, p_net)) if a != b]
        assert len(diffs) == 1
        assert p_cond[diffs[0]].startswith("Contract syntax:")
        assert p_net[diffs[0]].startswith("Contract syntax:")

        w_cond = len(t_cond.split())
        w_net = len(t_net.split())
        assert abs(w_cond - w_net) / max(w_cond, w_net) <= 0.03


def test_all_scenarios_render_cleanly_without_leftover_placeholders():
    for name, scenario in load_all_scenarios().items():
        state = GameState(
            current_actor=scenario["starting_role"],
            round_number=1,
            catalog=scenario["catalog"],
            private_profiles=scenario["private_profiles"],
            max_rounds=scenario["max_rounds"],
            legal_ranges=scenario["legal_ranges"],
            bundle_rules=scenario["bundle_rules"],
        )
        arms = ("single_only",) if name.endswith("_single") else ("cond_discount", "net_bundle")
        for info_level in INFO_LEVELS:
            for role in ("seller", "buyer"):
                view = make_experiment_view(role, state, info_level)
                for arm in arms:
                    rendered = render_experiment_prompt(role, view, contract_arm=arm)
                    for token in _PLACEHOLDERS:
                        assert token not in rendered


def test_view_and_prompt_validation_errors():
    state = _sentinel_state()
    with pytest.raises(ValueError):
        make_experiment_view("seller", state, "invalid_level")
    with pytest.raises(ValueError):
        prompt_path_for("seller", "invalid_arm")
    with pytest.raises(ValueError):
        prompt_path_for("mediator", "cond_discount")

    view = make_experiment_view("seller", state, "asymmetric")
    with pytest.raises(ValueError):
        render_experiment_prompt("buyer", view, contract_arm="cond_discount")
    with pytest.raises(ValueError):
        render_experiment_prompt("seller", view)
