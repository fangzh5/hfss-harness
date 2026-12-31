"""Shared path helpers for optimizer inputs, runs, and temp artifacts."""

from __future__ import annotations

import os
import re
import warnings
from datetime import datetime
from pathlib import Path

try:
    from .task_config import normalize_task_type
except ImportError:  # pragma: no cover
    from task_config import normalize_task_type


def repo_root(script_dir: Path | None = None) -> Path:
    script_dir = script_dir or Path(__file__).resolve().parent
    return script_dir.parent


def _installed_package(script_dir: Path) -> bool:
    """Wheel data lives under optimizer/_resources, outside the user's workspace."""
    return (script_dir / "_resources").is_dir() or script_dir.parent.name in {"site-packages", "dist-packages"}


def _workspace_root(script_dir: Path) -> Path:
    return Path.cwd() if _installed_package(script_dir) else repo_root(script_dir)


def resolve_config_path(raw_path: str, script_dir: Path | None = None) -> Path:
    """Require the requested path, allowing only unambiguous filename shortcuts."""
    script_dir = script_dir or Path(__file__).resolve().parent
    path = Path(raw_path)
    if path.is_dir():
        raise IsADirectoryError(f"Configuration must be a file: {path.resolve()}")
    # Preserve an explicit './' prefix, which pathlib alone would discard.
    if path.is_absolute() or os.path.dirname(raw_path):
        if path.is_file():
            return path.resolve()
        if path.parts[:2] == ("optimizer", "configs") and len(path.parts) > 2 and ".." not in path.parts:
            migrated = Path.cwd() / Path(*path.parts[1:])
            if migrated.is_file():
                warnings.warn(f"Legacy config path {path} moved to {migrated}", FutureWarning, stacklevel=2)
                return migrated.resolve()
        raise FileNotFoundError(f"Configuration not found: {path.resolve()}")

    roots = [Path.cwd(), Path.cwd() / "configs"]
    if not _installed_package(script_dir):
        repo = repo_root(script_dir)
        roots.extend([repo, repo / "configs", script_dir, script_dir / "configs"])
    matches = {candidate.resolve() for root in roots if (candidate := root / path).is_file()}
    if not matches:
        raise FileNotFoundError(f"Configuration not found: {path}")
    if len(matches) > 1:
        choices = ", ".join(str(match) for match in sorted(matches))
        raise ValueError(f"Ambiguous configuration {path}; specify the exact path: {choices}")
    return matches.pop()


def resolve_original_project_dir(config: dict, script_dir: Path | None = None) -> Path:
    script_dir = script_dir or Path(__file__).resolve().parent
    hfss_config = config.get("simulator", {}).get("hfss", {})
    if not hfss_config.get("project_path"):
        return _workspace_root(script_dir)
    project_path = Path(hfss_config["project_path"])

    if project_path.is_absolute():
        return project_path.parent.resolve()

    base = Path.cwd() if _installed_package(script_dir) else script_dir
    return (base / project_path).resolve().parent


def resolve_run_stamp(raw_stamp: str | None = None) -> str:
    if raw_stamp:
        return raw_stamp

    env_stamp = os.environ.get("PY_AEDT_RUN_STAMP")
    if env_stamp:
        return env_stamp

    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _normalize_token(text: str) -> str:
    token = re.sub(r"\s+", "-", text.strip().lower())
    token = re.sub(r"[^a-z0-9_-]+", "-", token)
    token = re.sub(r"-{2,}", "-", token)
    token = re.sub(r"_{2,}", "_", token)
    token = token.strip("-_")
    return token or "task"


def _format_band_value(value: object) -> str:
    try:
        number = float(value)
    except Exception:
        return _normalize_token(str(value))

    if number.is_integer():
        return str(int(number))

    return ("%g" % number).rstrip("0").rstrip(".")


def format_band_label(freq_band: object) -> str | None:
    if not isinstance(freq_band, (list, tuple)) or len(freq_band) < 2:
        return None

    start = _format_band_value(freq_band[0])
    end = _format_band_value(freq_band[1])
    return f"{start}-{end}g"


def resolve_task_name(config: dict, config_path: str | Path | None = None) -> str:
    explicit = config.get("name")
    if explicit:
        return _normalize_token(str(explicit))

    hfss_config = config.get("simulator", {}).get("hfss", {})
    project_path = hfss_config.get("project_path", "")
    project_name = _normalize_token(Path(project_path).stem) if project_path else None

    target = config.get("target", {})
    band = format_band_label(target.get("freq_band"))
    task_type = normalize_task_type(config)

    if task_type == "opt":
        algo = config.get("algorithm", {}).get("method")
        task_suffix = _normalize_token(str(algo)) if algo else "opt"
    else:
        task_suffix = _normalize_token(task_type)

    parts = [part for part in (project_name, band, task_suffix) if part]
    if parts:
        return "_".join(parts)

    if config_path is not None:
        return _normalize_token(Path(config_path).stem)

    return "task"


def _resolve_root(config: dict, script_dir: Path | None, key_path: tuple[str, ...], default_name: str) -> Path:
    script_dir = script_dir or Path(__file__).resolve().parent

    cursor = config
    for key in key_path:
        if not isinstance(cursor, dict):
            cursor = {}
            break
        cursor = cursor.get(key, {})

    configured = cursor if isinstance(cursor, str) else None
    if configured:
        path = Path(configured)
        if path.is_absolute():
            return path.resolve()
        return (resolve_original_project_dir(config, script_dir) / path).resolve()

    return (_workspace_root(script_dir) / default_name).resolve()


def resolve_runs_root(config: dict, script_dir: Path | None = None) -> Path:
    return _resolve_root(config, script_dir, ("output", "output_dir"), "runs")


def resolve_temp_root(config: dict, script_dir: Path | None = None) -> Path:
    return _resolve_root(config, script_dir, ("optimization", "work_dir"), "temp")


def resolve_task_output_dir(
    config: dict,
    script_dir: Path | None = None,
    run_stamp: str | None = None,
    task_name: str | None = None,
) -> Path:
    task_name = task_name or resolve_task_name(config)
    return resolve_runs_root(config, script_dir) / task_name / resolve_run_stamp(run_stamp)


def resolve_task_work_dir(
    config: dict,
    script_dir: Path | None = None,
    run_stamp: str | None = None,
    task_name: str | None = None,
) -> Path:
    task_name = task_name or resolve_task_name(config)
    return resolve_temp_root(config, script_dir) / task_name / resolve_run_stamp(run_stamp)


def resolve_task_log_dir(
    config: dict,
    script_dir: Path | None = None,
    run_stamp: str | None = None,
    task_name: str | None = None,
) -> Path:
    return resolve_task_output_dir(config, script_dir, run_stamp, task_name=task_name) / "logs"
