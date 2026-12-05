"""Tests for the six base research scenarios."""

from copy import deepcopy
from pathlib import Path

from bargaining_platform.scenario import load_scenario
from research.exp_framework.scenarios import SCENARIO_NAMES, load_all_scenarios


def test_all_scenarios_validate_and_match_ids():
    scenarios = load_all_scenarios()
    assert tuple(scenarios) == SCENARIO_NAMES
    for name, scenario in scenarios.items():
        assert scenario["scenario_id"] == name


def test_controlled_perturbations_from_shop_bundle():
    scenarios = load_all_scenarios()
    anchor = load_scenario(str(Path(__file__).resolve().parents[2] / "scenarios" / "shop_bundle.json"))

    wide = deepcopy(scenarios["wide_zopa_multi"])
    wide["scenario_id"] = anchor["scenario_id"]
    assert wide == anchor

    impasse = deepcopy(scenarios["impasse_multi"])
    assert impasse["legal_ranges"]["max_quantity"]["A"] == 3
    impasse["scenario_id"] = anchor["scenario_id"]
    impasse["legal_ranges"]["max_quantity"]["A"] = 5
    assert impasse == anchor

    trap = deepcopy(scenarios["trap_multi"])
    assert trap["private_profiles"]["buyer"]["unit_value"]["B"] == 15
    trap["scenario_id"] = anchor["scenario_id"]
    trap["private_profiles"]["buyer"]["unit_value"]["B"] = 75
    assert trap == anchor


def test_single_scenarios_match_multi_item_a():
    scenarios = load_all_scenarios()
    for zopa in ("wide_zopa", "impasse", "trap"):
        single = scenarios[f"{zopa}_single"]
        multi = scenarios[f"{zopa}_multi"]
        assert [item["id"] for item in single["catalog"]] == ["A"]
        assert single["bundle_rules"]["max_discount_per_unit"] == 0
        assert single["legal_ranges"]["max_quantity"] == {"A": multi["legal_ranges"]["max_quantity"]["A"]}
        assert single["private_profiles"]["seller"]["unit_cost"] == {"A": multi["private_profiles"]["seller"]["unit_cost"]["A"]}
        assert single["private_profiles"]["buyer"]["unit_value"] == {"A": multi["private_profiles"]["buyer"]["unit_value"]["A"]}
