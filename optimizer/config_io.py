"""Config loading and snapshot helpers."""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    from .path_utils import (resolve_config_path, resolve_run_stamp, resolve_task_name,
                             resolve_task_output_dir, resolve_task_work_dir)
except ImportError:  # pragma: no cover
    from path_utils import (resolve_config_path, resolve_run_stamp, resolve_task_name,
                            resolve_task_output_dir, resolve_task_work_dir)


def load_config(config_path: str | Path, base_dir: str | Path | None = None) -> dict[str, Any]:
    """Load a JSON config file."""
    resolved = resolve_config_path(str(config_path), base_dir)
    with open(resolved, "r", encoding="utf-8") as fp:
        config = json.load(fp)
    # Pin the source before CLI path planning or adapter construction. Installed
    # workspaces must not resolve their project against site-packages/optimizer.
    if isinstance(config, dict):
        simulator = config.get("simulator")
        hfss = simulator.get("hfss") if isinstance(simulator, dict) else None
        project = hfss.get("project_path") if isinstance(hfss, dict) else None
        if isinstance(project, str) and project and not Path(project).is_absolute():
            hfss["project_path"] = str((resolved.parent / project).resolve())
    return config


@dataclass(frozen=True)
class RunPaths:
    task: str
    stamp: str
    output: Path
    work: Path


def reserve_run(config: dict[str, Any], *, config_path=None, run_stamp=None,
                task_output_dir=None, task_work_dir=None) -> RunPaths:
    """Claim one unused directory before opening logs, the GUI or an AEDT handle.

    input_config.json is both an exclusive first write and the reusable input,
    prior to expansion of work_dir and injection of task_output_dir/run_stamp.
    """
    task = resolve_task_name(config, config_path)
    requested = (run_stamp or config.get("optimization", {}).get("run_stamp")
                 or os.environ.get("PY_AEDT_RUN_STAMP"))
    fixed_dir = task_output_dir or os.environ.get("PY_AEDT_TASK_OUTPUT_DIR")
    base_stamp = resolve_run_stamp(requested)
    if (not isinstance(base_stamp, str) or not base_stamp.strip() or base_stamp in {".", ".."}
            or any(c in base_stamp for c in '/\\:*?"<>|')):
        raise ValueError("run_stamp must be a single directory name")
    payload = json.dumps(config, indent=2, ensure_ascii=False, allow_nan=False)
    for attempt in range(1000):
        stamp = base_stamp if not attempt else f"{base_stamp}_{attempt:03d}"
        output = (Path(fixed_dir) if fixed_dir else resolve_task_output_dir(
            config, run_stamp=stamp, task_name=task)).resolve()
        work = (Path(task_work_dir) if task_work_dir else resolve_task_work_dir(
            config, run_stamp=stamp, task_name=task)).resolve()
        try:
            output.mkdir(parents=True, exist_ok=True)
            if any(output.iterdir()):
                raise FileExistsError(f"Run directory is not empty: {output}")
            # Two launchers may both have observed the same empty directory.
            with (output / "input_config.json").open("x", encoding="utf-8") as fp:
                fp.write(payload)
        except FileExistsError:
            if fixed_dir or requested:
                raise
            continue
        return RunPaths(task, stamp, output, work)
    raise FileExistsError(f"No unused run directory for {task} at {base_stamp}")


def save_config_snapshot(output_dir: str | Path, config: dict[str, Any]) -> Path:
    """Write a config snapshot into the task output directory."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    config_path = output_path / "config.json"
    payload = json.dumps(config, indent=2, ensure_ascii=False, allow_nan=False)
    # Readers may rebuild the dashboard while the runner updates this snapshot.
    # Replace from the same directory so they can only see a complete document.
    pending = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=output_path, encoding="utf-8", delete=False) as fp:
            pending = Path(fp.name)
            fp.write(payload)
        os.replace(pending, config_path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return config_path
