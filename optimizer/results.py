"""Validated frequency traces and their acquisition provenance."""

from dataclasses import dataclass, field
from typing import Any

import numpy as np


_UNITS_PER_GHZ = {"Hz": 1e9, "kHz": 1e6, "MHz": 1e3, "GHz": 1.0, "THz": 1e-3}
_EDGE_RTOL = 8 * np.finfo(float).eps


def frequency_band_mask(axis_ghz, band) -> np.ndarray:
    """Select a closed GHz interval, allowing unit-conversion roundoff only."""
    low, high = map(float, band)
    if not np.isfinite(low) or not np.isfinite(high) or low > high:
        raise ValueError("Frequency band requires ordered finite endpoints")
    axis = np.asarray(axis_ghz, dtype=float)
    return ((axis >= low - abs(low) * _EDGE_RTOL)
            & (axis <= high + abs(high) * _EDGE_RTOL))


def band_frequencies(axis_ghz, mask, band) -> np.ndarray:
    """Return a copy of selected samples with rounded endpoints at their nominal values.

    Compute bandwidth and interpolate on these abscissae without editing the saved trace.
    """
    selected = np.asarray(axis_ghz, dtype=float)[mask]
    if selected.size:
        for edge, index in zip(map(float, band), (0, -1)):
            if abs(selected[index] - edge) <= abs(edge) * _EDGE_RTOL:
                selected[index] = edge
    return selected


def frequency_to_ghz(values, unit: str) -> np.ndarray:
    if unit not in _UNITS_PER_GHZ:
        raise ValueError(f"Explicit supported frequency unit required, got {unit!r}")
    axis = np.asarray(values, dtype=float)
    # Divide integer Hz, kHz or MHz values by an exactly representable factor.
    # Multiplying 61e9 by 1e-9, for example, places it just outside 61 GHz.
    with np.errstate(over="ignore", invalid="ignore"):
        axis = axis * 1e3 if unit == "THz" else axis / _UNITS_PER_GHZ[unit]
    if axis.ndim != 1 or not axis.size or not np.all(np.isfinite(axis)):
        raise ValueError("Frequency axis must be a nonempty finite 1D array")
    if np.any(axis <= 0) or np.any(np.diff(axis) <= 0):
        raise ValueError("Frequencies must be positive, unique and increasing")
    return axis


@dataclass(frozen=True)
class TraceData:
    expression: str
    frequencies_ghz: np.ndarray
    values: np.ndarray
    value_unit: str = "dB"
    source: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        axis = frequency_to_ghz(self.frequencies_ghz, "GHz")
        values = np.asarray(self.values, dtype=float).copy()
        if values.shape != axis.shape or not np.all(np.isfinite(values)):
            raise ValueError("Trace values must be finite, 1D and match the frequency axis")
        axis.setflags(write=False)
        values.setflags(write=False)
        object.__setattr__(self, "frequencies_ghz", axis)
        object.__setattr__(self, "values", values)

    def to_dict(self):
        return {"expression": self.expression, "frequency_unit": "GHz", "value_unit": self.value_unit,
                "frequencies": self.frequencies_ghz.tolist(), "values": self.values.tolist(),
                "source": dict(self.source)}


@dataclass
class ResultBundle:
    traces: dict[str, TraceData]
    provenance: dict[str, Any]
    schema_version: int = 1

    def __post_init__(self):
        if not self.traces:
            raise ValueError("ResultBundle requires at least one trace")
        reference = next(iter(self.traces.values())).frequencies_ghz
        for trace in self.traces.values():
            if not np.array_equal(reference, trace.frequencies_ghz):
                raise ValueError("Result traces have different frequency axes")

    def to_dict(self):
        return {"schema_version": self.schema_version, "traces": {
            name: trace.to_dict() for name, trace in self.traces.items()},
            "provenance": dict(self.provenance)}
