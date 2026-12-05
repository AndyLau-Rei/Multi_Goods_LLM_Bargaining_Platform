"""Load and validate the six base research scenarios."""

from pathlib import Path

from bargaining_platform.scenario import load_scenario

SCENARIOS_DIR = Path(__file__).resolve().parent.parent / "scenarios"
SCENARIO_NAMES = (
    "wide_zopa_multi",
    "wide_zopa_single",
    "impasse_multi",
    "impasse_single",
    "trap_multi",
    "trap_single",
)


def scenario_path(name: str) -> Path:
    if name not in SCENARIO_NAMES:
        raise ValueError(f"Unknown research scenario: {name}")
    return SCENARIOS_DIR / f"{name}.json"


def load_research_scenario(name: str) -> dict:
    return load_scenario(str(scenario_path(name)))


def load_all_scenarios() -> dict[str, dict]:
    return {name: load_research_scenario(name) for name in SCENARIO_NAMES}
