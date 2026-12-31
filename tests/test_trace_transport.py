"""Real-valued S traces and structured CSV columns must survive transport."""
import csv
import json
from types import SimpleNamespace

import numpy as np
import pytest

from optimizer.adapters.hfss_adapter import HFSSAdapter
from optimizer.dashboard.state_bridge import DashboardStateWriter, rebuild_dashboard_snapshot
from optimizer.task_runner import OptimizationLogger, SimulationDataLogger


def _solution(unit):
    return SimpleNamespace(primary_sweep_values=[59000, 60000, 61000], units_sweeps={"Freq": unit},
                           variations=[{}], data_real=lambda: [-9, -12, -11])


@pytest.mark.parametrize("unit,origin", [("MHz", "aedt"), (None, "config")])
def test_frequency_unit_source_is_recorded(unit, origin):
    adapter = HFSSAdapter({"frequency_unit": "MHz"})
    freqs, values = adapter._extract_solution_series(_solution(unit))
    np.testing.assert_array_equal(freqs, [59, 60, 61])
    np.testing.assert_array_equal(values, [-9, -12, -11])
    assert adapter._last_trace_source["frequency_unit_original"] == "MHz"
    assert adapter._last_trace_source["frequency_unit_origin"] == origin


def test_conflicting_frequency_units_do_not_silently_rescale():
    adapter = HFSSAdapter({"frequency_unit": "GHz"})
    assert adapter._extract_solution_series(_solution("MHz")) == (None, None)


def test_magnitude_only_cannot_recover_signed_db():
    data = _solution("MHz")
    del data.data_real
    data.data_magnitude = lambda: [9, 12, 11]
    assert HFSSAdapter({})._extract_solution_series(data) == (None, None)


def test_coverage_counts_machine_roundoff_but_excludes_nearby_outside_sample():
    adapter = HFSSAdapter({"expected_freq_band": [59, 61], "min_band_points": 3})
    assert adapter._solution_frequency_coverage_ok([59, 60, np.nextafter(61., np.inf)], "s11")
    assert not adapter._solution_frequency_coverage_ok([59, 60, 61 + 1e-10], "s11")
    assert not adapter._solution_frequency_coverage_ok([59, 60, 60, 61], "s11")


def test_raw_csv_round_trip_for_arrays_and_missing_values(tmp_path):
    raw = SimulationDataLogger(str(tmp_path), ["length,mm", "w"], "opt", storage_format="csv")
    axis = np.array([59., 60., 61.])
    s11 = np.array([-12., -15.192, -8.])
    vector = np.array([0.00000013, 2.32938471924])
    try:
        raw.log_simulation(1, vector, axis, s11, s11 - 1, axis, s11 + 2)
        raw.log_simulation(2, None, axis, s11, None)
    finally:
        raw.close()
    with open(raw.full_path, encoding="utf8", newline="") as fp:
        row, empty = csv.DictReader(fp)
    assert None not in row and None not in empty
    assert [float(row[name]) for name in raw.param_names] == vector.tolist()
    for key, array in zip(("s_freqs", "s11", "s12", "g_freqs", "gain"), (axis, s11, s11-1, axis, s11+2)):
        assert json.loads(row[key]) == array.tolist()
    assert all(empty[key] == "" for key in (*raw.param_names, "s12", "g_freqs", "gain"))
    assert json.loads(empty["s11"]) == s11.tolist()


def test_optimization_log_csv_special_characters_and_checkpoint(tmp_path):
    path = tmp_path / "log.csv"
    log = OptimizationLogger(str(path), ["p,q"])
    phase = 'seed,"原始"\nnext'
    try:
        log.log(1, 0.1, params=[0.000000138], bo_diagnostics={"phase": phase})
        log.log(2, 0.2, is_checkpoint=True)
    finally:
        log.close()
    with path.open(encoding="utf8", newline="") as fp:
        row, checkpoint = csv.DictReader(fp)
    assert row["bo_phase"] == phase and float(row["p,q"]) == 0.000000138
    assert "multi_objective_metrics" not in row
    assert checkpoint["p,q"] == "" and checkpoint["checkpoint"] == "True"



def _write_close_results(directory):
    cfg = {"task_type": "opt", "parameters": [{"name": "x", "min": 0, "max": 3}],
           "target": {"freq_band": [59, 61], "s11_threshold": -10}}
    (directory / "config.json").write_text(json.dumps(cfg), encoding="utf8")
    history = OptimizationLogger(str(directory / "opt_history.csv"), ["x"])
    raw = SimulationDataLogger(str(directory), ["x"], "opt", storage_format="csv")
    try:
        for i, cost in enumerate((1.00000042, 1.00000021, 2.00000012), 1):
            history.log(1, cost, params=[i], component_costs={"violation_cost": cost},
                        raw_metrics={"depth_raw": 2e-9}, adaptive_scales={"gain": 1e-10},
                        objectives=[cost], constraint_violation=1e-10)
            raw.log_simulation(1, [i], np.array([59., 61.]), np.array([-11.-i, -15.]), None)
    finally:
        raw.close()
        history.close()


def test_near_tied_costs_do_not_switch_best_curve_after_restart(tmp_path):
    _write_close_results(tmp_path)
    state = rebuild_dashboard_snapshot(tmp_path)
    assert state["s11Curves"]["best"][0]["s11"] == -13
    assert state["s11Curves"]["last"][0]["s11"] == -14
    assert state["current"]["fitness"] == 2.00000012
    assert state["metrics"]["best_fitness"]["value"] == 1.00000021
    assert state["metrics"]["current_fitness"]["value"] == 2.00000012
    assert state["current"]["adaptive_scales"]["gain"] == 1e-10
    item = state["fitnessHistory"][1]
    assert item["fitness"] == item["component_costs"]["violation_cost"] == 1.00000021
    assert item["raw_metrics"]["depth_raw"] == 2e-9
    assert item["objectives"] == [1.00000021]
    assert item["constraint_violation"] == 1e-10


@pytest.mark.parametrize("multi", [False, True])
def test_summary_sourced_best_curve_is_independent_of_last_row(tmp_path, multi):
    _write_close_results(tmp_path)
    cfg = json.loads((tmp_path / "config.json").read_text(encoding="utf8"))
    cfg["target"]["multi_objective"] = {"enabled": multi}
    (tmp_path / "config.json").write_text(json.dumps(cfg), encoding="utf8")
    # A final representative or rescored candidate can differ from the running minimum.
    summary = {"status": "Stopped", "best_params": [1], "best_sim_id": 1, "best_cost": 0.123}
    (tmp_path / "optimization_summary.json").write_text(json.dumps(summary), encoding="utf8")
    state = rebuild_dashboard_snapshot(tmp_path)
    assert state["s11Curves"]["best"][0]["s11"] == -12
    assert state["s11Curves"]["last"][0]["s11"] == -14
    assert state["current"]["params"] == {"x": 3.0}


def test_old_rounded_costs_use_exact_parameter_match_from_summary(tmp_path):
    _write_close_results(tmp_path)
    (tmp_path / "opt_history.csv").write_text("sim_id,iter,cost,x\n1,1,1,1\n2,1,1,2\n3,1,2,3\n", encoding="utf8")
    summary = {"status": "Completed", "best_params": [2], "best_cost": 1.00000021}
    (tmp_path / "optimization_summary.json").write_text(json.dumps(summary), encoding="utf8")
    state = rebuild_dashboard_snapshot(tmp_path)
    assert state["s11Curves"]["best"][0]["s11"] == -13
    assert state["s11Curves"]["last"][0]["s11"] == -14


def test_live_selection_keeps_last_and_representative_separate(tmp_path):
    writer = DashboardStateWriter(tmp_path, {"task_type": "opt", "target": {"freq_band": [59, 61]}})
    axis = np.array([59., 61.])
    for i in (1, 2):
        writer.record_simulation(sim_id=i, iter_id=1, params=np.array([i]), param_names=["x"],
                                 freqs=axis, s11=np.array([-10.-i, -14.]), s12=None,
                                 fitness=SimpleNamespace(cost=-i))
    writer.select_representative({"freqs": axis, "s11": [-11., -14.], "s12": [-20., -24.]}, -1.)
    writer.finalize()
    state = json.loads(writer.state_path.read_text(encoding="utf8"))
    assert state["s11Curves"]["best"][0]["s11"] == -11
    assert state["s11Curves"]["last"][0]["s11"] == -12
    assert state["s12Curves"]["best"][0]["s12"] == -20
    assert state["current"]["params"] == {"x": 2.0}


def test_no_unrelated_curve_when_summary_came_from_another_run(tmp_path):
    _write_close_results(tmp_path)
    summary = {"status": "Completed", "best_params": [0.5], "best_sim_id": 1, "best_cost": 0.1}
    (tmp_path / "optimization_summary.json").write_text(json.dumps(summary), encoding="utf8")
    state = rebuild_dashboard_snapshot(tmp_path)
    assert not state["s11Curves"]["best"]
    assert state["s11Curves"]["last"][0]["s11"] == -14


def test_multi_objective_history_preserves_full_vector_and_named_metrics(tmp_path):
    cfg = {"task_type": "opt", "target": {"multi_objective": {"enabled": True}}}
    (tmp_path / "config.json").write_text(json.dumps(cfg), encoding="utf8")
    log = OptimizationLogger(str(tmp_path / "opt_history.csv"), [], multi_objective=True)
    goals = [-12.3, -13., -14., 1.0e-13]
    named = dict(zip(['worst, "dB"', "mean", "edge", "gap"], goals))
    try:
        log.log(1, sum(goals) + 0.3, objectives=goals, constraint_violation=0.3,
                raw_metrics={"coverage_gap": 0.1, "gain_shortfall": 0.2}, objective_metrics=named)
    finally:
        log.close()
    current = rebuild_dashboard_snapshot(tmp_path)["current"]
    assert current["objectives"] == goals
    assert current["extra_metrics"]["objective_metrics"] == named
    assert current["raw_metrics"] == {"coverage_gap": 0.1, "gain_shortfall": 0.2}


@pytest.mark.parametrize("payload", [
    None, "{", "[]", '{"objectives":[NaN]}',
    '{"objectives":[-9,-7],"constraint_details":{"gap":true,"other":1},"objective_metrics":{}}',
    '{"objectives":[-9,-7],"constraint_details":{"gap":2},"objective_metrics":{"score":NaN}}',
    '{"objectives":[-9,-7],"constraint_details":{"gap":0},"objective_metrics":{}}',
    '{"objectives":[-9,-8],"constraint_details":{"gap":2},"objective_metrics":{}}',
])
def test_old_or_damaged_multi_objective_rows_keep_scores_without_fake_details(tmp_path, payload):
    cfg = {"task_type": "opt", "target": {"multi_objective": {"enabled": True}}}
    (tmp_path / "config.json").write_text(json.dumps(cfg), encoding="utf8")
    with (tmp_path / "opt_history.csv").open("w", encoding="utf8", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(["sim_id", "iter", "cost", "objective_1", "objective_2", "constraint_violation",
                         "coverage_cost", "coverage_gap_raw"] + ([] if payload is None else ["multi_objective_metrics"]))
        writer.writerow([1, 1, -14., -9., -7., 2., 0., 0.] + ([] if payload is None else [payload]))
    current = rebuild_dashboard_snapshot(tmp_path)["current"]
    assert current["objectives"] == [-9., -7.]
    assert current["constraint_violation"] == 2.
    assert current["raw_metrics"] == current["component_costs"] == current["extra_metrics"] == {}
