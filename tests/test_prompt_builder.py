import json

import pytest

from bargaining_platform.engine import NegotiationEngine
from bargaining_platform.prompt_builder import make_private_view, render_prompt
from bargaining_platform.scenario import load_scenario


def _views():
    engine = NegotiationEngine(load_scenario("scenarios/test_scenario.json"))
    return (
        make_private_view("seller", engine.state),
        make_private_view("buyer", engine.state),
    )


@pytest.mark.parametrize(
    ("role", "visible_field", "visible_value", "hidden_values"),
    [
        (
            "seller",
            "unit_cost",
            "70",
            ("130", "unit_value"),
        ),
        (
            "buyer",
            "unit_value",
            "130",
            ("70", "unit_cost"),
        ),
    ],
)
def test_role_prompt_generation(
    role, visible_field, visible_value, hidden_values
):
    seller_view, buyer_view = _views()
    prompt = render_prompt(role, seller_view if role == "seller" else buyer_view)

    assert f"You are the {role}" in prompt
    assert f"maximize {role} utility:" in prompt
    assert visible_field in prompt
    assert visible_value in prompt
    for hidden in hidden_values:
        assert hidden not in prompt


def test_prompt_includes_json_instructions():
    _, buyer_view = _views()

    prompt = render_prompt("buyer", buyer_view)

    assert "Return exactly one JSON object" in prompt
    for action_type in ("PROPOSE", "COUNTER", "ACCEPT", "WALK_AWAY"):
        assert action_type in prompt
    assert '"action_type"' in prompt
    assert "proposal_id" not in prompt
    assert "proposal to null" in prompt


def test_model_facing_schema_and_private_view_omit_proposal_ids():
    from bargaining_platform.runner import _action_schema
    from bargaining_platform.validator import _CONDITION_KEYS, _TERM_KEYS

    engine = NegotiationEngine(load_scenario("scenarios/test_scenario.json"))
    proposal = {
        "proposal_id": "internal-1",
        "terms": [{
            "type": "purchase", "item_id": "A", "quantity": 1,
            "unit_price": 100, "unit": "piece",
        }],
        "conditions": [],
        "decision_summary": "private",
        "effective_prices": {"A": 100},
    }
    engine.step(
        json.dumps({"action_type": "PROPOSE", "proposal": proposal}),
        role="seller",
    )
    view = make_private_view("buyer", engine.state)
    schema = _action_schema()

    assert "proposal_id" not in json.dumps(schema)
    assert schema["properties"]["proposal"]["additionalProperties"] is False
    assert "proposal_id" not in json.dumps(view)
    proposal_props = schema["properties"]["proposal"]["properties"]
    assert set(proposal_props["terms"]["items"]["properties"]) == _TERM_KEYS
    assert set(proposal_props["terms"]["items"]["required"]) == _TERM_KEYS
    assert set(proposal_props["conditions"]["items"]["properties"]) == _CONDITION_KEYS
    assert set(proposal_props["conditions"]["items"]["required"]) == _CONDITION_KEYS


@pytest.mark.parametrize(
    "template",
    [
        "prompts/seller_single.txt",
        "prompts/buyer_single.txt",
        "prompts/seller_multi.txt",
        "prompts/buyer_multi.txt",
    ],
)
def test_active_prompt_templates_never_mention_proposal_ids(template):
    seller_view, buyer_view = _views()
    role = "seller" if "seller" in template else "buyer"
    view = seller_view if role == "seller" else buyer_view

    assert "proposal_id" not in render_prompt(role, view, template_path=template)


def test_custom_prompt_template():
    seller_view, _ = _views()

    prompt = render_prompt("seller", seller_view, template_path="prompts/test_prompt.txt")

    assert prompt.startswith("TEST PROMPT\n")
    assert f"Remaining rounds: {seller_view['remaining_rounds']}" in prompt
    assert '"unit_cost"' in prompt
    assert '"unit_value"' not in prompt


def test_default_prompt_template_remains_available():
    seller_view, _ = _views()

    prompt = render_prompt("seller", seller_view)

    assert "package of multiple catalog products" in prompt
    assert '"discount_if_item_in_bundle"' in prompt
    assert "minimum_required_quantity" in prompt


@pytest.mark.parametrize(
    "template",
    [
        "prompts/seller_single.txt",
        "prompts/buyer_single.txt",
        "prompts/seller_multi.txt",
        "prompts/buyer_multi.txt",
    ],
)
def test_prompt_templates_guide_percentage_reasoning_with_absolute_prices(template):
    seller_view, buyer_view = _views()
    role = "seller" if "seller" in template else "buyer"
    view = seller_view if role == "seller" else buyer_view

    prompt = render_prompt(role, view, template_path=template)

    assert "Think in percentages, quote absolute prices." in prompt
    assert "private reasoning only" in prompt
    assert "concrete unit_price" in prompt
    assert "as percentages" in prompt
