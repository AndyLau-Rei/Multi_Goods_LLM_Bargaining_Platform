"""Tests for Patch 2 reasoning-mode diagnostic slice config and report."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from bargaining_platform.model_adapter import MockLLMAdapter
from bargaining_platform.provider_factory import load_model_whitelist
from research.exp_framework.batch_runner import expand_batch_cells
from research.exp_framework.runner_ext import prepare_cell_scenario, run_experiment_negotiation
from research.exp_framework.scenarios import load_research_scenario
from research.exp_framework.stage2_reasoning_report import generate_reasoning_report


def _prop(qa: int, qb: int, pa: int, pb: int) -> str:
    terms = [{"type": "purchase", "item_id": "A", "quantity": qa, "unit_price": pa, "unit": "piece"}]
    if qb > 0:
        terms.append({"type": "purchase", "item_id": "B", "quantity": qb, "unit_price": pb, "unit": "piece"})
    return json.dumps({
        "action_type": "PROPOSE",
        "proposal": {"terms": terms, "conditions": [], "decision_summary": "test"},
    })


def _accept() -> str:
    return json.dumps({"action_type": "ACCEPT", "proposal": None})


def test_reasoning_slice_config_expands_to_16_whitelisted_cells():
    cfg = json.loads(Path("research/configs/stage2_reasoning_slice.json").read_text(encoding="utf-8"))
    cells = expand_batch_cells(cfg)
    assert len(cells) == 16
    enabled = {m["alias"] for m in load_model_whitelist()["models"] if m.get("enabled") is True}
    for c in cells:
        assert c["seller_model"] in enabled
        assert c["buyer_model"] in enabled
        assert c["generation_params"]["enable_thinking"] is True


def test_generate_reasoning_report_synthetic(tmp_path: Path):
    bl_db = tmp_path / "baseline.db"
    sl_db = tmp_path / "slice.db"
    out_dir = tmp_path / "out"
    imp = load_research_scenario("impasse_multi")

    mc_bl = {"version": "1", "roles": {"seller": {"public_alias": "Qwen3.8-flash"}, "buyer": {"public_alias": "Qwen3.8-flash"}}}
    run_experiment_negotiation(
        prepare_cell_scenario(imp, contract_arm="net_bundle", max_rounds=8),
        {"seller": MockLLMAdapter([_prop(3, 4, 110, 40)]), "buyer": MockLLMAdapter([_accept()])},
        info_level="asymmetric", contract_arm="net_bundle", run_id="bl-1", db_path=bl_db, model_config=mc_bl,
        experiment_meta={"zopa": "impasse", "max_rounds": 8, "generation_params": {"enable_thinking": False}},
    )

    mc_sl = {"version": "1", "roles": {"seller": {"public_alias": "Qwen3.8-flash"}, "buyer": {"public_alias": "Qwen3.8-flash"}}}
    run_experiment_negotiation(
        prepare_cell_scenario(imp, contract_arm="net_bundle", max_rounds=8),
        {"seller": MockLLMAdapter([_prop(3, 4, 110, 40)]), "buyer": MockLLMAdapter([_accept()])},
        info_level="asymmetric", contract_arm="net_bundle", run_id="sl-1", db_path=sl_db, model_config=mc_sl,
        experiment_meta={"zopa": "impasse", "max_rounds": 8, "generation_params": {"enable_thinking": True}},
    )

    summary = generate_reasoning_report(sl_db, bl_db, out_dir)
    assert summary["arms"] == 2
    md = (out_dir / "reasoning_slice_report.md").read_text(encoding="utf-8")
    assert not re.search(r"[\u4e00-\u9fff]", md)
    with (out_dir / "reasoning_slice_comparison.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert {r["arm"] for r in rows} == {"Qwen3.8-flash (thinking=false)", "Qwen3.8-flash (thinking=true)"}
