import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from optimizer import task_runner
from optimizer.core import FitnessResult, ParameterManager
from optimizer.adapters.hfss_adapter import HFSSAdapter
from optimizer.results import TraceData, ResultBundle
from fake_parameter_state import FakeParameterState


class Adapter(FakeParameterState):
    def __init__(self):
        self.config = {"param_names": ["x"], "param_units": ["mm"]}
        self.current_params = None
        self.best_params = None
        self.best_fitness = float("inf")
        self.fail = False
        self.saves = 0
        self.solves = 0
        self.save_ok = True

    def set_parameters(self, params):
        self.current_params = params.copy()
        return True

    def simulate(self):
        self.solves += 1
        if self.fail:
            return None, None, None
        return np.array([55, 60, 65]), np.full(3, -12), None

    def update_best(self, params, cost):
        if cost < self.best_fitness:
            self.best_params, self.best_fitness = params.copy(), cost
            return True
        return False

    def save_best_result(self, **kwargs):
        self.saves += 1
        return self.save_ok


class Algorithm:
    name = "Constant"
    is_multi_objective = False

    def __init__(self):
        self.costs = []

    def suggest_population(self):
        return np.array([[0.2]])

    def update(self, results):
        self.costs.append(results[0].cost)


class ChangingEvaluator:
    is_multi_objective = False
    active_stage = SimpleNamespace(name="final", s11_target=-20, s12_target=None, freq_band=(55, 65))

    def __init__(self):
        self.calls = 0

    def calculate(self, *args, **kwargs):
        self.calls += 1
        return FitnessResult(cost=float(self.calls), s11_max=-12)

    def advance_stage(self):
        return False


def config(path, method="de", **options):
    return {"name": "safeguards", "task_type": "opt",
        "parameters": [{"name": "x", "min": 0, "max": 1, "resolution": 0.01}],
        "target": {"freq_band": [55, 65], "s11_threshold": -20},
        "algorithm": {"method": method, "max_iterations": 2, "early_stop_patience": 0},
        "optimization": {"task_output_dir": str(path), "save_best_on_exit": False, **options},
        "output": {"save_data": False, "plot_fitness_trend": False},
        "simulator": {"hfss": {"setup_name": "Setup1"}}}


def run(task, adapter=None, algorithm=None, evaluator=None):
    adapter, algorithm, evaluator = adapter or Adapter(), algorithm or Algorithm(), evaluator or ChangingEvaluator()
    task_runner.run_optimization(task, adapter, ParameterManager(task["parameters"]), evaluator, algorithm)
    return adapter, algorithm, evaluator


@pytest.mark.parametrize("raw_format", ["jsonl", "csv", None])
def test_bo_diagnostics_survive_dashboard_rebuild_and_do_not_depend_on_raw_storage(tmp_path, raw_format):
    from optimizer.dashboard.state_bridge import rebuild_dashboard_snapshot

    task = config(tmp_path, method="bo", initial_point=[0.2])
    task["algorithm"].update(n_initial=4, max_simulations=1)
    task["output"].update(save_data=raw_format is not None, raw_data_format=raw_format or "jsonl")
    (tmp_path / "config.json").write_text(json.dumps(task), encoding="utf8")
    algo = task_runner.create_algorithm(task, ParameterManager(task["parameters"]))
    run(task, algorithm=algo)
    rebuilt = rebuild_dashboard_snapshot(tmp_path)
    diagnostics = rebuilt["current"]["extra_metrics"]["bo_diagnostics"]
    assert diagnostics["phase"] == "seed" and diagnostics["candidate_source"] == "seed"
    assert diagnostics["summary"]["observations"] == 0
    assert diagnostics == rebuilt["fitnessHistory"][-1]["extra_metrics"]["bo_diagnostics"]
    if raw_format == "jsonl":
        raw = json.loads((tmp_path / "opt_data.jsonl").read_text(encoding="utf8"))
        assert raw["bo_diagnostics"] == diagnostics


def test_persistent_failure_is_bounded_even_without_deadline(tmp_path):
    adapter = Adapter()
    adapter.fail = True
    task = config(tmp_path, max_consecutive_failures=3)
    task["algorithm"]["max_iterations"] = 10  # failure budget precedes the generation budget
    run(task, adapter)
    assert adapter.solves == 3
    summary = json.loads((tmp_path / "optimization_summary.json").read_text())
    assert summary["status"] == "Failed"
    assert summary["termination_reason"] == "failure_budget"
    assert summary["attempts"] == 3 and summary["failures"] == 3


def test_failed_solve_consumes_simulation_budget(tmp_path):
    adapter = Adapter()
    adapter.fail = True
    task = config(tmp_path)
    task["algorithm"]["max_simulations"] = 1
    run(task, adapter)
    assert adapter.solves == 1
    assert adapter.last_task_outcome["solve_attempts"] == 1
    assert adapter.last_task_outcome["status"] == "Failed"


def test_cache_reevaluates_raw_results_using_current_evaluator(tmp_path):
    adapter, algorithm, evaluator = run(config(tmp_path, method="cmaes"))
    assert adapter.solves == 1
    assert adapter.last_task_outcome["cache_reused"] == 1
    assert adapter.last_task_outcome["cache_rejected"] == 0
    assert algorithm.costs == [1, 2]
    assert evaluator.calls == 2


@pytest.mark.parametrize("storage", [None, "csv", "jsonl"])
def test_nsga_report_and_dashboard_do_not_mix_latest_pareto_and_verification_scores(tmp_path, storage):
    from optimizer.dashboard.state_bridge import rebuild_dashboard_snapshot

    class ChangingTrace(Adapter):
        def simulate(self):
            self.solves += 1
            value = (-25., -8., -22.)[self.solves - 1]
            return np.array([55., 60., 65.]), np.full(3, value), None

    task = config(tmp_path, method="nsga2", initial_point=[.2], save_best_on_exit=True, stop_on_target=False)
    if storage:
        task["output"].update(save_data=True, raw_data_format=storage)
    task["target"]["multi_objective"] = {"enabled": True,
        "objectives": [{"type": "s11_worst"}, {"type": "s11_avg"}]}
    task["algorithm"].update(max_simulations=2, population_size=4, advanced={"seed": 42})
    (tmp_path / "config.json").write_text(json.dumps(task), encoding="utf8")
    _, calc, algo = task_runner._prepare_optimization(task)
    adapter, _, _ = run(task, adapter=ChangingTrace(), algorithm=algo, evaluator=calc)
    assert adapter.solves == 3 and adapter.saves == 1
    summary = json.loads((tmp_path / "optimization_summary.json").read_text(encoding="utf8"))
    assert summary["best_sim_id"] == 1 and summary["best_objectives"] == [-22., -22.]
    assert summary["best_constraint_violation"] == 0
    report = (tmp_path / "opt_report.md").read_text(encoding="utf8")
    assert "| s11_worst | -22.0000 |" in report and "| s11_avg | -22.0000 |" in report
    live = json.loads((tmp_path / "opt_dashboard_state.json").read_text(encoding="utf8"))
    # The log must be sufficient even with no live state or optional raw data.
    (tmp_path / "opt_dashboard_state.json").unlink()
    rebuilt = rebuild_dashboard_snapshot(tmp_path)
    assert rebuilt["fitnessHistory"] == live["fitnessHistory"]
    for state in (live, rebuilt):
        assert state["current"]["component_costs"] == {}
        assert state["current"]["raw_metrics"] == state["current"]["extra_metrics"]["constraint_details"]
        assert state["current"]["raw_metrics"]["coverage_gap"] > 0
        assert state["current"]["extra_metrics"]["objective_metrics"] == {"s11_worst": -8., "s11_avg": -8.}
        assert state["selection"]["objectives"] == [-22., -22.]
        assert state["selection"]["constraint_violation"] == 0
        assert state["current"]["objectives"] == [-8., -8.]
        assert state["current"]["constraint_violation"] > 0


def test_final_report_and_dashboard_prefer_verification_trace_to_search_even_without_raw_log(tmp_path):
    from optimizer.core import FitnessCalculator
    from optimizer.dashboard.state_bridge import rebuild_dashboard_snapshot

    class VariableResultAdapter(Adapter):
        def simulate(self):
            self.solves += 1
            return np.array([55., 60., 65.]), np.full(3, -23. if self.solves == 1 else -17.), None

    task = config(tmp_path, method="de", save_best_on_exit=True, stop_on_target=False)
    task["algorithm"].update(strategy="rand1bin", advanced={"seed": 0})
    adapter, _, _ = run(task, adapter=VariableResultAdapter(), evaluator=FitnessCalculator((55, 65), -20))
    assert adapter.solves == 2
    summary = json.loads((tmp_path / "optimization_summary.json").read_text(encoding="utf8"))
    assert summary["export_verified"] and not summary["target_met"]
    assert summary["best_s11_band"]["margin_db"] == -3
    assert summary["best_s11_band"]["passed"] == 0
    report = (tmp_path / "opt_report.md").read_text(encoding="utf8")
    assert "未达标" in report and "已独立复验" in report and "随机种子 0" in report
    assert "| 0 / 3 | -17.00 dB | -3.00 dB | 55 GHz |" in report
    assert "| 1 | 1 | 1 | 2 |" in report and "复用结果 1 次" in report
    assert not (tmp_path / "opt_data.jsonl").exists()
    live = json.loads((tmp_path / "opt_dashboard_state.json").read_text(encoding="utf8"))
    restored = rebuild_dashboard_snapshot(tmp_path)
    for state in (live, restored):
        assert state["selection"]["trace_source"] == "export_verification"
        assert state["algorithm"]["display_name"] == "DE · rand1bin"
        assert state["algorithm"]["seed"] == 0
        assert state["s11Curves"]["best"][1]["s11"] == -17
        assert state["runtime"]["total_solve_attempts"] == 2
        assert state["runtime"]["cache_reused"] == 1
        assert state["runtime"]["cache_rejected"] == 0
    assert live["s11Curves"]["last"][1]["s11"] == -23
    assert not restored["s11Curves"]["last"]


@pytest.mark.parametrize("seed,rejections", [(0.2, 0), (0.204, 1)])
def test_bo_warm_start_does_not_replace_a_new_suggestion_with_the_imported_seed(
        tmp_path, monkeypatch, seed, rejections):
    task = config(tmp_path, method="bo", initial_point=[seed], max_attempts=3)
    task["algorithm"].update(n_initial=4, max_simulations=1)
    algo = task_runner.create_algorithm(task, ParameterManager(task["parameters"]))
    monkeypatch.setattr(algo, "_sobol_sample", lambda: np.array([0.7]))

    def load_history(config, algorithm, *args, **kwargs):
        algorithm.preload_history(np.array([[0.2]]), np.array([2.0]))
        config["algorithm"]["history_loaded"] = 1
        return {"loaded": 1, "requested_sources": 1, "accepted_sources": 1,
                "rejected_sources": 0, "skipped_out_of_bounds": 0, "skipped_invalid_rows": 0,
                "raw_history": [{"params": np.array([0.2]), "source_sim_id": 17}]}

    monkeypatch.setattr(task_runner, "_load_manual_bo_history", load_history)
    adapter, _, _ = run(task, algorithm=algo)
    assert adapter.solves == 1
    assert adapter.last_task_outcome["best_params"] == [0.7]
    assert adapter.last_task_outcome["cache_rejected"] == rejections
    assert adapter.last_task_outcome["cache_reused"] == 0
    assert adapter.last_task_outcome["attempts"] == 1 + rejections
    np.testing.assert_array_equal(algo.X_train, [[0.2], [0.7]])


def test_repeated_cached_candidates_have_a_finite_attempt_budget(tmp_path):
    task = config(tmp_path, max_attempts=3)
    task["algorithm"]["max_iterations"] = 100
    adapter, _, _ = run(task)
    assert adapter.solves == 1
    assert adapter.last_task_outcome["termination_reason"] == "attempt_budget"
    assert adapter.last_task_outcome["attempts"] == 3


def test_failed_final_save_is_a_failed_task_and_final_solve_runs_once(tmp_path):
    adapter = Adapter()
    adapter.save_ok = False
    task = config(tmp_path, method="cmaes", save_best_on_exit=True)
    task["algorithm"]["max_iterations"] = 1
    with pytest.raises(RuntimeError, match="could not be saved"):
        run(task, adapter)
    assert adapter.solves == 2  # one candidate and one complete final verification
    assert adapter.saves == 1
    summary = json.loads((tmp_path / "optimization_summary.json").read_text())
    assert summary["status"] == "Failed"
    dashboard = json.loads((tmp_path / "opt_dashboard_state.json").read_text())
    assert dashboard["status"]["label"] == "Failed"


def test_algorithm_update_failure_is_not_swallowed(tmp_path):
    algorithm = Algorithm()
    def fail_update(results):
        raise RuntimeError("injected tell failure")
    algorithm.update = fail_update
    with pytest.raises(RuntimeError, match="Algorithm update failed"):
        run(config(tmp_path), algorithm=algorithm)
    assert json.loads((tmp_path / "optimization_summary.json").read_text())["status"] == "Failed"


def test_adapter_save_requires_success_and_never_resolves_again(tmp_path):
    adapter = HFSSAdapter({"project_path": str(tmp_path / "source.aedt")})
    adapter.work_project_path = str(tmp_path / "work.aedt")
    adapter.current_params = adapter.best_params = np.array([0.2])
    adapter.capture_current_parameter_state = lambda: {"x": "0.2mm"}
    adapter.last_result_bundle = ResultBundle({"s11": TraceData("dB(S(1,1))", np.array([55, 65]),
                                              np.array([-12, -12]))},
        {"parameters": {"x": "0.2mm"}, "solved_this_call": True})
    calls = []
    def save():
        calls.append("save_work_project")
        return False
    adapter.app = SimpleNamespace(save_project=save)
    assert not adapter.save_best_result(output_path=str(tmp_path / "best.aedt"))
    assert calls == ["save_work_project"]
    def success():
        Path(adapter.work_project_path).write_bytes(b"verified best model")
        return True
    adapter.app.save_project = success
    assert adapter.save_best_result(output_path=str(tmp_path / "best.aedt"))
    # Restore/disconnect may save the active work project again. The best snapshot
    # must retain its solved point and must not become that active project.
    Path(adapter.work_project_path).write_bytes(b"restored baseline model")
    assert (tmp_path / "best.aedt").read_bytes() == b"verified best model"
    assert not adapter.save_best_result(output_path=str(tmp_path / "best.aedt"))


def test_best_snapshot_rejects_direct_source_and_mutation_during_save(tmp_path):
    adapter = HFSSAdapter({"project_path": str(tmp_path / "source.aedt")})
    adapter.work_project_path = adapter.original_project_path
    adapter.current_params = adapter.best_params = np.array([0.2])
    state = {"x": "0.2mm"}
    adapter.capture_current_parameter_state = lambda: state.copy()
    adapter.last_result_bundle = ResultBundle(
        {"s11": TraceData("dB(S(1,1))", np.array([55, 65]), np.array([-12, -12]))},
        {"parameters": state.copy(), "solved_this_call": True})
    def save():
        Path(adapter.work_project_path).write_bytes(b"model")
        state["x"] = "0.1mm"
        return True
    adapter.app = SimpleNamespace(save_project=save)
    assert not adapter.save_best_result(output_path=str(tmp_path / "best.aedt"))
    assert not Path(adapter.original_project_path).exists()
    adapter.work_project_path = str(tmp_path / "work.aedt")
    assert not adapter.save_best_result(output_path=str(tmp_path / "best.aedt"))
    assert not (tmp_path / "best.aedt").exists()


@pytest.mark.parametrize("fail", [False, True])
def test_preloaded_bo_points_do_not_count_as_new_successes(tmp_path, monkeypatch, fail):
    imported = {"params": np.array([.9]), "source_sim_id": 50, "cost": 1,
                "freqs": np.array([55., 60., 65.]), "s11": np.full(3, -14.),
                "s12": None, "extra_metrics": {}}

    def load_history(*args, **kwargs):
        return {"loaded": 1, "requested_sources": 1, "accepted_sources": 1,
                "rejected_sources": 0, "skipped_out_of_bounds": 0, "skipped_invalid_rows": 0,
                "raw_history": [imported]}

    monkeypatch.setattr(task_runner, "_load_manual_bo_history", load_history)
    adapter = Adapter()
    adapter.fail = fail
    task = config(tmp_path, method="bo")
    task["algorithm"]["max_simulations"] = 1
    run(task, adapter)
    summary = adapter.last_task_outcome
    assert summary["valid_simulations"] == int(not fail)
    assert summary["history_loaded"] == 1
    assert summary["solve_attempts"] == summary["total_solve_attempts"] == adapter.solves == 1
    assert summary["status"] == ("Failed" if fail else "Stopped")
    dashboard = json.loads((tmp_path / "opt_dashboard_state.json").read_text(encoding="utf8"))
    assert dashboard["runtime"]["completed_simulations"] == int(not fail)
    assert dashboard["runtime"]["failed_simulations"] == int(fail)
    assert dashboard["runtime"]["processed_simulations"] == 1
    assert dashboard["runtime"]["progress_percent"] == 100
