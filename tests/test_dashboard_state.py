"""Dashboard state consistency tests using synthetic runs and a loopback HTTP server."""
import json
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pytest

from optimizer.dashboard.serve_dashboard import DashboardHandler
from optimizer.dashboard.state_bridge import (
    TaskDashboardStateWriter,
    _band_worst,
    rebuild_dashboard_snapshot,
)


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def journal(path, *events):
    (path / "cases.jsonl").write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")


def terminal(label):
    return {"record_type": "task_finished", "status": label, "finished_at_unix": 1700000000}


def test_band_worst_is_consistent_with_scoring():
    points = [{"freq": 61.0 + 1e-14, "s11": -3}, {"freq": 60, "s11": -14}, {"freq": 61.0 + 1e-7, "s11": -1}]
    assert _band_worst({"points": points}, [59, 61])["value"] == "-3.00 dB"
    assert _band_worst({"points": points}, [62, 63])["value"] == "N/A"


@pytest.mark.parametrize("task", ["opt", "val", "sweep"])
@pytest.mark.parametrize("status", ["Failed", "Completed", "Stopped"])
def test_reconstruction_prefers_terminal_evidence(tmp_path, task, status):
    write(tmp_path / "config.json", {"name": "test", "task_type": task})
    current = rebuild_dashboard_snapshot(tmp_path)
    assert current["status"]["label"] == "Waiting"
    assert current["runtime"]["finished_at"] is None
    journal(tmp_path, {"record_type": "case_started", "case_id": 1})
    current = rebuild_dashboard_snapshot(tmp_path)
    assert current["status"]["label"] == "Incomplete"
    assert current["runtime"]["finished_at"] is None

    write(tmp_path / "summary.json", {"status": "Completed"})
    journal(tmp_path, terminal(status))
    restored = rebuild_dashboard_snapshot(tmp_path)
    assert restored["status"]["label"] == status
    assert restored["runtime"]["finished_at"]


def test_optimizer_fallback_uses_correct_summary(tmp_path):
    write(tmp_path / "config.json", {"task_type": "opt"})
    write(tmp_path / "summary.json", {"status": "Completed"})
    write(tmp_path / "optimization_summary.json", {"status": "Failed", "termination_reason": "failure_budget"})
    status = rebuild_dashboard_snapshot(tmp_path)["status"]
    assert status["label"] == "Failed"
    assert status["detail"] == "failure_budget"


def test_duplicate_case_names_and_last_failure_preserve_correct_curve(tmp_path):
    write(tmp_path / "config.json", {"task_type": "val", "cases": [{"name": "A"}] * 3})
    (tmp_path / "val_results.csv").write_text(
        "case_name,sim_id,cost,target_met\nA,1,0,true\nA,2,42,false\n", encoding="utf-8"
    )
    records = [{"sim_id": i, "case_name": "A", "s_freqs": [55., 65.], "s11": [value] * 2}
               for i, value in enumerate([-14, -3], 1)]
    (tmp_path / "val_data.jsonl").write_text("".join(json.dumps(row) + "\n" for row in records), encoding="utf-8")
    journal(tmp_path, {"record_type": "case_finished", "case_id": 3, "status": "failed"}, terminal("Failed"))
    result = rebuild_dashboard_snapshot(tmp_path)
    assert result["s11Curves"]["best"][0]["s11"] == -14
    assert result["s11Curves"]["last"][0]["s11"] == -3
    assert result["runtime"]["completed_simulations"] == 2
    assert result["runtime"]["failed_simulations"] == 1
    assert result["runtime"]["processed_simulations"] == result["runtime"]["max_simulations"] == 3
    assert result["runtime"]["progress_percent"] == 100


def test_pre_deadline_sweep_preserves_plan_and_zero_attempts(tmp_path):
    write(tmp_path / "config.json", {"task_type": "sweep", "study": {
        "mode": "grid", "variables": [
            {"name": "x", "start": 1, "stop": 3, "step": 1},
            {"name": "y", "start": 1, "stop": 2, "step": 1},
        ]}})
    journal(tmp_path, terminal("Stopped"))
    result = rebuild_dashboard_snapshot(tmp_path)
    assert result["runtime"]["max_simulations"] == 6
    assert result["runtime"]["processed_simulations"] == 0
    assert result["runtime"]["progress_percent"] == 0


def test_live_counts_include_final_failure_and_ignore_id_gaps(tmp_path):
    writer = TaskDashboardStateWriter(tmp_path, {"task_type": "sweep"}, max_simulations=2)
    writer.record_result(sim_id=9, current={}, freqs=[59, 61], s11=[-14, -13], s12=None, metric_value=-13)
    writer.begin_simulation(sim_id=10)
    writer.record_failure(sim_id=10)
    writer.finalize("Failed", "one failure")
    result = json.loads(writer.state_path.read_text(encoding="utf-8"))
    assert result["runtime"]["completed_simulations"] == 1
    assert result["runtime"]["processed_simulations"] == 2
    assert result["runtime"]["failed_simulations"] == 1
    assert result["runtime"]["progress_percent"] == 100


@pytest.fixture
def run_server(tmp_path):
    task = tmp_path / "测试 task"
    task.mkdir()
    write(task / "config.json", {"task_type": "val", "name": "test"})
    handler = partial(DashboardHandler, dashboard_dir=str(Path(__file__).parents[1] / "optimizer/dashboard"),
                      task_dir=str(task))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = Thread(target=partial(server.serve_forever, poll_interval=0.02), daemon=True)
    thread.start()

    def fetch(route="/api/state", **query):
        url = f"http://127.0.0.1:{server.server_port}{route}"
        if query:
            url += "?" + urlencode(query)
        with urlopen(Request(url, method="POST" if route == "/api/control/stop" else "GET"), timeout=3) as response:
            if route == "/":
                return response.geturl()
            return json.load(response)

    try:
        yield task, fetch
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_dashboard_get_is_read_only_and_root_binds_current_task(run_server):
    task, fetch = run_server
    assert urlencode({"task_dir": str(task)}) in fetch("/")
    assert fetch()["status"]["label"] == "Waiting"
    assert [entry.name for entry in task.iterdir()] == ["config.json"]
    with pytest.raises(HTTPError) as exc:
        fetch(state_file=str(task / "missing.json"))
    assert exc.value.code == 404
    assert not (task / "missing.json").exists()


def test_stop_is_idempotent_and_never_changes_runner_snapshot(run_server):
    task, fetch = run_server
    state_path = task / "val_dashboard_state.json"
    write(state_path, {"status": {"label": "Running"}, "runtime": {}})
    original = state_path.read_bytes()
    initial = fetch("/api/control/stop")
    assert initial["ok"]
    assert fetch("/api/control/stop") == initial
    assert fetch()["status"]["label"] == "Stopping"
    assert state_path.read_bytes() == original

    journal(task, terminal("Failed"))
    assert fetch()["status"]["label"] == "Failed"
    assert fetch("/api/control/stop")["finished"]
    assert state_path.read_bytes() == original


@pytest.mark.parametrize("label", ["Completed", "Failed", "Stopped"])
def test_terminal_post_does_not_create_control_file(run_server, label):
    task, fetch = run_server
    write(task / "val_dashboard_state.json", {"status": {"label": label}, "runtime": {}})
    result = fetch("/api/control/stop")
    assert result["finished"] and not result["ok"]
    assert fetch()["status"]["label"] == label
    assert not (task / "val_dashboard_control.json").exists()


def test_other_run_not_selectable_with_bound_server(run_server):
    task, fetch = run_server
    other = task.parent / "other"
    other.mkdir()
    write(other / "val_dashboard_state.json", {"status": {"label": "Running"}, "runtime": {}})
    for endpoint, query in [("/api/state", {"task_dir": other}), ("/api/control/stop", {"task_dir": other}),
                            ("/api/state", {"state_file": other / "val_dashboard_state.json"})]:
        with pytest.raises(HTTPError) as exc:
            fetch(endpoint, **query)
        assert exc.value.code == 403
    assert not (other / "val_dashboard_control.json").exists()


@pytest.mark.parametrize("vectors", ['"[55, 65]","[-14, -12]"', '[55, 65],[-14, -12]'])
def test_raw_csv_restores_curves_for_quoted_and_legacy_vectors(tmp_path, vectors):
    write(tmp_path / "config.json", {"task_type": "opt"})
    (tmp_path / "opt_history.csv").write_text("sim_id,iter,cost\n1,1,5\n", encoding="utf-8")
    (tmp_path / "opt_data.csv").write_text(
        f"sim_id,iter,s_freqs,s11,s12,g_freqs,gain\n1,1,{vectors},,,\n", encoding="utf-8"
    )
    result = rebuild_dashboard_snapshot(tmp_path)
    assert result["s11Curves"]["best"] == [{"freq": 55, "s11": -14}, {"freq": 65, "s11": -12}]
    assert result["status"]["label"] == "Incomplete"


def test_legacy_snapshot_without_runtime_preserves_known_terminal(run_server):
    task, fetch = run_server
    write(task / "dashboard_state.json", {"status": {"label": "Stopped"}, "metrics": {}})
    assert fetch()["status"]["label"] == "Stopped"
    assert fetch("/api/control/stop")["finished"]
