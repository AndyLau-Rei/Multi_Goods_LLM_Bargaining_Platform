"""Unit and integration tests for Patch 4 LaTeX booktabs & macro exporter."""

from __future__ import annotations

import re
from pathlib import Path

from research.exp_framework.export_latex import export_latex_artifacts


def test_export_latex_artifacts_from_real_reports(tmp_path: Path):
    summary = export_latex_artifacts(tmp_path / "latex")
    macros_path = Path(summary["macros_path"])
    assert macros_path.is_file()
    macros_text = macros_path.read_text(encoding="utf-8")
    assert "\\newcommand{\\TotalRuns}{5986}" in macros_text
    assert "\\newcommand{\\QwenThinkDealRate}{0.800}" in macros_text
    assert not re.search(r"[\u4e00-\u9fff]", macros_text)

    assert len(summary["tables_written"]) == 11
    for tpath in summary["tables_written"]:
        p = Path(tpath)
        assert p.is_file()
        tex = p.read_text(encoding="utf-8")
        assert "\\toprule" in tex and "\\midrule" in tex and "\\bottomrule" in tex
        assert not re.search(r"[\u4e00-\u9fff]", tex)
