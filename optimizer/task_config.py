"""Task config validation and routing helpers."""

from __future__ import annotations

from typing import Any
import math
import numpy as np

try:
    from .core.parameter import ParameterManager
    from .core.study import build_study_cases
    from .run_deadline import parse_deadline
except ImportError:  # pragma: no cover
    from core.parameter import ParameterManager
    from core.study import build_study_cases
    from run_deadline import parse_deadline


class TaskConfigError(ValueError):
    """Raised when a config does not match the selected task type."""


def resolve_initial_point(options, manager):
    """Check a supplied seed in parameter order. Never silently drop a requested point."""
    raw = options.get("initial_point")
    if raw is None:
        raw = options.get("seed_point")
    if raw is None:
        return None
    names = manager.get_param_names()
    if isinstance(raw, dict):
        if set(raw) != set(names):
            raise TaskConfigError(f"optimization.initial_point must specify exactly {names!r}")
        raw = [raw[name] for name in names]
    if (not isinstance(raw, (list, tuple, np.ndarray))
            or (isinstance(raw, np.ndarray) and raw.ndim != 1)
            or len(raw) != len(names) or any(isinstance(x, (bool, np.bool_)) for x in raw)):
        raise TaskConfigError(f"optimization.initial_point requires {len(names)} numeric values")
    try:
        values = np.asarray(raw, dtype=float)
    except (TypeError, ValueError, OverflowError) as exc:
        raise TaskConfigError("optimization.initial_point must use numeric values in declared units") from exc
    if values.ndim != 1:
        raise TaskConfigError(f"optimization.initial_point requires {len(names)} numeric values")
    if not np.isfinite(values).all():
        raise TaskConfigError("optimization.initial_point must be finite")
    for name, value, (low, high) in zip(names, values, manager.get_bounds()):
        if not low <= value <= high:
            raise TaskConfigError(f"optimization.initial_point {name}={value} outside [{low}, {high}]")
    if not manager.check_constraints(values):
        raise TaskConfigError("optimization.initial_point violates parameter constraints")
    return values


def validation_parameters(case):
    """Support both named cases with params and the flat legacy format."""
    return case["params"] if "params" in case else {k: v for k, v in case.items() if k != "name"}


def _check_session_options(config):
    simulator = config.get("simulator", {})
    if not isinstance(simulator, dict) or not isinstance(simulator.get("hfss", {}), dict):
        raise TaskConfigError("simulator and simulator.hfss must be objects")
    hfss = simulator.get("hfss", {})
    unit = hfss.get("frequency_unit")
    if unit is not None and unit not in ("Hz", "kHz", "MHz", "GHz", "THz"):
        raise TaskConfigError("simulator.hfss.frequency_unit must be Hz, kHz, MHz, GHz or THz")
    for key in ("new_desktop", "close_projects", "close_desktop", "non_graphical", "remove_lock",
                "use_grpc_api"):
        if key not in hfss:
            continue
        flag = hfss[key]
        if type(flag) not in (bool, int) or flag not in (0, 1):
            raise TaskConfigError(f"simulator.hfss.{key} must be boolean or 0/1")
    if not hfss.get("new_desktop", True):
        for key in ("close_projects", "close_desktop", "remove_lock"):
            if hfss.get(key):
                raise TaskConfigError(f"simulator.hfss.{key} is unsafe on a borrowed desktop")
    if hfss.get("remove_lock") and resolve_evaluation_mode(config) == "existing_results":
        raise TaskConfigError("remove_lock is forbidden for existing_results")


def _validate_integer_fields(options, section, keys, minimum=1):
    for key in keys:
        if key not in options:
            continue
        value = options[key]
        if type(value) is not int or value < minimum:
            raise TaskConfigError(f"{section}.{key} must be an integer >= {minimum}")


def _validate_target(target):
    if not isinstance(target, dict):
        raise TaskConfigError("target must be an object")
    if "freq_band" in target:
        band = target["freq_band"]
        if (not isinstance(band, (list, tuple)) or len(band) != 2
                or any(type(x) not in (int, float) or not math.isfinite(x) for x in band)
                or not 0 <= band[0] <= band[1]):
            raise TaskConfigError("target.freq_band must contain two ordered nonnegative frequencies in GHz")
    for key in ("s11_threshold", "s12_threshold", "s21_threshold", "gain_min", "bandwidth_target"):
        value = target.get(key)
        if value is not None and (type(value) not in (int, float) or not math.isfinite(value)):
            raise TaskConfigError(f"target.{key} must be a finite number")


def resolve_algorithm_method(algorithm: dict[str, Any]) -> str:
    """Resolve an opt method for both configuration validation and construction."""
    if not isinstance(algorithm, dict):
        raise TaskConfigError("algorithm must be an object")
    method = str(algorithm.get("method", "de")).lower()
    if method == "surrogate":
        raise TaskConfigError(
            "algorithm.method 'surrogate' has been removed. Choose 'bo' for Bayesian "
            "optimization or select 'de' or 'pso' for direct population search."
        )
    if method not in {"de", "pso", "bo", "cmaes", "nsga2"}:
        raise TaskConfigError(f"Unsupported algorithm: {method}")
    _validate_integer_fields(algorithm, "algorithm", ("max_iterations", "population_size"))
    _validate_integer_fields(algorithm, "algorithm", ("early_stop_patience",), minimum=0)
    for key in ("max_simulations", "population_multiplier"):
        if algorithm.get(key) is not None:
            _validate_integer_fields(algorithm, "algorithm", (key,))
    if method == "bo":
        _validate_integer_fields(algorithm, "algorithm",
                                 ("n_initial", "raw_samples", "num_restarts", "max_duplicate_retries"))
    advanced = algorithm.get("advanced", {})
    if not isinstance(advanced, dict):
        raise TaskConfigError("algorithm.advanced must be an object")
    seed = advanced.get("seed")
    if seed is not None and (type(seed) is not int or not 0 <= seed < 2**32):
        raise TaskConfigError("algorithm.advanced.seed must be an integer in [0, 2**32)")
    return method


def normalize_task_type(config: dict[str, Any]) -> str:
    """Return the normalized task type."""
    task_type = str(config.get("task_type", "opt")).strip().lower()
    if task_type in {"hfss", "opt"}:
        return "opt"
    if task_type in {"hfss_sweep", "sweep"}:
        return "sweep"
    if task_type == "csv":
        return "csv"
    return task_type or "opt"


def _require_fields(config: dict[str, Any], field_names: list[str], task_type: str) -> None:
    missing = [name for name in field_names if name not in config]
    if missing:
        raise TaskConfigError(f"{task_type} config is missing required fields: {', '.join(missing)}")


def _validate_sweep_variables(study: dict[str, Any]) -> None:
    variables = study.get("variables")
    if not isinstance(variables, list) or not variables:
        raise TaskConfigError("sweep config requires study.variables with at least one variable.")

    for index, variable in enumerate(variables, start=1):
        if not isinstance(variable, dict):
            raise TaskConfigError(f"study.variables[{index - 1}] must be an object.")
        _require_fields(variable, ["name", "start", "stop", "step"], "study.variables item")

        try:
            start = float(variable["start"])
            stop = float(variable["stop"])
            step = float(variable["step"])
        except Exception as exc:
            raise TaskConfigError(
                f"study.variables[{index - 1}] must provide numeric start/stop/step values."
            ) from exc

        if not all(math.isfinite(value) for value in (start, stop, step)):
            raise TaskConfigError(f"study.variables[{index - 1}] values must be finite.")
        if stop < start:
            raise TaskConfigError(f"study.variables[{index - 1}] stop must be greater than or equal to start.")
        if step <= 0:
            raise TaskConfigError(f"study.variables[{index - 1}] step must be positive.")


def _reject_readonly_flags(config: dict[str, Any], task_type: str) -> None:
    """Reject read-only flags for tasks that must always simulate."""
    if task_type not in {"opt", "sweep"}:
        return

    offending: list[str] = []
    sections = _mode_sections(config)
    for section_name, section in sections:
        if not isinstance(section, dict):
            continue
        for key in ("skip_simulation", "use_original_project"):
            if key in section:
                offending.append(f"{section_name}.{key}")
        if section.get("evaluation_mode", "solve") != "solve":
            offending.append(f"{section_name}.evaluation_mode")

    if offending:
        joined = ", ".join(offending)
        raise TaskConfigError(f"{task_type} config must not include read-only flags: {joined}")


def _mode_sections(config):
    simulator = config.get("simulator", {})
    hfss = simulator.get("hfss", {}) if isinstance(simulator, dict) else {}
    return (("top-level", config), ("optimization", config.get("optimization", {})),
            ("simulator", simulator), ("simulator.hfss", hfss))


def resolve_evaluation_mode(config: dict[str, Any]) -> str:
    """Resolve legacy flags without allowing contradictions or source writes."""
    modes = []
    flags = {"skip_simulation": [], "use_original_project": []}
    for section_name, section in _mode_sections(config):
        if not isinstance(section, dict):
            continue
        if "evaluation_mode" in section:
            mode = section["evaluation_mode"]
            if mode not in {"solve", "existing_results"}:
                raise TaskConfigError(f"{section_name}.evaluation_mode must be solve or existing_results")
            modes.append(mode)
        for key in flags:
            if key in section:
                if type(section[key]) is not bool:
                    raise TaskConfigError(f"{section_name}.{key} must be boolean")
                flags[key].append(section[key])
    if any(len(set(values)) > 1 for values in flags.values()) or len(set(modes)) > 1:
        raise TaskConfigError("Conflicting evaluation mode flags")
    skip = flags["skip_simulation"]
    mode = modes[0] if modes else ("existing_results" if any(skip) else "solve")
    if skip and skip[0] != (mode == "existing_results"):
        raise TaskConfigError("skip_simulation conflicts with evaluation_mode")
    if any(flags["use_original_project"]) and mode != "existing_results":
        raise TaskConfigError("use_original_project requires existing_results; source writes are forbidden")
    return mode


def validate_task_config(config: dict[str, Any]) -> str:
    """Validate the config against the declared task type and return that type."""
    task_type = normalize_task_type(config)
    opt_options = config.get("optimization", {})
    if not isinstance(opt_options, dict):
        raise TaskConfigError("optimization must be an object")
    if task_type in {"opt", "sweep", "val"}:
        _check_session_options(config)
        parse_deadline(opt_options.get("end_at"))
    if "keep_working_copy" in opt_options:
        if type(opt_options["keep_working_copy"]) is not bool:
            raise TaskConfigError("optimization.keep_working_copy must be a boolean")

    if task_type == "opt":
        _require_fields(config, ["parameters", "target", "algorithm"], task_type)
        resolve_algorithm_method(config["algorithm"])
        _reject_readonly_flags(config, task_type)
        _validate_target(config["target"])
        _validate_integer_fields(opt_options, "optimization", ("max_attempts", "max_consecutive_failures"))
        for key in ("stop_on_target", "save_best_on_exit"):
            if key in opt_options and type(opt_options[key]) is not bool:
                raise TaskConfigError(f"optimization.{key} must be a boolean")
        if any(opt_options.get(key) is not None for key in ("initial_point", "seed_point")):
            resolve_initial_point(opt_options, ParameterManager(config["parameters"]))
        interval = opt_options.get("save_interval", 10)
        if type(interval) is not int or interval < 0:
            raise TaskConfigError("optimization.save_interval must be a nonnegative integer")
        return task_type

    if task_type == "sweep":
        _require_fields(config, ["study"], task_type)
        for forbidden in ("parameters", "target", "algorithm"):
            if forbidden in config:
                raise TaskConfigError(
                    f"sweep config must not include '{forbidden}'. Use study.* fields instead."
                )
        study = config.get("study", {})
        if not isinstance(study, dict):
            raise TaskConfigError("sweep config requires study to be an object.")
        if study.get("mode", "oat") != "explicit":
            _validate_sweep_variables(study)
        try:
            build_study_cases(study)
        except (ValueError, KeyError, TypeError) as exc:
            raise TaskConfigError(str(exc)) from exc
        _reject_readonly_flags(config, task_type)
        return task_type

    if task_type == "val":
        resolve_evaluation_mode(config)
        _require_fields(config, ["cases", "target"], task_type)
        cases = config.get("cases")
        if not isinstance(cases, list) or not cases:
            raise TaskConfigError("val config requires cases with at least one case.")
        for index, case in enumerate(cases):
            if not isinstance(case, dict):
                raise TaskConfigError(f"cases[{index}] must be an object.")
            params = validation_parameters(case)
            if not isinstance(params, dict) or not params:
                raise TaskConfigError(f"cases[{index}] must provide parameter values.")
            for name, value in params.items():
                if (not isinstance(name, str) or not name.strip()
                        or not (isinstance(value, str) and value.strip()
                                or type(value) in (int, float) and math.isfinite(value))):
                    raise TaskConfigError(f"cases[{index}] has an invalid parameter {name!r}")
        _validate_target(config["target"])
        return task_type

    if task_type == "csv":
        return task_type

    raise TaskConfigError(f"Unsupported task_type: {task_type}")
