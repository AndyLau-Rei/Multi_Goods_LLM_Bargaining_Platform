"""FastAPI facade for the bargaining engine."""

from __future__ import annotations

import hashlib
import logging
import os
import uuid
from copy import deepcopy
from hmac import compare_digest
from pathlib import Path
from threading import Lock
from typing import Any, Literal

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict

from .experiments import condition_id_for
from .metrics import calculate_metrics
from .prompt_builder import default_prompt_path, make_private_view, render_prompt
from .public_events import public_events as build_public_events
from .provider_factory import (
    available_models,
    create_role_adapters,
    normalize_generation_params,
    resolve_models,
    resolve_role_generation_params,
)
from .runner import run_llm_negotiation
from .scenario import load_scenario
from .storage import DEFAULT_DB_PATH, load_run_from_sqlite, replay_run, save_run_to_sqlite


app = FastAPI(title="Bargaining Platform API", version="0.1.0")
_STATIC_DIR = Path(__file__).with_name("static")
app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")

_START_ERROR_MESSAGES = {
    "UNKNOWN_MODEL": (
        "The selected model is not in the model whitelist. "
        "Reload the page and choose one of the listed models."
    ),
    "MODEL_DISABLED": (
        "The selected model is disabled in bargaining_platform/model_whitelist.v1.json."
    ),
    "MISSING_API_KEY": (
        "No LLM API key is configured. Set SELLER_LLM_API_KEY and BUYER_LLM_API_KEY "
        "(or a shared LLM_API_KEY) in the server environment and restart the server."
    ),
    "UNKNOWN_PROMPT": (
        "The selected prompt file is not available for this role. "
        "Reload the page and choose one of the listed templates."
    ),
    "INVALID_PROMPT": (
        "The selected prompt template is invalid: it cannot be rendered with the "
        "required placeholders. Check the template contents."
    ),
    "INVALID_SCENARIO": (
        "The scenario could not be loaded: the file is missing, outside the scenarios "
        "directory, or failed validation."
    ),
    "INVALID_GENERATION_PARAMS": (
        "Invalid model parameters. Temperature must be between 0 and 2, max_tokens "
        "must be an integer between 1 and 32768, and enable_thinking must be a boolean."
    ),
    "UNSUPPORTED_THINKING_MODE": (
        "Thinking mode cannot be enabled for one or both selected models. Choose "
        "models that support thinking or set Thinking to Off / Model default."
    ),
}
_MAX_ERROR_MESSAGE = 500


class RunStartError(Exception):
    """A start-up failure with a code and message safe to show in the viewer."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@app.exception_handler(RunStartError)
async def run_start_error(_request: Request, exc: RunStartError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": exc.code, "message": exc.message})


def _error_text(error: Exception) -> str:
    """Collapse an exception into one short, whitespace-normalized line."""
    detail = " ".join((str(error) or type(error).__name__).split())
    return detail[:_MAX_ERROR_MESSAGE]


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """Avoid echoing request values, which may contain a mistakenly supplied secret."""
    errors = [
        {key: value for key, value in error.items() if key != "input"}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})

# shortcut: progress lives in one API worker, use shared storage for multi-worker serving.
_active_runs: dict[str, dict[str, Any]] = {}
_active_runs_lock = Lock()
_logger = logging.getLogger(__name__)
_SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios"

_PUBLIC_METRIC_FIELDS = {
    "run_count",
    "agreement_count",
    "no_deal_count",
    "timeout_count",
    "walk_away_count",
    "invalid_action_count",
    "agreement_rate",
    "no_deal_rate",
    "timeout_rate",
    "walk_away_rate",
    "invalid_action_rate",
    "average_rounds",
    "bundle_frequency",
    "average_discount_size",
    "average_retries",
    "buyer_surplus_share",
    "price_to_value_ratio",
    "trade_efficiency",
}


@app.get("/", response_class=HTMLResponse)
def viewer() -> str:
    return (_STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/models")
def models() -> dict[str, Any]:
    """List enabled public aliases without returning private provider settings."""
    return available_models()


def _prompt_choices(role: str) -> list[str]:
    return sorted(
        path.name
        for path in default_prompt_path(role).parent.glob(f"{role}_*.txt")
        if path.is_file()
    )


@app.get("/prompts")
def prompts() -> dict[str, Any]:
    return {
        "seller": _prompt_choices("seller"),
        "buyer": _prompt_choices("buyer"),
        "defaults": {role: default_prompt_path(role).name for role in ("seller", "buyer")},
    }


@app.get("/scenarios")
def scenarios() -> list[dict[str, str]]:
    """List scenario files available to the local viewer."""
    items = []
    for path in sorted(_SCENARIO_DIR.glob("*.json")):
        try:
            items.append({"id": f"scenarios/{path.name}", "name": load_scenario(str(path))["scenario_id"]})
        except ValueError:
            _logger.warning("Skipping invalid scenario file: %s", path.name)
    return items


def _scenario_path(scenario_id: str) -> Path:
    """Resolve a requested scenario inside the repository scenario directory."""
    requested = Path(scenario_id)
    if requested.is_absolute():
        raise ValueError("INVALID_SCENARIO")
    candidate = (Path(__file__).resolve().parent.parent / requested).resolve()
    try:
        candidate.relative_to(_SCENARIO_DIR.resolve())
    except ValueError as exc:
        raise ValueError("INVALID_SCENARIO") from exc
    if candidate.suffix.lower() != ".json" or not candidate.is_file():
        raise ValueError("INVALID_SCENARIO")
    return candidate


class RunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scenario_id: str
    seller_model: str | None = None
    buyer_model: str | None = None
    seller_prompt: str | None = None
    buyer_prompt: str | None = None
    temperature: Any = None
    max_tokens: Any = None
    enable_thinking: Any = None


_SAFE_GENERATION_PARAM_KEYS = ("temperature", "max_tokens", "enable_thinking")


def _request_generation_params(request: RunRequest) -> dict[str, Any]:
    return normalize_generation_params({
        "temperature": request.temperature,
        "max_tokens": request.max_tokens,
        "enable_thinking": request.enable_thinking,
    })


def _public_generation_params(
    model_config: dict[str, Any] | None,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    if not isinstance(model_config, dict):
        return {}, {}
    raw_requested = model_config.get("generation_params")
    requested = (
        {
            key: raw_requested[key]
            for key in _SAFE_GENERATION_PARAM_KEYS
            if key in raw_requested
        }
        if isinstance(raw_requested, dict)
        else {}
    )
    by_role: dict[str, dict[str, Any]] = {}
    roles = model_config.get("roles")
    if isinstance(roles, dict):
        for role in ("seller", "buyer"):
            role_cfg = roles.get(role)
            if isinstance(role_cfg, dict) and isinstance(role_cfg.get("generation_params"), dict):
                filtered = {
                    key: role_cfg["generation_params"][key]
                    for key in _SAFE_GENERATION_PARAM_KEYS
                    if key in role_cfg["generation_params"]
                }
                if filtered:
                    by_role[role] = filtered
    return requested, by_role


def _db_path() -> Path:
    """Allow deployments and tests to select a database without changing the API shape."""
    return Path(os.getenv("BARGAINING_DB_PATH", str(DEFAULT_DB_PATH)))


def _public_metrics(metrics: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Keep raw role utility totals out of unauthenticated status while exposing normalized viewer ratios for local analysis."""
    return {
        condition: {
            key: value
            for key, value in values.items()
            if key in _PUBLIC_METRIC_FIELDS
        }
        for condition, values in metrics.items()
        if isinstance(values, dict)
    }


def _aggregate_value(metrics: dict[str, Any]) -> dict[str, Any]:
    """Return the single aggregate for a run- or condition-filtered query."""
    return next(iter(_public_metrics(metrics).values()), {})


def _condition_metrics(db_path: Path, condition_id: str | None) -> dict[str, Any]:
    """Return the public aggregate for one condition, if known."""
    if not condition_id:
        return {}
    return _aggregate_value(calculate_metrics(db_path, condition_id=condition_id))


def _web_condition_id(
    request: "RunRequest",
    models: dict,
    prompt_paths: dict[str, Path],
    generation_params: dict[str, Any] | None = None,
) -> str:
    """Group web-started runs by scenario, models, prompt contents, and hyperparameters."""
    variation = {
        "scenario_id": request.scenario_id,
        "seller_model": models["seller"]["alias"],
        "buyer_model": models["buyer"]["alias"],
        "prompts": {
            role: {
                "name": path.name,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
            for role, path in prompt_paths.items()
        },
    }
    if generation_params:
        variation["generation_params"] = dict(generation_params)
    return condition_id_for(variation, namespace="web")


def _run_in_background(
    run_id: str,
    scenario: dict,
    adapters: dict,
    model_config: dict,
    db_path: Path,
    seller_prompt: str | None = None,
    buyer_prompt: str | None = None,
    condition_id: str | None = None,
) -> None:
    try:
        def publish(progress: dict) -> None:
            with _active_runs_lock:
                active = _active_runs[run_id]
                active["round_number"] = progress["round_number"]
                active["events"] = progress["events"]

        def publish_private(summaries: list[dict]) -> None:
            with _active_runs_lock:
                _active_runs[run_id]["private_summaries"] = summaries

        run_llm_negotiation(
            scenario,
            adapters,
            run_id=run_id,
            db_path=db_path,
            condition_id=condition_id,
            progress_callback=publish,
            private_progress_callback=publish_private,
            model_config=model_config,
            seller_prompt_path=(
                default_prompt_path("seller").parent / seller_prompt if seller_prompt else None
            ),
            buyer_prompt_path=(
                default_prompt_path("buyer").parent / buyer_prompt if buyer_prompt else None
            ),
        )
    except Exception as exc:
        _logger.exception("Background negotiation failed for run %s", run_id)
        error_message = _error_text(exc)
        persisted = False
        try:
            load_run_from_sqlite(run_id, db_path)
            persisted = True
        except KeyError:
            try:
                save_run_to_sqlite(
                    run_id, scenario, {"status": "ERROR"}, (), db_path,
                    condition_id=condition_id,
                    model_config=model_config,
                    error_message=error_message,
                )
                persisted = True
            except Exception:
                _logger.exception("Could not persist failure for run %s", run_id)
        except Exception:
            _logger.exception("Could not persist failure for run %s", run_id)
        with _active_runs_lock:
            if persisted:
                _active_runs.pop(run_id, None)
            else:
                active = _active_runs.get(run_id)
                if active is not None:
                    active["status"] = "ERROR"
                    active["error"] = error_message
    else:
        # The saved run is readable before the in-memory copy disappears.
        with _active_runs_lock:
            del _active_runs[run_id]


@app.post("/runs", status_code=202)
def start_run(request: RunRequest, background_tasks: BackgroundTasks) -> dict[str, str]:
    """Schedule one negotiation and return its run ID immediately."""
    try:
        scenario = load_scenario(str(_scenario_path(request.scenario_id)))
        prompt_paths: dict[str, Path] = {}
        for role in ("seller", "buyer"):
            selected = getattr(request, f"{role}_prompt")
            if selected is not None and selected not in _prompt_choices(role):
                raise ValueError("UNKNOWN_PROMPT")
            prompt_path = default_prompt_path(role)
            if selected is not None:
                prompt_path = prompt_path.parent / selected
            try:
                render_prompt(role, {"role": role, "remaining_rounds": scenario["max_rounds"]}, prompt_path)
            except (OSError, KeyError, ValueError, IndexError, AttributeError) as exc:
                raise ValueError("INVALID_PROMPT") from exc
            prompt_paths[role] = prompt_path
        generation_params = _request_generation_params(request)
        models, version = resolve_models(request.seller_model, request.buyer_model)
        effective_by_role = {
            role: resolve_role_generation_params(model, generation_params)
            for role, model in models.items()
        }
        if generation_params:
            adapters, model_config = create_role_adapters(
                models, version, generation_params=generation_params
            )
        else:
            adapters, model_config = create_role_adapters(models, version)
        condition_id = _web_condition_id(request, models, prompt_paths, generation_params)
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        code = str(exc) if isinstance(exc, ValueError) and str(exc) in _START_ERROR_MESSAGES else None
        if code is None:
            _logger.exception("Run could not be started")
            raise RunStartError(
                "RUN_START_FAILED", f"Run could not be started: {_error_text(exc)}"
            ) from exc
        raise RunStartError(code, _START_ERROR_MESSAGES[code]) from exc
    public_params, public_role_params = _public_generation_params(model_config)
    if generation_params and not public_params:
        public_params = dict(generation_params)
        public_role_params = {role: dict(params) for role, params in effective_by_role.items()}
    run_id = f"run-{uuid.uuid4().hex}"
    with _active_runs_lock:
        _active_runs[run_id] = {
            "status": "IN_PROGRESS", "round_number": 1, "events": [],
            "private_summaries": [], "condition_id": condition_id,
            "generation_params": public_params,
            "role_generation_params": public_role_params,
        }
    background_tasks.add_task(
        _run_in_background,
        run_id,
        scenario,
        adapters,
        model_config,
        _db_path(),
        request.seller_prompt,
        request.buyer_prompt,
        condition_id,
    )
    return {"run_id": run_id}


@app.get("/runs/{run_id}/status")
def run_status(run_id: str) -> dict[str, Any]:
    with _active_runs_lock:
        active = _active_runs.get(run_id)
        snapshot = (
            (
                active["status"],
                active["round_number"],
                active.get("error"),
                active.get("condition_id"),
                deepcopy(active.get("generation_params") or {}),
                deepcopy(active.get("role_generation_params") or {}),
            )
            if active is not None
            else None
        )
    if snapshot is not None:
        status, round_number, error, condition_id, generation_params, role_generation_params = snapshot
        return {
            "run_id": run_id,
            "status": status,
            "round": round_number,
            "error": error,
            "outcome": {"status": status} if status != "IN_PROGRESS" else None,
            "condition_id": condition_id,
            "generation_params": generation_params,
            "role_generation_params": role_generation_params,
            "run_metrics": {},
            "condition_metrics": _condition_metrics(_db_path(), condition_id),
            "metrics": {},
        }
    try:
        run = load_run_from_sqlite(run_id, _db_path())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    outcome = run["outcome"] or {}
    public_outcome = {
        key: value for key, value in outcome.items() if key != "utility_metrics"
    }
    generation_params, role_generation_params = _public_generation_params(run.get("model_config"))
    run_metrics = _aggregate_value(calculate_metrics(_db_path(), run_id=run_id))
    return {
        "run_id": run_id,
        "status": public_outcome.get("status"),
        "error": run.get("error_message"),
        "outcome": public_outcome,
        "condition_id": run.get("condition_id"),
        "generation_params": generation_params,
        "role_generation_params": role_generation_params,
        "run_metrics": run_metrics,
        "condition_metrics": _condition_metrics(_db_path(), run.get("condition_id")),
        "metrics": run_metrics,
    }


@app.get("/runs/{run_id}/events")
def run_events(run_id: str) -> dict[str, Any]:
    """Return the public viewer event format."""
    with _active_runs_lock:
        active = _active_runs.get(run_id)
        if active is not None:
            return {
                "run_id": run_id,
                "round_number": active["round_number"],
                "events": deepcopy(active["events"]),
            }
    try:
        run = load_run_from_sqlite(run_id, _db_path())
        if (run["outcome"] or {}).get("status") == "ERROR" and not run["events"]:
            return {"run_id": run_id, "round_number": 1, "events": []}
        state = replay_run(run_id, _db_path(), run=run)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail="Run could not be replayed") from exc

    return {
        "run_id": run_id,
        "round_number": state.round_number,
        "events": build_public_events(run["events"], state.public_transcript, run["outcome"]),
    }


@app.get("/runs/{run_id}/view")
def run_view(
    run_id: str,
    authorization: str | None = Header(default=None, alias="Authorization"),
) -> dict[str, Any]:
    """Reconstruct state for the role selected by its Bearer credential."""
    buyer_secret = os.getenv("BUYER_API_SECRET")
    seller_secret = os.getenv("SELLER_API_SECRET")
    scheme, _, token = (authorization or "").partition(" ")
    if (
        scheme.lower() != "bearer"
        or not token
        or not buyer_secret
        or not seller_secret
        or compare_digest(buyer_secret, seller_secret)
    ):
        raise HTTPException(status_code=403, detail="Role view not authorized")
    buyer_match = compare_digest(token, buyer_secret)
    seller_match = compare_digest(token, seller_secret)
    if not buyer_match and not seller_match:
        raise HTTPException(status_code=403, detail="Role view not authorized")
    role: Literal["buyer", "seller"] = "buyer" if buyer_match else "seller"
    try:
        state = replay_run(run_id, _db_path())
        return make_private_view(role, state)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=409, detail="Run could not be replayed") from exc


@app.get("/runs/{run_id}/summaries")
def run_summaries(run_id: str) -> dict[str, Any]:
    """Return private decision summaries for the unauthenticated localhost researcher viewer (not intended for untrusted opponents)."""
    with _active_runs_lock:
        active = _active_runs.get(run_id)
        if active is not None:
            return {"run_id": run_id, "summaries": deepcopy(active["private_summaries"])}
    try:
        run = load_run_from_sqlite(run_id, _db_path())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {
        "run_id": run_id,
        "summaries": [
            {
                "event_id": event["event_id"],
                "actor": event["actor"],
                "decision_summary": event["private_decision_summary"],
            }
            for event in run["events"]
            if event["event_type"] == "ACTION_ATTEMPT"
            and event["validation_result"]
            and event["validation_result"].get("ok")
            and event["private_decision_summary"] is not None
        ],
    }
