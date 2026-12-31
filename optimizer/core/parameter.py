"""Parameter management helpers for the optimizer."""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from decimal import Decimal
import math
from typing import List, Optional, Tuple

import numpy as np

from .constraints import Constraint


@dataclass
class Parameter:
    """Single optimization parameter."""

    name: str
    min_val: float
    max_val: float
    unit: str = "mm"
    mode: str = "step"
    count: Optional[int] = None
    step: Optional[float] = None
    resolution: float = 0.01
    constraint: Optional[str] = None

    @property
    def bounds(self) -> Tuple[float, float]:
        return (self.min_val, self.max_val)

    def get_step_size(self) -> float:
        if self.resolution is not None:
            try:
                resolution = float(self.resolution)
            except Exception:
                resolution = 0.0
            if resolution > 0.0:
                return resolution
        if self.mode == "count" and self.count:
            if self.count <= 1:
                return 0.0
            return (self.max_val - self.min_val) / (self.count - 1)
        if self.step is not None:
            return self.step
        return 0.01


class ParameterManager:
    """Parameter manager."""

    def __init__(self, param_configs: List[dict]):
        self.parameters = self._parse_configs(param_configs)
        self._param_dict = {p.name: p for p in self.parameters}
        if len(self._param_dict) != len(self.parameters):
            raise ValueError("Parameter names must be unique")
        self._constraints = {
            p.constraint: Constraint(p.constraint, self.get_param_names())
            for p in self.parameters if p.constraint
        }

    def _parse_configs(self, configs: List[dict]) -> List[Parameter]:
        params = []
        for cfg in configs:
            param = Parameter(
                name=cfg["name"],
                min_val=cfg["min"],
                max_val=cfg["max"],
                unit=cfg.get("unit", "mm"),
                mode=cfg.get("mode", "step"),
                count=cfg.get("count"),
                step=cfg.get("step"),
                resolution=cfg.get("resolution", 0.01),
                constraint=cfg.get("constraint"),
            )
            params.append(param)
            if not all(math.isfinite(float(v)) for v in (param.min_val, param.max_val)):
                raise ValueError(f"{param.name}: bounds must be finite")
            if param.min_val > param.max_val:
                raise ValueError(f"{param.name}: min must not exceed max")
            if param.mode not in {"step", "count"}:
                raise ValueError(f"{param.name}: unsupported grid mode {param.mode!r}")
            if param.mode == "count" and (
                type(param.count) is not int or param.count < 1
            ):
                raise ValueError(f"{param.name}: count must be a positive integer")
            if param.resolution is not None:
                if not math.isfinite(float(param.resolution)) or param.resolution < 0:
                    raise ValueError(f"{param.name}: resolution must be finite and nonnegative")
                if param.resolution:
                    self._resolution_limits(param)
        return params

    @staticmethod
    def _resolution_limits(parameter):
        step = Decimal(str(parameter.resolution))
        lower = math.ceil(Decimal(str(parameter.min_val)) / step)
        upper = math.floor(Decimal(str(parameter.max_val)) / step)
        if lower > upper:
            raise ValueError(f"{parameter.name}: no manufacturing grid point inside bounds")
        return lower, upper

    def _vector(self, params):
        values = np.asarray(params, dtype=float)
        if values.shape != (self.n_params,) or not np.all(np.isfinite(values)):
            raise ValueError(f"Expected {self.n_params} finite parameter values")
        return values

    def discretize(
        self,
        params: np.ndarray,
        *,
        include_count: bool = True,
        include_resolution: bool = True,
    ) -> np.ndarray:
        """Snap values to the configured grid."""
        params = self._vector(params)
        result = np.zeros_like(params, dtype=float)
        for i, p in enumerate(self.parameters):
            value = float(params[i])
            if include_count and p.mode == "count" and p.count:
                if p.count <= 1:
                    value = p.min_val
                else:
                    step = (p.max_val - p.min_val) / (p.count - 1)
                    if step == 0:
                        value = p.min_val
                    else:
                        left = max(0, min(p.count - 2, math.floor((value - p.min_val) / step)))
                        a = p.min_val + left * step
                        b = p.max_val if left == p.count - 2 else p.min_val + (left + 1) * step
                        value = a if abs(value - a) <= abs(value - b) else b
            elif include_resolution and p.resolution:
                lower, upper = self._resolution_limits(p)
                step = Decimal(str(p.resolution))
                index = min(upper, max(lower, round(Decimal(str(value)) / step)))
                value = float(index * step)
            result[i] = value
        return result

    def clamp(self, params: np.ndarray) -> np.ndarray:
        """Clamp values to bounds."""
        params = self._vector(params)
        result = np.zeros_like(params, dtype=float)
        for i, p in enumerate(self.parameters):
            result[i] = np.clip(params[i], p.min_val, p.max_val)
        return result

    def quantize_manufacturing(self, params: np.ndarray) -> np.ndarray:
        """Quantize a parameter vector for manufacturable export.

        Manufacturing quantization intentionally uses only the configured
        `resolution`. Search-only helpers such as `count` are ignored here so
        continuous optimizers can explore freely and only snap the final export
        to the actual fabrication precision.
        """
        clamped = self.clamp(np.asarray(params, dtype=float))
        return self.discretize(clamped, include_count=False, include_resolution=True)

    def repair_constraints(self, params: np.ndarray) -> np.ndarray:
        """Repair constrained parameters in-place order while keeping others fixed.

        For simple dependency constraints such as ``probe_p <= patch_w / 2``,
        only the constrained parameter is adjusted. The repair snaps that
        parameter to the nearest legal value on its own configured grid.
        """
        repaired = self.clamp(np.asarray(params, dtype=float)).copy()
        for index, parameter in enumerate(self.parameters):
            if not parameter.constraint:
                continue
            if self._eval_constraint(parameter.constraint, repaired):
                continue
            repaired_value = self._nearest_feasible_value(index, repaired)
            if repaired_value is not None:
                repaired[index] = repaired_value
        return repaired

    def check_constraints(self, params: np.ndarray) -> bool:
        """Check constraint expressions."""
        try:
            params = np.asarray(params, dtype=float)
        except (TypeError, ValueError):
            return False
        if params.shape != (self.n_params,) or not np.all(np.isfinite(params)):
            return False
        for p in self.parameters:
            if p.constraint and not self._eval_constraint(p.constraint, params):
                return False
        return True

    def _nearest_feasible_value(self, index: int, params: np.ndarray) -> Optional[float]:
        """Find the closest legal value for one constrained parameter."""
        parameter = self.parameters[index]
        original = float(params[index])
        indices, value = self._repair_grid(parameter)
        # A range and binary search keep even a very fine grid constant-space.
        constraint = self._constraints[parameter.constraint]
        low, high = constraint.direct_bounds(parameter.name, dict(zip(self.get_param_names(), params)))
        start = bisect_left(indices, low, key=value)
        stop = bisect_right(indices, high, lo=start, key=value)
        right = bisect_left(indices, original, lo=start, hi=stop, key=value)
        left = right - 1
        trial = params.copy()
        while left >= start or right < stop:
            if right >= stop or (left >= start and original - value(indices[left]) <= value(indices[right]) - original):
                candidate = value(indices[left])
                left -= 1
            else:
                candidate = value(indices[right])
                right += 1
            trial[index] = candidate
            if self._eval_constraint(parameter.constraint, trial):
                return candidate
        return None

    def _repair_grid(self, parameter: Parameter):
        """Use the exact same zero-anchored decimal lattice as fabrication."""
        if parameter.resolution:
            lower, upper = self._resolution_limits(parameter)
            step = Decimal(str(parameter.resolution))
            return range(lower, upper + 1), lambda i: float(i * step)
        step = parameter.get_step_size()
        low, high = float(parameter.min_val), float(parameter.max_val)
        if step <= 0 or low == high:
            return range(2), lambda i: (low, high)[i]
        last = math.ceil((high - low) / step)
        return range(last + 1), lambda i: high if i == last else low + i * step

    def _eval_constraint(self, constraint_expr: str, params: np.ndarray) -> bool:
        """Evaluate validated numerical constraints, rejecting invalid vectors."""
        try:
            values = np.asarray(params, dtype=float)
            if values.shape != (self.n_params,):
                return False
            return self._constraints[constraint_expr].evaluate(
                dict(zip(self.get_param_names(), values)))
        except (ValueError, TypeError, KeyError):
            return False

    def get_step_size(self) -> np.ndarray:
        """Get the current step-size vector."""
        return np.array([p.get_step_size() for p in self.parameters], dtype=float)

    def get_param_names(self) -> List[str]:
        """Get parameter names."""
        return [p.name for p in self.parameters]

    def get_bounds(self) -> List[Tuple[float, float]]:
        """Get parameter bounds."""
        return [p.bounds for p in self.parameters]

    def get_units(self) -> List[str]:
        """Get parameter units."""
        return [p.unit for p in self.parameters]

    @property
    def n_params(self) -> int:
        return len(self.parameters)
