"""Verification tests for Stage 2 asset freeze manifest and batch configs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from bargaining_platform.provider_factory import load_model_whitelist
from research.exp_framework.batch_runner import cell_condition_id, expand_batch_cells


def test_freeze_manifest_hashes_match_disk():
    manifest_path = Path("research/configs/stage2_freeze_manifest.json")
    assert manifest_path.is_file()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    for section in ("frozen_prompts", "frozen_scenarios", "stage2_configs"):
        assert section in manifest and manifest[section]
        for name, entry in manifest[section].items():
            target = Path(entry["path"])
            assert target.is_file(), f"Missing frozen asset: {name}"
            actual_sha = hashlib.sha256(target.read_bytes()).hexdigest()
            assert actual_sha == entry["sha256"], f"SHA-256 mismatch for {name}"


def test_frozen_prompts_symmetry_invariant():
    manifest = json.loads(Path("research/configs/stage2_freeze_manifest.json").read_text(encoding="utf-8"))
    prompts = manifest["frozen_prompts"]
    for role in ("seller", "buyer"):
        w_cond = prompts[f"{role}_cond_discount.txt"]["words"]
        w_net = prompts[f"{role}_net_bundle.txt"]["words"]
        diff_ratio = abs(w_cond - w_net) / max(w_cond, w_net)
        assert diff_ratio <= 0.03, f"{role} prompt word asymmetry {diff_ratio:.4f} > 0.03"


def test_stage2_configs_expansion_and_whitelisted_models():
    whitelist = load_model_whitelist()
    enabled_aliases = {m["alias"] for m in whitelist["models"] if m.get("enabled") is True}

    full_cfg = json.loads(Path("research/configs/stage2_full_54.json").read_text(encoding="utf-8"))
    full_cells = expand_batch_cells(full_cfg)
    assert len(full_cells) == 162
    assert full_cfg["repetitions"] == 20
    full_cids = {cell_condition_id(c, full_cfg["namespace"]) for c in full_cells}
    assert len(full_cids) == 162

    cross_cfg = json.loads(Path("research/configs/stage2_crossplay.json").read_text(encoding="utf-8"))
    cross_cells = expand_batch_cells(cross_cfg)
    assert len(cross_cells) == 36
    assert cross_cfg["repetitions"] == 20
    cross_cids = {cell_condition_id(c, cross_cfg["namespace"]) for c in cross_cells}
    assert len(cross_cids) == 36

    for cell in full_cells + cross_cells:
        assert cell["seller_model"] in enabled_aliases
        assert cell["buyer_model"] in enabled_aliases

    manifest = json.loads(Path("research/configs/stage2_freeze_manifest.json").read_text(encoding="utf-8"))
    expected_params = {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False}
    assert manifest["freeze_version"] == "stage2-v5"
    assert manifest["frozen_generation_params"] == expected_params
    assert full_cfg["db_path"] == "research/runs/stage2_main_v2.db"
    assert cross_cfg["db_path"] == "research/runs/stage2_crossplay_v2.db"
    assert full_cfg["generation_params"] == expected_params
    assert cross_cfg["generation_params"] == expected_params
