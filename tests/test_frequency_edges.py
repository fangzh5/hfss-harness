"""The same physical samples must produce the same evaluation in every unit."""
import numpy as np
import pytest

from optimizer.core.fitness import FitnessCalculator
from optimizer.core.study import summarize_sparameter_band
from optimizer.results import frequency_to_ghz


@pytest.mark.parametrize("unit,scale", [("Hz", 1e9), ("kHz", 1e6), ("MHz", 1e3),
                                        ("GHz", 1), ("THz", 1e-3)])
@pytest.mark.parametrize("mode", ["legacy", "bandwidth_first", "multi"])
def test_upper_edge_controls_worst_value_and_target(unit, scale, mode):
    axis = np.linspace(55, 65, 41)
    values = np.where(axis == 61, -3., -14.)
    calc = FitnessCalculator((59, 61), s11_target=-10,
        objective_mode="legacy" if mode == "multi" else mode,
        multi_objective_config={"enabled": mode == "multi"})
    reference = calc.calculate(axis, values)
    result = calc.calculate(axis * scale, values, frequency_unit=unit)
    assert result.valid and not result.target_met and not result.stage_met
    assert result.s11_max == -3.0
    assert result.cost == pytest.approx(reference.cost, abs=1e-9)
    assert result.objectives == pytest.approx(reference.objectives)
    band = summarize_sparameter_band(frequency_to_ghz(axis * scale, unit), values, None, (59, 61), -10)
    assert band["point_count"] == 9 and band["s11_worst_db"] == -3.


def test_roundoff_is_not_a_physical_band_extension():
    # Include one representable step of roundoff, exclude points 1 Hz outside.
    x = np.array([59 - 1e-9, np.nextafter(59., 0), 60., np.nextafter(61., 62), 61 + 1e-9])
    original = x.copy()
    s11 = np.array([0., -12., -15., -14., 0.])
    s12 = np.array([0., -19., -20., -7., 0.])
    result = FitnessCalculator((59, 61), -10, s12_target=-15).calculate(x, s11, s12)
    assert result.valid and result.s11_max == -12. and result.s12_max == -7.
    assert not result.target_met
    assert summarize_sparameter_band(x, s11, s12, (59, 61), -10, -15)["point_count"] == 3
    assert np.array_equal(x, original)


def test_inward_roundoff_cannot_shorten_matched_bandwidth():
    x = np.array([np.nextafter(59., 60), 60., np.nextafter(61., 60)])
    result = FitnessCalculator((59, 61), -10, bandwidth_target=2.).calculate(x, [-14.] * 3)
    assert result.valid and result.target_met and result.bandwidth == 2.


def test_lower_band_single_sample_and_profile_roundoff():
    x = np.array([58., np.nextafter(59., 60), 60., np.nextafter(61., 62)])
    values = np.array([-3., -12., -15., -14.])
    lower = FitnessCalculator((60, 61), -10, s11_lower_bands=[
        {"freq_band": [58, 59], "threshold": -5}]).calculate(x, values)
    assert lower.valid and not lower.target_met
    single = FitnessCalculator((61, 61), -10).calculate(x, values)
    assert single.valid and single.target_met and single.s11_max == -14.


def test_converted_axis_cannot_overflow_to_an_infinite_sample():
    with pytest.raises(ValueError, match="finite"):
        frequency_to_ghz([1., 1e307], "THz")
