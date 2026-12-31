"""Build and persist dashboard state snapshots from optimization runs."""

from __future__ import annotations

import csv
import json
import os
import tempfile
import time
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Optional

import numpy as np

if __package__ in (None, ""):
    package_root = Path(__file__).resolve().parents[1]
    if str(package_root) not in sys.path:
        sys.path.insert(0, str(package_root))

try:
    from ..output_names import (
        task_dashboard_control_file_name,
        task_dashboard_state_file_name,
        task_data_file_name,
        task_history_file_name,
        task_pareto_front_file_name,
        task_results_file_name,
    )
    from ..task_config import normalize_task_type
    from ..reporting import REASONS, algorithm_details
    from ..result_records import ADAPTIVE_COLUMNS, COST_COLUMNS, RAW_METRIC_COLUMNS, pareto_front_for_json
    from ..results import frequency_band_mask
    from ..core.study import build_study_cases
except ImportError:  # pragma: no cover
    from output_names import (
        task_dashboard_control_file_name,
        task_dashboard_state_file_name,
        task_data_file_name,
        task_history_file_name,
        task_pareto_front_file_name,
        task_results_file_name,
    )
    from task_config import normalize_task_type
    from reporting import REASONS, algorithm_details
    from result_records import ADAPTIVE_COLUMNS, COST_COLUMNS, RAW_METRIC_COLUMNS, pareto_front_for_json
    from results import frequency_band_mask
    from core.study import build_study_cases


def _format_duration(seconds: float) -> str:
    total = max(int(seconds), 0)
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def _iso_from_epoch(value: Optional[float]) -> Optional[str]:
    if value in (None, ""):
        return None
    try:
        return datetime.fromtimestamp(float(value)).isoformat()
    except Exception:
        return None


def _safe_duration_seconds(started_at: Optional[float], finished_at: Optional[float] = None) -> Optional[float]:
    if started_at in (None, ""):
        return None
    try:
        start = float(started_at)
    except Exception:
        return None
    end = float(finished_at) if finished_at not in (None, "") else time.time()
    return max(end - start, 0.0)


def _normalize_freqs(freqs: Iterable[float]) -> list[float]:
    """Acquired traces and journal records already use GHz, even above 1 THz."""
    return np.asarray(freqs, dtype=float).tolist()


def _normalize_current_params(params: Any) -> dict[str, Any]:
    if not isinstance(params, dict):
        return {}
    normalized: dict[str, Any] = {}
    for name, value in params.items():
        if value is None:
            normalized[str(name)] = None
            continue
        if isinstance(value, (int, float, np.integer, np.floating)):
            normalized[str(name)] = float(value)
            continue
        text = str(value).strip()
        for suffix in ("mm", "cm", "m", "GHz", "Hz", "deg"):
            if text.lower().endswith(suffix.lower()):
                text = text[: -len(suffix)].strip()
                break
        try:
            normalized[str(name)] = float(text)
        except Exception:
            normalized[str(name)] = str(value)
    return normalized


def _curve_points_from_arrays(
    freqs: Iterable[float],
    values: Iterable[float],
    value_key: str = "s11",
) -> dict[str, list[dict[str, float]]]:
    normalized_freqs = _normalize_freqs(freqs)
    series = np.asarray(values, dtype=float).tolist()
    points = [
        {"freq": float(freq), value_key: float(val)}
        for freq, val in zip(normalized_freqs, series)
    ]
    return {"points": points}


def _curve_points_from_far_field(
    far_field_metrics: Optional[dict[str, Any]],
    metric_key: str,
    value_key: str = "value",
) -> dict[str, list[dict[str, float]]]:
    per_frequency = (far_field_metrics or {}).get("per_frequency", [])
    if not isinstance(per_frequency, list):
        return {"points": []}

    points: list[dict[str, float]] = []
    for item in per_frequency:
        if not isinstance(item, dict):
            continue
        freq = item.get("frequency")
        value = item.get(metric_key)
        try:
            if freq is None or value is None:
                continue
            freq_value = float(str(freq).replace("GHz", "").strip())
            points.append({"freq": freq_value, value_key: float(value)})
        except Exception:
            continue
    return {"points": points}


def _band_worst(
    curve: Optional[dict[str, Any]],
    band: Optional[Iterable[float]],
    value_key: str = "s11",
) -> dict[str, Any]:
    points = (curve or {}).get("points", [])
    if not points:
        return {"value": "N/A", "note": f"target-band max {value_key.upper()}"}

    candidates = points
    if band is not None:
        band = list(band)
        if len(band) >= 2:
            mask = frequency_band_mask([pt["freq"] for pt in points], band[:2])
            candidates = [pt for pt, keep in zip(points, mask) if keep]
            if not candidates:
                return {"value": "N/A", "note": "No samples in target band"}

    worst = max(candidates, key=lambda item: item.get(value_key, item.get("s11", float("-inf"))))
    return {
        "value": f"{worst.get(value_key, worst.get('s11')):.2f} dB",
        "note": f"band max @ {worst['freq']:.2f} GHz",
    }


def _load_jsonl_records(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []

    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fp:
        for line in fp:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
                if isinstance(record, dict):
                    records.append(record)
            except json.JSONDecodeError:
                continue
    return records


def _load_csv_rows(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def _load_optimizer_data(path: Path) -> list[dict[str, Any]]:
    if path.suffix != ".csv":
        return _load_jsonl_records(path)
    records = []
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader, [])
        if not {"sim_id", "s_freqs", "s11"}.issubset(header):
            return records
        first_curve = header.index("s_freqs")
        for fields in reader:
            if len(fields) < len(header):
                continue
            # Legacy raw CSV omitted quotes around JSON arrays. Reassemble only
            # the trailing numeric vectors, never guess at shifted parameter data.
            row = dict(zip(header[:first_curve], fields[:first_curve]))
            position = first_curve
            try:
                for key in header[first_curve:]:
                    start = position
                    cell = fields[position].strip()
                    if cell.startswith("["):
                        while not fields[position].rstrip().endswith("]"):
                            position += 1
                    position += 1
                    value = json.loads(",".join(fields[start:position])) if cell else []
                    if not isinstance(value, list):
                        raise ValueError("Expected a raw result vector")
                    row[key] = value
                if position == len(fields) and len(row["s_freqs"]) == len(row["s11"]):
                    records.append(row)
            except (ValueError, IndexError):
                continue
    return records


def _parse_log_float(row: dict[str, Any], key: str) -> Optional[float]:
    raw = row.get(key)
    if raw in (None, "", "N/A"):
        return None
    try:
        value = float(raw)
        return value if np.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def _build_parameter_rows(param_configs: list[dict[str, Any]], current_values: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for cfg in param_configs:
        name = cfg.get("name")
        rows.append(
            {
                "name": name,
                "value": current_values.get(name),
                "min": cfg.get("min"),
                "max": cfg.get("max"),
                "unit": cfg.get("unit", "mm"),
                "mode": cfg.get("mode", "step"),
                "step": cfg.get("step"),
                "count": cfg.get("count"),
                "resolution": cfg.get("resolution", 0.01),
                "constraint": cfg.get("constraint"),
                "state": cfg.get("state", "active"),
            }
        )
    return rows


def _is_multi_objective_config(target: dict[str, Any]) -> bool:
    return bool((target.get("multi_objective") or {}).get("enabled"))


def _extract_objectives(row: dict[str, Any], limit: int = 3) -> list[float]:
    objectives: list[float] = []
    for index in range(1, limit + 1):
        value = _parse_log_float(row, f"objective_{index}")
        if value is None:
            continue
        objectives.append(value)
    return objectives


def _load_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as fp:
            return json.load(fp)
    except (OSError, json.JSONDecodeError):
        return None


def _first_existing_path(task_dir: Path, candidates: list[str]) -> Path:
    for name in candidates:
        candidate = task_dir / name
        if candidate.exists():
            return candidate
    return task_dir / candidates[0]


def _write_json_atomic(path: Path, payload: dict[str, Any], retries: int = 8, retry_delay: float = 0.15) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    last_error: Optional[BaseException] = None

    for attempt in range(max(1, int(retries))):
        tmp_fd, tmp_name = tempfile.mkstemp(prefix=f"{path.stem}_", suffix=".json", dir=str(path.parent))
        try:
            with os.fdopen(tmp_fd, "w", encoding="utf-8") as fp:
                json.dump(payload, fp, ensure_ascii=False, indent=2)
                fp.flush()
                os.fsync(fp.fileno())
            os.replace(tmp_name, path)
            return True
        except OSError as exc:
            last_error = exc
            try:
                os.remove(tmp_name)
            except OSError:
                pass
            time.sleep(retry_delay * (attempt + 1))

    # Windows can temporarily deny atomic replace when a browser/server/AV scanner
    # has the JSON open. Fall back to in-place overwrite so the dashboard writer
    # keeps running instead of disabling live updates for the rest of the job.
    try:
        with path.open("w", encoding="utf-8") as fp:
            json.dump(payload, fp, ensure_ascii=False, indent=2)
            fp.flush()
            os.fsync(fp.fileno())
        return True
    except OSError as exc:
        last_error = exc

    print(f"Dashboard snapshot write skipped after transient file error: {last_error}")
    return False


def _dashboard_extra_metrics(extra_metrics: dict[str, Any]) -> dict[str, Any]:
    """Keep dashboard snapshots compact by omitting raw far-field grids."""
    if not isinstance(extra_metrics, dict):
        return {}

    compact: dict[str, Any] = {}
    for key in ("constraint_details", "objective_metrics", "bo_diagnostics"):
        if key in extra_metrics:
            compact[key] = extra_metrics[key]

    far_field = extra_metrics.get("far_field")
    if isinstance(far_field, dict):
        compact["far_field"] = {
            "frequencies": far_field.get("frequencies", []),
            "summary": far_field.get("summary", {}),
        }
    return compact


def _build_params_from_log_row(row: dict[str, Any], param_configs: list[dict[str, Any]]) -> dict[str, float]:
    params: dict[str, float] = {}
    for cfg in param_configs:
        name = cfg.get("name")
        if not name:
            continue
        value = _parse_log_float(row, name)
        if value is None:
            continue
        params[name] = value
    return params


def _restore_verified_trace(snapshot: dict, summary: dict, task_dir: Path) -> bool:
    """Match a committed final export to its parameters, never to a periodic save."""
    event = _tail_record(task_dir, 2)
    if not event or (event.get("record_type"), event.get("status"), event.get("case_role")) != (
            "case_finished", "completed", "export_verification"):
        return False
    result, evaluation = event.get("result"), event.get("evaluation")
    if (not isinstance(result, dict) or not isinstance(evaluation, dict) or evaluation.get("valid") is not True
            or event.get("params") != summary.get("best_params") or result.get("params") != event.get("params")
            or evaluation.get("cost") != summary.get("best_cost")
            or evaluation.get("target_met") != summary.get("target_met")):
        return False
    try:
        axis = np.asarray(result.get("s_freqs"), dtype=float)
        if axis.ndim != 1 or not axis.size or not np.isfinite(axis).all() or not np.all(np.diff(axis) > 0):
            return False
        curves = {}
        for key in ("s11", "s12"):
            values = np.asarray(result.get(key) or [], dtype=float)
            if key == "s12" and not values.size:
                curves[key] = {"points": []}
            elif values.shape == axis.shape and np.isfinite(values).all():
                curves[key] = _curve_points_from_arrays(axis, values, key)
            else:
                return False
    except (TypeError, ValueError, OverflowError):
        return False
    for key, curve in curves.items():
        snapshot.setdefault(key + "Curves", {})["best"] = curve["points"]
        metric = _band_worst(curve, (snapshot.get("target") or {}).get("freq_band"), key)
        snapshot.setdefault("metrics", {})["best_" + key] = {**metric, "unit": "dB"}
    return True


def apply_optimization_summary(snapshot: dict, summary: dict, *, task_dir: Optional[Path] = None) -> dict:
    """Distinguish successful new solves from imported points, cache hits and exports."""
    if not isinstance(summary, dict) or snapshot.get("task_type", "opt") != "opt":
        return snapshot
    attempts, valid = summary.get("solve_attempts"), summary.get("valid_simulations")
    runtime = snapshot.get("runtime")
    if isinstance(runtime, dict):
        for key in ("cache_reused", "cache_rejected", "export_verification_solve_attempts", "total_solve_attempts"):
            value = summary.get(key)
            if type(value) is int and value >= 0:
                runtime[key] = value
    reason = summary.get("termination_reason")
    if isinstance(reason, str) and reason in REASONS:
        snapshot["termination_label"] = REASONS[reason]
    if (isinstance(runtime, dict) and type(attempts) is int and type(valid) is int
            and 0 <= valid <= attempts):
        # Older summaries counted preloaded observations as valid simulations.
        if "history_loaded" not in summary and (snapshot.get("algorithm") or {}).get("history_loaded"):
            valid = min(attempts, len(snapshot.get("fitnessHistory") or []))
        maximum = runtime.get("max_simulations")
        fraction = min(1.0, attempts / maximum) if type(maximum) is int and maximum > 0 else None
        runtime.update(completed_simulations=valid, failed_simulations=attempts-valid,
                       processed_simulations=attempts, progress_fraction=fraction,
                       progress_percent=None if fraction is None else 100 * fraction)
    params = summary.get("best_params")
    rows = snapshot.get("parameters")
    if (isinstance(params, list) and isinstance(rows, list) and params and len(params) == len(rows)
            and all(isinstance(row, dict) and isinstance(row.get("name"), str) for row in rows)
            and all(type(number) in (int, float) and np.isfinite(number) for number in params)):
        previous = snapshot.get("selection") or {}
        verified = summary.get("export_verified") is True
        if task_dir is None:
            source = summary.get("best_trace_source")
        else:
            source = previous.get("trace_source") if isinstance(previous, dict) else None
            if verified and source != "export_verification" and _restore_verified_trace(snapshot, summary, task_dir):
                source = "export_verification"
        snapshot["selection"] = {
            "params": dict(zip((row["name"] for row in rows), params)),
            "target_met": summary.get("target_met"),
            "export_verified": summary.get("export_verified"),
            "sim_id": summary.get("best_sim_id"),
            "trace_source": source,
        }
        objectives = summary.get("best_objectives")
        violation = summary.get("best_constraint_violation")
        if (isinstance(objectives, list) and objectives
                and all(type(v) in (float, int) and np.isfinite(v) for v in [*objectives, violation])):
            snapshot["selection"].update(objectives=objectives, constraint_violation=violation)
    return snapshot


def build_dashboard_snapshot(
    *,
    config: dict[str, Any],
    current: Optional[dict[str, Any]] = None,
    best_curve: Optional[dict[str, Any]] = None,
    last_curve: Optional[dict[str, Any]] = None,
    best_s12_curve: Optional[dict[str, Any]] = None,
    last_s12_curve: Optional[dict[str, Any]] = None,
    current_fitness: Optional[float] = None,
    best_cost: Optional[float] = None,
    fitness_history: Optional[list[dict[str, Any]]] = None,
    events: Optional[list[dict[str, Any]]] = None,
    status: Optional[dict[str, Any]] = None,
    started_at: Optional[float] = None,
    pareto_front: Optional[list[dict[str, Any]]] = None,
    current_sim_started_at: Optional[float] = None,
    last_sim_duration: Optional[float] = None,
    finished_at: Optional[float] = None,
    control: Optional[dict[str, Any]] = None,
    best_pointing_curve: Optional[dict[str, Any]] = None,
    last_pointing_curve: Optional[dict[str, Any]] = None,
    optimization_summary: Optional[dict[str, Any]] = None,
    rebuild_dir: Optional[Path] = None,
) -> dict[str, Any]:
    target = config.get("target", {})
    active_target = (optimization_summary or {}).get("evaluation_target")
    if isinstance(active_target, dict):
        target = {**target, **active_target}
    param_configs = config.get("parameters", [])
    algorithm = config.get("algorithm", {})
    simulator = config.get("simulator", {})
    hfss = simulator.get("hfss", {})
    current = current or {}
    status = status or {"label": "Running", "tone": "running", "detail": "Optimization in progress"}
    fitness_history = fitness_history or []
    events = events or []
    control = control or {}
    optimization_mode = "multi_objective" if _is_multi_objective_config(target) else "single_objective"
    pareto_front = pareto_front_for_json(pareto_front) if optimization_mode == "multi_objective" else []

    project_path = hfss.get("project_path")
    source_name = Path(project_path).stem if project_path else "N/A"
    task_name = config.get("name", "task")

    target_band = target.get("freq_band")
    best_metric = _band_worst(best_curve, target_band)
    last_metric = _band_worst(last_curve, target_band)
    s12_threshold = target.get("s12_threshold", target.get("s21_threshold"))
    best_s12_metric = _band_worst(best_s12_curve, target_band, "s12") if best_s12_curve else {"value": "N/A", "note": "target-band max S12"}
    last_s12_metric = _band_worst(last_s12_curve, target_band, "s12") if last_s12_curve else {"value": "N/A", "note": "target-band max S12"}
    total_runtime_seconds = _safe_duration_seconds(started_at, finished_at)
    current_sim_runtime_seconds = _safe_duration_seconds(current_sim_started_at, finished_at) if current_sim_started_at else None
    last_sim_runtime_seconds = float(last_sim_duration) if last_sim_duration is not None else None
    elapsed = _format_duration(total_runtime_seconds) if total_runtime_seconds is not None else current.get("elapsed", "00:00:00")

    best_points = (best_curve or {}).get("points", [])
    last_points = (last_curve or {}).get("points", [])
    best_s12_points = (best_s12_curve or {}).get("points", [])
    last_s12_points = (last_s12_curve or {}).get("points", [])
    current_values = current.get("params", {})
    param_rows = _build_parameter_rows(param_configs, current_values)

    current_objectives = list(current.get("objectives", []) or []) if optimization_mode == "multi_objective" else []
    current_constraint_violation = current.get("constraint_violation") if optimization_mode == "multi_objective" else None
    completed_simulations = current.get("sim_id")
    try:
        completed_simulations = int(completed_simulations) if completed_simulations not in (None, "") else 0
    except Exception:
        completed_simulations = 0
    max_simulations = algorithm.get("max_simulations")
    try:
        max_simulations = int(max_simulations) if max_simulations not in (None, "") else None
    except Exception:
        max_simulations = None
    progress_fraction = None
    if isinstance(max_simulations, int) and max_simulations > 0:
        progress_fraction = min(max(completed_simulations / max_simulations, 0.0), 1.0)

    snapshot = {
        "title": f"{config.get('name', 'task')} Optimization Dashboard",
        "subtitle": "Live snapshot from optimization logs",
        "meta": {
            "source_name": source_name,
            "task_name": task_name,
        },
        "mode": "Runtime",
        "optimization_mode": optimization_mode,
        "status": status,
        "control": control,
        "current": {
            **current,
            "sim_id": current.get("sim_id"),
            "iter_id": current.get("iter_id"),
            "stage": current.get("stage"),
            "checkpoint": bool(current.get("checkpoint", False)),
            "elapsed": elapsed,
            "component_costs": current.get("component_costs", {}),
            "raw_metrics": current.get("raw_metrics", {}),
            "adaptive_scales": current.get("adaptive_scales", {}),
            "extra_metrics": current.get("extra_metrics", {}),
            "objectives": current_objectives,
            "constraint_violation": current_constraint_violation,
        },
        "runtime": {
            "run_started_at": _iso_from_epoch(started_at),
            "finished_at": _iso_from_epoch(finished_at),
            "active_sim_started_at": _iso_from_epoch(current_sim_started_at),
            "active_sim_id": current.get("active_sim_id"),
            "active_iter_id": current.get("active_iter_id"),
            "completed_simulations": completed_simulations,
            "max_simulations": max_simulations,
            "progress_fraction": progress_fraction,
            "progress_percent": None if progress_fraction is None else progress_fraction * 100.0,
            "total_runtime_seconds": total_runtime_seconds,
            "total_runtime_display": _format_duration(total_runtime_seconds) if total_runtime_seconds is not None else "N/A",
            "current_sim_runtime_seconds": current_sim_runtime_seconds,
            "current_sim_runtime_display": _format_duration(current_sim_runtime_seconds) if current_sim_runtime_seconds is not None else "N/A",
            "last_sim_runtime_seconds": last_sim_runtime_seconds,
            "last_sim_runtime_display": _format_duration(last_sim_runtime_seconds) if last_sim_runtime_seconds is not None else "N/A",
        },
        "algorithm": {
            **algorithm_details(config),
            "population_size": algorithm.get("population_size"),
            "max_iterations": algorithm.get("max_iterations"),
            "max_simulations": max_simulations,
            "history_loaded": algorithm.get("history_loaded", 0),
        },
        "metrics": {
            "best_s11": {
                "value": best_metric["value"],
                "unit": "dB",
                "note": best_metric["note"],
            },
            "last_s11": {
                "value": last_metric["value"],
                "unit": "dB",
                "note": last_metric["note"],
            },
            "best_s12": {
                "value": best_s12_metric["value"],
                "unit": "dB",
                "note": best_s12_metric["note"],
            },
            "last_s12": {
                "value": last_s12_metric["value"],
                "unit": "dB",
                "note": last_s12_metric["note"],
            },
            "best_fitness": {
                "value": min((item["fitness"] for item in fitness_history
                              if item.get("fitness") is not None), default=best_cost),
                "unit": "cost",
                "note": "历史最低分",
            },
            "current_fitness": {
                "value": current_fitness,
                "unit": "cost",
                "note": "最近一次有效评价",
            },
            "fitness": {
                "value": current_fitness if current_fitness is not None else best_cost,
                "unit": "cost",
                "note": "current fitness" if current_fitness is not None else ("current best fitness" if best_cost is not None else ""),
            },
        },
        "s11Curves": {
            "threshold": target.get("s11_threshold"),
            "best": best_points,
            "last": last_points,
        },
        "s12Curves": {
            "threshold": s12_threshold,
            "best": best_s12_points,
            "last": last_s12_points,
        },
        "pointingErrorCurves": {
            "threshold": (target.get("multi_objective") or {}).get("pointing_error_threshold"),
            "best": (best_pointing_curve or {}).get("points", []),
            "last": (last_pointing_curve or {}).get("points", []),
        },
        "target": {
            "freq_band": target.get("freq_band"),
            "s11_threshold": target.get("s11_threshold"),
            "s11_profile": target.get("s11_profile"),
            "s12_threshold": s12_threshold,
            "s21_threshold": target.get("s21_threshold", s12_threshold),
            "bandwidth_target": target.get("bandwidth_target"),
            "gain_min": target.get("gain_min"),
            "multi_objective": target.get("multi_objective"),
            "stages": [
                {
                    **stage,
                    "s12_threshold": stage.get("s12_threshold", stage.get("s21_threshold")),
                    "s21_threshold": stage.get("s21_threshold", stage.get("s12_threshold")),
                }
                for stage in (target.get("stages") or [])
            ],
        },
        "parameters": param_rows,
        "fitnessHistory": fitness_history,
        "paretoFront": pareto_front,
        "events": events,
    }
    return apply_optimization_summary(snapshot, optimization_summary, task_dir=rebuild_dir)


def _derive_dashboard_target(config: dict[str, Any], task_type: str) -> dict[str, Any]:
    if task_type == "sweep":
        study = config.get("study", {})
        return {
            "freq_band": study.get("freq_band"),
            "s11_threshold": study.get("s11_threshold"),
            "s12_threshold": study.get("s12_threshold", study.get("s21_threshold")),
            "s21_threshold": study.get("s21_threshold", study.get("s12_threshold")),
            "multi_objective": study.get("multi_objective"),
        }
    return config.get("target", {})


def _derive_dashboard_parameters(config: dict[str, Any], task_type: str, current_params: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
    if task_type == "sweep":
        rows: list[dict[str, Any]] = []
        for item in config.get("study", {}).get("variables", []):
            rows.append(
                {
                    "name": item.get("name"),
                    "min": item.get("start"),
                    "max": item.get("stop"),
                    "step": item.get("step"),
                    "mode": "step",
                    "resolution": item.get("resolution", item.get("step")),
                    "unit": item.get("unit", "mm"),
                }
            )
        return rows

    if task_type == "val":
        cases = config.get("cases", [])
        ranges: dict[str, list[float]] = {}
        for case in cases:
            params = case.get("params")
            if not isinstance(params, dict):
                continue
            for name, value in params.items():
                try:
                    ranges.setdefault(str(name), []).append(float(value))
                except Exception:
                    continue
        rows = []
        for name, values in sorted(ranges.items()):
            rows.append(
                {
                    "name": name,
                    "min": min(values) if values else None,
                    "max": max(values) if values else None,
                    "unit": "mm",
                    "resolution": None,
                }
            )
        if rows:
            return rows

        current = current_params or {}
        return [{"name": name, "min": value, "max": value, "unit": "mm", "resolution": None} for name, value in current.items()]

    return config.get("parameters", [])


def _task_dashboard_title(config: dict[str, Any], task_type: str) -> str:
    label = {
        "opt": "Optimization",
        "sweep": "Sweep",
        "val": "Validation",
    }.get(task_type, task_type.capitalize())
    return f"{config.get('name', 'task')} {label} Dashboard"


def _build_task_dashboard_snapshot(
    *,
    config: dict[str, Any],
    task_type: str,
    current: Optional[dict[str, Any]],
    best_curve: Optional[dict[str, Any]],
    last_curve: Optional[dict[str, Any]],
    best_s12_curve: Optional[dict[str, Any]],
    last_s12_curve: Optional[dict[str, Any]],
    current_metric: Optional[float],
    best_metric: Optional[float],
    fitness_history: Optional[list[dict[str, Any]]],
    events: Optional[list[dict[str, Any]]],
    status: Optional[dict[str, Any]],
    started_at: Optional[float],
    max_simulations: Optional[int],
    completed_count: int,
    failed_count: int,
    current_sim_started_at: Optional[float] = None,
    last_sim_duration: Optional[float] = None,
    finished_at: Optional[float] = None,
    control: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    current = current or {}
    current_params = current.get("params", {}) if isinstance(current.get("params"), dict) else {}
    dashboard_config = {
        "name": config.get("name", "task"),
        "task_type": task_type,
        "simulator": config.get("simulator", {}),
        "target": _derive_dashboard_target(config, task_type),
        "parameters": _derive_dashboard_parameters(config, task_type, current_params=current_params),
        "algorithm": {
            "method": task_type,
            "max_simulations": max_simulations,
        },
    }
    snapshot = build_dashboard_snapshot(
        config=dashboard_config,
        current=current,
        best_curve=best_curve,
        last_curve=last_curve,
        best_s12_curve=best_s12_curve,
        last_s12_curve=last_s12_curve,
        current_fitness=current_metric,
        best_cost=best_metric,
        fitness_history=fitness_history,
        events=events,
        status=status,
        started_at=started_at,
        pareto_front=[],
        current_sim_started_at=current_sim_started_at,
        last_sim_duration=last_sim_duration,
        finished_at=finished_at,
        control=control,
        best_pointing_curve={"points": []},
        last_pointing_curve={"points": []},
    )
    # sim_id is an identity, not a success count. Failed attempts also consume a point.
    processed = completed_count + failed_count
    fraction = min(1.0, processed / max_simulations) if max_simulations else None
    snapshot["runtime"].update(
        completed_simulations=completed_count,
        failed_simulations=failed_count,
        processed_simulations=processed,
        progress_fraction=fraction,
        progress_percent=None if fraction is None else 100 * fraction,
    )
    snapshot["task_type"] = task_type
    snapshot["title"] = _task_dashboard_title(config, task_type)
    snapshot["subtitle"] = "Live snapshot from task progress"
    snapshot.setdefault("metrics", {})
    snapshot["metrics"]["current_fitness"] = {
        "value": current_metric,
        "unit": "cost",
        "note": "latest task metric",
    }
    snapshot["metrics"]["best_fitness"] = {
        "value": best_metric,
        "unit": "cost",
        "note": "best task metric",
    }
    return snapshot


class TaskDashboardStateWriter:
    """Write live dashboard snapshots for sweep/val tasks."""

    def __init__(self, task_output_dir: str | Path, config: dict[str, Any], *, max_simulations: int):
        self.task_output_dir = Path(task_output_dir)
        self.config = config
        self.task_type = normalize_task_type(config)
        if self.task_type not in {"sweep", "val"}:
            raise ValueError("TaskDashboardStateWriter only supports sweep/val tasks.")
        self.state_path = self.task_output_dir / task_dashboard_state_file_name(self.task_type)
        self.control_path = self.task_output_dir / task_dashboard_control_file_name(self.task_type)
        self.started_at = time.time()
        self.max_simulations = int(max_simulations) if max_simulations else 0
        self.completed_count = 0
        self.failed_count = 0
        self.best_metric: Optional[float] = None
        self.current_metric: Optional[float] = None
        self.best_curve: dict[str, Any] = {"points": []}
        self.last_curve: dict[str, Any] = {"points": []}
        self.best_s12_curve: dict[str, Any] = {"points": []}
        self.last_s12_curve: dict[str, Any] = {"points": []}
        self.current: dict[str, Any] = {}
        self.status: dict[str, Any] = {"label": "Running", "tone": "running", "detail": "Waiting for first simulation"}
        self.fitness_history: list[dict[str, Any]] = []
        self.events: list[dict[str, Any]] = []
        self.current_sim_started_at: Optional[float] = None
        self.last_sim_duration: Optional[float] = None
        self.finished_at: Optional[float] = None
        self._write_snapshot()

    def _load_control(self) -> dict[str, Any]:
        control = _load_json(self.control_path)
        return control if isinstance(control, dict) else {}

    def is_stop_requested(self) -> bool:
        return bool(self._load_control().get("stop_requested", False))

    def append_event(self, message: str, severity: str = "info") -> None:
        self.events.append(
            {
                "time": _format_duration(time.time() - self.started_at),
                "message": message,
                "severity": severity,
            }
        )
        self.events = self.events[-8:]

    def update_status(self, label: str, tone: str = "running", detail: str = "") -> None:
        self.status = {"label": label, "tone": tone, "detail": detail}
        self._write_snapshot()

    def begin_simulation(self, *, sim_id: int, detail: Optional[dict[str, Any]] = None, detail_text: str = "") -> None:
        self.current_sim_started_at = time.time()
        self.finished_at = None
        self.current.update(detail or {})
        self.current["active_sim_id"] = sim_id
        self.current["active_iter_id"] = sim_id
        self.status = {"label": "Running", "tone": "running", "detail": detail_text or "Simulation in progress"}
        self._write_snapshot()

    def record_failure(self, *, sim_id: int) -> None:
        self.failed_count += 1
        self.current_sim_started_at = None
        self.append_event(f"Simulation {sim_id} failed", "warning")
        self.status = {"label": "Running", "tone": "running", "detail": f"Simulation {sim_id} failed"}
        self._write_snapshot()

    def record_result(
        self,
        *,
        sim_id: int,
        current: dict[str, Any],
        freqs: Iterable[float],
        s11: Iterable[float],
        s12: Optional[Iterable[float]],
        metric_value: Optional[float],
        event_message: Optional[str] = None,
        better_when_lower: bool = True,
    ) -> None:
        completed_sim_duration = _safe_duration_seconds(self.current_sim_started_at)
        self.last_sim_duration = completed_sim_duration
        self.current_sim_started_at = None
        self.current = {
            **self.current,
            **current,
            "sim_id": sim_id,
            "iter_id": sim_id,
            "active_sim_id": sim_id,
            "active_iter_id": sim_id,
            "checkpoint": False,
        }
        if isinstance(self.current.get("params"), dict):
            self.current["params"] = _normalize_current_params(self.current["params"])
        self.completed_count += 1
        self.current_metric = metric_value
        self.last_curve = _curve_points_from_arrays(freqs, s11, "s11")
        self.last_s12_curve = _curve_points_from_arrays(freqs, s12 if s12 is not None else [], "s12")
        if metric_value is not None:
            self.fitness_history.append({"sim_id": sim_id, "iter_id": sim_id, "fitness": float(metric_value)})
            if self.best_metric is None or ((metric_value < self.best_metric) if better_when_lower else (metric_value > self.best_metric)):
                self.best_metric = float(metric_value)
                self.best_curve = self.last_curve
                self.best_s12_curve = self.last_s12_curve
                self.append_event(event_message or f"New best at sim_id {sim_id}", "success")
        self.status = {"label": "Running", "tone": "running", "detail": "Latest simulation recorded"}
        self._write_snapshot()

    def finalize(self, status: str = "Completed", detail: str = "") -> None:
        tone = {"completed": "success", "failed": "failed"}.get(status.lower(), "paused")
        self.status = {"label": status, "tone": tone, "detail": detail}
        self.finished_at = time.time()
        self.current_sim_started_at = None
        self._write_snapshot()

    def _write_snapshot(self) -> None:
        snapshot = _build_task_dashboard_snapshot(
            config=self.config,
            task_type=self.task_type,
            current=self.current,
            best_curve=self.best_curve,
            last_curve=self.last_curve,
            best_s12_curve=self.best_s12_curve,
            last_s12_curve=self.last_s12_curve,
            current_metric=self.current_metric,
            best_metric=self.best_metric,
            fitness_history=self.fitness_history,
            events=self.events,
            status=self.status,
            started_at=self.started_at,
            max_simulations=self.max_simulations,
            completed_count=self.completed_count,
            failed_count=self.failed_count,
            current_sim_started_at=self.current_sim_started_at,
            last_sim_duration=self.last_sim_duration,
            finished_at=self.finished_at,
            control=self._load_control(),
        )
        self.task_output_dir.mkdir(parents=True, exist_ok=True)
        _write_json_atomic(self.state_path, snapshot)


class DashboardStateWriter:
    """Incrementally write dashboard state snapshots for live monitoring."""

    def __init__(self, task_output_dir: str | Path, config: dict[str, Any]):
        self.task_output_dir = Path(task_output_dir)
        self.config = config
        self.task_type = normalize_task_type(config)
        self.state_path = self.task_output_dir / task_dashboard_state_file_name(self.task_type)
        self.control_path = self.task_output_dir / task_dashboard_control_file_name(self.task_type)
        self.started_at = time.time()
        self.best_cost = float("inf")
        self.solve_progress: dict[str, Any] = {}
        self.current_fitness: Optional[float] = None
        self.best_curve: dict[str, Any] = {"points": []}
        self.last_curve: dict[str, Any] = {"points": []}
        self.best_s12_curve: dict[str, Any] = {"points": []}
        self.last_s12_curve: dict[str, Any] = {"points": []}
        self.best_pointing_curve: dict[str, Any] = {"points": []}
        self.last_pointing_curve: dict[str, Any] = {"points": []}
        self.current: dict[str, Any] = {}
        self.status: dict[str, Any] = {"label": "Running", "tone": "running", "detail": "Optimization in progress"}
        self.fitness_history: list[dict[str, Any]] = []
        self.events: list[dict[str, Any]] = []
        self.pareto_front: list[dict[str, Any]] = []
        self.current_sim_started_at: Optional[float] = None
        self.last_sim_duration: Optional[float] = None
        self.finished_at: Optional[float] = None

    def _load_control(self) -> dict[str, Any]:
        control = _load_json(self.control_path)
        return control if isinstance(control, dict) else {}

    def is_stop_requested(self) -> bool:
        return bool(self._load_control().get("stop_requested", False))

    def request_stop(self, reason: str = "user_request") -> dict[str, Any]:
        if self.finished_at is not None:
            return self._load_control()
        control = {
            "stop_requested": True,
            "reason": reason,
            "requested_at": time.time(),
            "requested_at_iso": datetime.fromtimestamp(time.time()).isoformat(),
        }
        _write_json_atomic(self.control_path, control)
        self.append_event("Stop requested from dashboard", "warning")
        self._write_snapshot()
        return control

    def append_event(self, message: str, severity: str = "info") -> None:
        self.events.append(
            {
                "time": _format_duration(time.time() - self.started_at),
                "message": message,
                "severity": severity,
            }
        )
        self.events = self.events[-8:]

    def update_status(self, label: str, tone: str = "running", detail: str = "") -> None:
        self.status = {"label": label, "tone": tone, "detail": detail}

    def begin_simulation(self, *, sim_id: int, iter_id: int) -> None:
        self.current_sim_started_at = time.time()
        self.finished_at = None
        self.current["active_sim_id"] = sim_id
        self.current["active_iter_id"] = iter_id
        self._write_snapshot()

    def record_simulation(
        self,
        *,
        sim_id: int,
        iter_id: int,
        params: np.ndarray,
        param_names: list[str],
        freqs: np.ndarray,
        s11: np.ndarray,
        s12: Optional[np.ndarray],
        fitness: Any,
        checkpoint: bool = False,
        stage_name: str = "",
    ) -> None:
        params_map = (
            {name: float(value) for name, value in zip(param_names, np.asarray(params, dtype=float))}
            if params is not None
            else {}
        )
        extra_metrics = getattr(fitness, "extra_metrics", {}) or {}
        dashboard_extra_metrics = _dashboard_extra_metrics(extra_metrics)
        far_field_metrics = extra_metrics.get("far_field") if isinstance(extra_metrics, dict) else {}
        curve = _curve_points_from_arrays(freqs if freqs is not None else [], s11 if s11 is not None else [], "s11")
        curve_s12 = _curve_points_from_arrays(freqs if freqs is not None else [], s12 if s12 is not None else [], "s12")
        pointing_curve = _curve_points_from_far_field(far_field_metrics, "pointing_error_deg", "value")
        cost = float(getattr(fitness, "cost", float("inf")))
        completed_sim_duration = _safe_duration_seconds(self.current_sim_started_at)
        self.last_sim_duration = completed_sim_duration
        self.current_sim_started_at = None

        self.current = {
            "sim_id": sim_id,
            "iter_id": iter_id,
            "stage": stage_name or getattr(fitness, "stage_name", ""),
            "checkpoint": bool(checkpoint),
            "params": params_map,
            "fitness": cost,
            "component_costs": getattr(fitness, "component_costs", {}),
            "raw_metrics": getattr(fitness, "raw_metrics", {}),
            "adaptive_scales": getattr(fitness, "adaptive_scales", {}),
            "extra_metrics": dashboard_extra_metrics,
            "objectives": list(getattr(fitness, "objectives", []) or []),
            "constraint_violation": getattr(fitness, "constraint_violation", None),
            "active_sim_id": sim_id,
            "active_iter_id": iter_id,
        }
        self.current_fitness = cost
        self.last_curve = curve
        self.last_s12_curve = curve_s12
        self.last_pointing_curve = pointing_curve
        self.fitness_history.append(
            {
                "sim_id": sim_id,
                "iter_id": iter_id,
                "fitness": cost,
                "component_costs": getattr(fitness, "component_costs", {}),
                "raw_metrics": getattr(fitness, "raw_metrics", {}),
                "extra_metrics": dashboard_extra_metrics,
                "objectives": list(getattr(fitness, "objectives", []) or []),
                "constraint_violation": getattr(fitness, "constraint_violation", None),
            }
        )

        if cost < self.best_cost:
            self.best_cost = cost
            self.best_curve = curve
            self.best_s12_curve = curve_s12
            self.best_pointing_curve = pointing_curve
            self.append_event(f"New best at sim_id {sim_id}", "success")

        self._write_snapshot()

    def select_representative(self, result: dict[str, Any], cost: float) -> None:
        """Keep the latest trace separate from the point selected after batch scoring."""
        self.best_cost = float(cost)
        self.best_curve = _curve_points_from_arrays(result["freqs"], result["s11"], "s11")
        s12 = result.get("s12")
        self.best_s12_curve = _curve_points_from_arrays(result["freqs"], [] if s12 is None else s12, "s12")
        far_field = (result.get("extra_metrics") or {}).get("far_field")
        self.best_pointing_curve = _curve_points_from_far_field(far_field, "pointing_error_deg")

    def finalize(self, status: str = "Completed", detail: str = "") -> None:
        tone = {"completed": "success", "failed": "failed"}.get(status.lower(), "paused")
        self.update_status(status, tone=tone, detail=detail)
        self.finished_at = time.time()
        self.current_sim_started_at = None
        self._write_snapshot()

    def update_pareto_front(self, pareto_front: Optional[list[dict[str, Any]]]) -> None:
        self.pareto_front = list(pareto_front or [])
        self._write_snapshot()

    def _write_snapshot(self) -> None:
        control = self._load_control()
        snapshot = build_dashboard_snapshot(
            config=self.config,
            current=self.current,
            best_curve=self.best_curve,
            last_curve=self.last_curve,
            best_s12_curve=self.best_s12_curve,
            last_s12_curve=self.last_s12_curve,
            best_pointing_curve=self.best_pointing_curve,
            last_pointing_curve=self.last_pointing_curve,
            current_fitness=self.current_fitness,
            best_cost=self.best_cost if self.best_cost != float("inf") else None,
            optimization_summary=self.solve_progress,
            fitness_history=self.fitness_history,
            events=self.events,
            status=self.status,
            started_at=self.started_at,
            pareto_front=self.pareto_front,
            current_sim_started_at=self.current_sim_started_at,
            last_sim_duration=self.last_sim_duration,
            finished_at=self.finished_at,
            control=control,
        )

        self.task_output_dir.mkdir(parents=True, exist_ok=True)
        _write_json_atomic(self.state_path, snapshot)


def _simulation_rows(data_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [row for row in data_rows if row.get("record_type") != "far_field_meta" and row.get("sim_id") not in (None, "")]


def _tail_record(task_dir: Path, offset: int) -> Optional[dict[str, Any]]:
    """Read one complete record from the end, even when a trace spans many blocks."""
    try:
        with (task_dir / "cases.jsonl").open("rb") as stream:
            size = stream.seek(0, os.SEEK_END)
            if size == 0:
                return None
            window = 4096
            while True:
                start = max(0, size - window)
                stream.seek(start)
                tail = stream.read(size - start).rstrip()
                if not start or tail.count(b"\n") >= offset:
                    break
                window *= 2
        event = json.loads(tail.rsplit(b"\n", offset)[-offset])
    except (OSError, ValueError, IndexError):
        return None
    return event if isinstance(event, dict) else None


def read_terminal_event(task_dir: Path) -> Optional[dict[str, Any]]:
    """Only the final journal record commits a run."""
    event = _tail_record(task_dir, 1)
    if (isinstance(event, dict) and event.get("record_type") == "task_finished"
            and event.get("status") in {"Completed", "Failed", "Stopped"}):
        return event
    return None


def _task_counts(task_dir: Path, raw_count: int, summary: dict) -> tuple[int, int]:
    """Count actual attempts, preserving successful resumed or reused sweep points."""
    completed = failed = 0
    path = task_dir / "cases.jsonl"
    if path.is_file():
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(event, dict):
                    continue
                if event.get("record_type") in {"case_finished", "case_restore_failed"}:
                    completed += event.get("status") == "completed"
                    failed += event.get("status") == "failed"
    failed_in_summary = summary.get("failed_points", summary.get("failed_samples", 0))
    if isinstance(failed_in_summary, list):
        failed_in_summary = len(failed_in_summary)
    if isinstance(failed_in_summary, int):
        failed = max(failed, failed_in_summary)
    return max(completed, raw_count), failed


def _planned_points(study: dict, summary: dict) -> Optional[int]:
    total = summary.get("total_points")
    if isinstance(total, int) and total > 0:
        return total
    try:
        return len(build_study_cases(study))
    except (TypeError, KeyError, ValueError):
        return None  # Legacy or incomplete config, do not invent a denominator.


def _sweep_metric(row: dict[str, Any]) -> Optional[float]:
    summary = row.get("sweep_summary")
    if not isinstance(summary, dict):
        return None
    return _parse_log_float(summary, "s11_worst_db")


def _rebuild_sweep_snapshot(
    *,
    task_dir: Path,
    config: dict[str, Any],
    control: dict[str, Any],
    status: dict[str, Any],
    summary_data: dict[str, Any],
    run_started_at: Optional[float],
    finished_at: Optional[float],
) -> dict[str, Any]:
    data_rows = _simulation_rows(_load_jsonl_records(task_dir / task_data_file_name("sweep", "jsonl")))
    study = config.get("study", {})
    total_points = _planned_points(study, summary_data)
    complete, failed = _task_counts(task_dir, len(data_rows), summary_data)
    best_row = None
    best_metric = None
    history: list[dict[str, Any]] = []
    for row in data_rows:
        metric_value = _sweep_metric(row)
        if metric_value is None:
            continue
        history.append({"sim_id": int(row["sim_id"]), "iter_id": int(row["sim_id"]), "fitness": metric_value})
        if best_metric is None or metric_value < best_metric:
            best_metric = metric_value
            best_row = row

    last_row = data_rows[-1] if data_rows else None
    current = {}
    current_metric = None
    if last_row is not None:
        current_metric = _sweep_metric(last_row)
        current = {
            "sim_id": int(last_row["sim_id"]),
            "iter_id": int(last_row["sim_id"]),
            "sweep_variable": last_row.get("sweep_variable", last_row.get("variable")),
            "value": last_row.get("value"),
            "point_index": last_row.get("point_index"),
            "point_count": last_row.get("point_count"),
            "params": _normalize_current_params(last_row.get("params", {})),
        }

    return _build_task_dashboard_snapshot(
        config=config,
        task_type="sweep",
        current=current,
        best_curve=_curve_points_from_arrays(best_row.get("s_freqs", []), best_row.get("s11", []), "s11") if best_row else {"points": []},
        last_curve=_curve_points_from_arrays(last_row.get("s_freqs", []), last_row.get("s11", []), "s11") if last_row else {"points": []},
        best_s12_curve=_curve_points_from_arrays(best_row.get("s_freqs", []), best_row.get("s12", []), "s12") if best_row else {"points": []},
        last_s12_curve=_curve_points_from_arrays(last_row.get("s_freqs", []), last_row.get("s12", []), "s12") if last_row else {"points": []},
        current_metric=float(current_metric) if current_metric is not None else None,
        best_metric=best_metric,
        fitness_history=history,
        events=[],
        status=status,
        completed_count=complete,
        failed_count=failed,
        started_at=run_started_at,
        max_simulations=total_points,
        finished_at=finished_at,
        control=control,
    )


def _rebuild_val_snapshot(
    *,
    task_dir: Path,
    config: dict[str, Any],
    control: dict[str, Any],
    status: dict[str, Any],
    summary_data: dict[str, Any],
    run_started_at: Optional[float],
    finished_at: Optional[float],
) -> dict[str, Any]:
    data_rows = _simulation_rows(_load_jsonl_records(task_dir / task_data_file_name("val", "jsonl")))
    summary_rows = _load_csv_rows(task_dir / task_results_file_name("val"))
    complete, failed = _task_counts(task_dir, max(len(data_rows), len(summary_rows)), summary_data)
    # Display names can repeat. Never use the last record for an ambiguous identity.
    raw_by_id = {}
    for row in data_rows:
        sim_id = int(row["sim_id"])
        raw_by_id[sim_id] = row if sim_id not in raw_by_id else None
    best_id = None
    best_metric = None
    history: list[dict[str, Any]] = []
    for row in summary_rows:
        cost = _parse_log_float(row, "cost")
        sim_id = _parse_log_float(row, "sim_id")
        if cost is None or sim_id is None or not sim_id.is_integer():
            continue
        history.append({"sim_id": int(sim_id), "iter_id": int(sim_id), "fitness": cost})
        if best_metric is None or cost < best_metric:
            best_metric = cost
            best_id = int(sim_id)

    last_row = data_rows[-1] if data_rows else None
    last_id = int(last_row["sim_id"]) if last_row else None
    last_summary = next((row for row in reversed(summary_rows)
                         if last_id is not None and _parse_log_float(row, "sim_id") == last_id), {})
    best_row = raw_by_id.get(best_id)
    events = []
    if best_id is not None and best_row is None:
        events.append({"severity": "warning", "message": "Cannot uniquely match the best case to its raw curve"})
    current = {}
    current_metric = _parse_log_float(last_summary, "cost")
    if last_row is not None:
        current = {
            "sim_id": int(last_row["sim_id"]),
            "iter_id": int(last_row["sim_id"]),
            "case_name": last_row.get("case_name"),
            "case_index": last_row.get("case_index"),
            "case_count": last_row.get("case_count"),
            "params": _normalize_current_params(last_row.get("params", {})),
            "target_met": str(last_summary.get("target_met", "")).strip().lower() == "true",
        }

    return _build_task_dashboard_snapshot(
        config=config,
        task_type="val",
        current=current,
        best_curve=_curve_points_from_arrays(best_row.get("s_freqs", []), best_row.get("s11", []), "s11") if best_row else {"points": []},
        last_curve=_curve_points_from_arrays(last_row.get("s_freqs", []), last_row.get("s11", []), "s11") if last_row else {"points": []},
        best_s12_curve=_curve_points_from_arrays(best_row.get("s_freqs", []), best_row.get("s12", []), "s12") if best_row else {"points": []},
        last_s12_curve=_curve_points_from_arrays(last_row.get("s_freqs", []), last_row.get("s12", []), "s12") if last_row else {"points": []},
        current_metric=current_metric,
        best_metric=best_metric,
        fitness_history=history,
        events=events,
        status=status,
        started_at=run_started_at,
        max_simulations=len(config.get("cases") or []) or (last_row or {}).get("case_count"),
        completed_count=complete,
        failed_count=failed,
        finished_at=finished_at,
        control=control,
    )


def _history_numbers(row, columns, prefix=""):
    return {key.removeprefix(prefix): number for key in columns
            if (number := _parse_log_float(row, key)) is not None}


def _multi_objective_history(row: dict, objectives: list[float], extra: dict) -> list[float]:
    """Keep legacy scores if the optional named breakdown is absent or incomplete."""
    if not row.get("multi_objective_metrics"):
        return objectives
    try:
        payload = json.loads(row["multi_objective_metrics"])
        vector = payload["objectives"]
        constraints = payload["constraint_details"]
        named = payload["objective_metrics"]
        if (not isinstance(vector, list) or not vector or vector[:3] != objectives
                or not isinstance(constraints, dict) or not isinstance(named, dict)):
            return objectives
        values = [*vector, *constraints.values(), *named.values()]
        if not all(type(v) in (int, float) and np.isfinite(float(v)) for v in values):
            return objectives
        violation = _parse_log_float(row, "constraint_violation")
        if violation is not None and not np.isclose(sum(constraints.values()), violation, rtol=1e-12, atol=0):
            return objectives
    except (ValueError, TypeError, KeyError, OverflowError):
        return objectives
    extra.update(constraint_details=constraints, objective_metrics=named)
    return vector


def _opt_record_id(row):
    """Ignore metadata and incomplete CSV/JSONL tails during a concurrent write."""
    value = row.get("sim_id")
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        return None
    try:
        number = int(value)
        return number if number > 0 else None
    except ValueError:
        return None


def _best_logged_row(rows, summary, param_configs):
    """Use the final representative when available, including staged and Pareto runs."""
    params = summary.get("best_params")
    names = [item.get("name") for item in param_configs]
    best_id = summary.get("best_sim_id")
    if isinstance(params, list) and params and len(params) == len(names):
        # The same sim_id may also occur in imported history. Require the actual
        # parameter vector to match before using any local curve for that point.
        matches = [row for row in rows if [_parse_log_float(row, key) for key in names] == params]
        if best_id is not None:
            matches = [row for row in matches if _opt_record_id(row) == best_id]
        return matches[0] if len(matches) == 1 else None
    return min(rows, key=lambda row: _parse_log_float(row, "cost"), default=None)


def rebuild_dashboard_snapshot(task_output_dir: str | Path) -> Optional[dict[str, Any]]:
    """Rebuild a dashboard snapshot from existing output files."""
    task_dir = Path(task_output_dir)
    config_path = task_dir / "config.json"
    config = _load_json(config_path)
    if not isinstance(config, dict):
        return None
    task_type = normalize_task_type(config)
    log_path = _first_existing_path(
        task_dir,
        [task_history_file_name(task_type), "history.csv", "log.csv"],
    )
    data_path = _first_existing_path(
        task_dir,
        [task_data_file_name(task_type, "jsonl"), task_data_file_name(task_type, "csv"), "data.jsonl", "data.csv"],
    )
    pareto_front_path = _first_existing_path(
        task_dir,
        [task_pareto_front_file_name(task_type, "json"), "pareto_front.json"],
    )
    summary_path = _first_existing_path(task_dir, ["optimization_summary.json", "summary.json"]
                                       if task_type == "opt" else ["summary.json"])
    control_path = _first_existing_path(
        task_dir,
        [task_dashboard_control_file_name(task_type), "dashboard_control.json"],
    )

    summary_data = _load_json(summary_path)
    if not isinstance(summary_data, dict):
        summary_data = {}
    event = read_terminal_event(task_dir) or {}
    label = event.get("status") or summary_data.get("status")
    terminal = label in {"Completed", "Stopped", "Failed"}
    if not terminal:
        label = "Incomplete" if data_path.exists() or log_path.exists() or (task_dir / "cases.jsonl").exists() else "Waiting"
    status = {
        "label": label,
        "tone": {"Completed": "success", "Failed": "failed"}.get(label, "paused"),
        "detail": (event.get("reason") or summary_data.get("termination_reason") or "根据终态记录恢复")
                  if terminal else "等待任务状态，尚无最终结果",
    }
    control_data = _load_json(control_path)
    control = control_data if isinstance(control_data, dict) else {}

    existing_files = [path for path in (config_path, log_path, data_path, pareto_front_path, summary_path) if path.exists()]
    run_started_at = min((path.stat().st_mtime for path in existing_files), default=None)
    finished_at = None

    try:
        if summary_data.get("start_time"):
            run_started_at = datetime.fromisoformat(summary_data["start_time"]).timestamp()
    except (TypeError, ValueError, OSError, OverflowError):
        pass
    try:
        if event.get("finished_at_unix"):
            finished_at = float(event["finished_at_unix"])
        elif terminal and summary_data.get("end_time"):
            finished_at = datetime.fromisoformat(summary_data["end_time"]).timestamp()
    except (TypeError, ValueError, OSError, OverflowError):
        pass

    if task_type == "sweep":
        return _rebuild_sweep_snapshot(
            task_dir=task_dir,
            config=config,
            control=control,
            status=status,
            summary_data=summary_data,
            run_started_at=run_started_at,
            finished_at=finished_at,
        )

    if task_type == "val":
        return _rebuild_val_snapshot(
            task_dir=task_dir,
            config=config,
            control=control,
            status=status,
            summary_data=summary_data,
            run_started_at=run_started_at,
            finished_at=finished_at,
        )

    target = config.get("target", {})
    param_configs = config.get("parameters", [])
    is_multi_objective = _is_multi_objective_config(target)
    log_rows = [row for row in _load_csv_rows(log_path)
                if _opt_record_id(row) is not None and str(row.get("iter", "")).isascii()
                and str(row.get("iter", "")).isdigit() and _parse_log_float(row, "cost") is not None]
    data_rows = [row for row in _load_optimizer_data(data_path) if _opt_record_id(row) is not None]
    pareto_front = _load_json(pareto_front_path) if is_multi_objective else []
    if not isinstance(pareto_front, list):
        pareto_front = []

    if not log_rows and not data_rows:
        return build_dashboard_snapshot(
            config=config, optimization_summary=summary_data, rebuild_dir=task_dir,
            current={},
            best_curve={"points": []},
            last_curve={"points": []},
            best_s12_curve={"points": []},
            last_s12_curve={"points": []},
            current_fitness=None,
            best_cost=None,
            fitness_history=[],
            events=[],
            status=status,
            started_at=run_started_at,
            pareto_front=pareto_front,
            finished_at=finished_at,
            control=control,
            best_pointing_curve={"points": []},
            last_pointing_curve={"points": []},
        )

    data_by_sim_id = {_opt_record_id(row): row for row in data_rows}
    current_log_row = log_rows[-1] if log_rows else None
    current_row = data_by_sim_id.get(_opt_record_id(current_log_row)) if current_log_row else (
        data_rows[-1] if data_rows else None)
    best_row = _best_logged_row(log_rows, summary_data, param_configs)

    def _extract_curve(row: Optional[dict[str, Any]], value_key: str = "s11") -> dict[str, Any]:
        if not row:
            return {"points": []}
        sim_id_raw = row.get("sim_id")
        if sim_id_raw in (None, ""):
            return {"points": []}
        sim_id = int(sim_id_raw)
        record = data_by_sim_id.get(sim_id)
        if not record:
            return {"points": []}
        values = record.get(value_key, [])
        if not values and value_key == "s12":
            values = record.get("s21", [])
        return _curve_points_from_arrays(record.get("s_freqs", []), values, value_key)

    fitness_history = []
    for row in log_rows:
        sim_id = _opt_record_id(row)
        extra = _dashboard_extra_metrics(data_by_sim_id.get(sim_id, {}))
        if "bo_diagnostics" not in extra and row.get("bo_phase"):
            # CSV traces only contain arrays. Keep the proposal metadata in history
            # so that replay also works without the optional raw trace file.
            try:
                diagnostics = json.loads(row.get("bo_diagnostics") or "null")
            except (ValueError, TypeError):
                diagnostics = None
            if not isinstance(diagnostics, dict):
                diagnostics = {"phase": row["bo_phase"], **{
                    key: _parse_log_float(row, "bo_" + key) for key in ("pred_mean", "pred_std", "abs_error")}}
            extra["bo_diagnostics"] = diagnostics
        objectives = _extract_objectives(row)
        if is_multi_objective:
            objectives = _multi_objective_history(row, objectives, extra)
        fitness_history.append({
            "sim_id": sim_id,
            "iter_id": int(row["iter"]),
            "fitness": _parse_log_float(row, "cost"),
            "component_costs": {} if is_multi_objective else _history_numbers(row, COST_COLUMNS),
            "raw_metrics": (extra.get("constraint_details", {}) if is_multi_objective
                            else _history_numbers(row, RAW_METRIC_COLUMNS)),
            "extra_metrics": extra,
            "constraint_violation": _parse_log_float(row, "constraint_violation"),
            "objectives": objectives,
        })

    current = {}
    current_fitness = None
    last_sim_duration = None
    if current_log_row:
        params = (current_row or {}).get("params")
        if not isinstance(params, dict):
            params = _build_params_from_log_row(current_log_row, param_configs)
        current = {
            **fitness_history[-1],
            "stage": current_log_row.get("stage") or "final",
            "checkpoint": str(current_log_row.get("checkpoint", "")).strip().lower() == "true",
            "params": params,
            "adaptive_scales": _history_numbers(current_log_row, ADAPTIVE_COLUMNS, "adaptive_"),
        }
        current_fitness = current["fitness"]
        last_sim_duration = _parse_log_float(current_log_row, "sim_time")

    return build_dashboard_snapshot(
        config=config, optimization_summary=summary_data, rebuild_dir=task_dir,
        current=current,
        best_curve=_extract_curve(best_row, "s11"),
        last_curve=_extract_curve(current_row, "s11"),
        best_s12_curve=_extract_curve(best_row, "s12"),
        last_s12_curve=_extract_curve(current_row, "s12"),
        current_fitness=current_fitness,
        best_cost=_parse_log_float(best_row, "cost") if best_row else None,
        fitness_history=fitness_history,
        events=[],
        status=status,
        started_at=run_started_at,
        pareto_front=pareto_front,
        last_sim_duration=last_sim_duration,
        finished_at=finished_at,
        control=control,
        best_pointing_curve={"points": []},
        last_pointing_curve={"points": []},
    )
