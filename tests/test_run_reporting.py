"""Cross-check user-facing reports against the active objective and committed export."""
from importlib.util import find_spec
import json
from pathlib import Path
import re
import sys

import numpy as np
import pytest

from optimizer.core import FitnessCalculator
from optimizer.dashboard.serve_dashboard import _load_snapshot
from optimizer.dashboard.state_bridge import build_dashboard_snapshot, rebuild_dashboard_snapshot
from optimizer.reporting import algorithm_details, validation_markdown


def test_algorithm_guide_examples_are_configurable():
    from optimizer.task_config import validate_task_config
    from optimizer.task_runner import _prepare_optimization

    root = Path(__file__).resolve().parents[1]
    guide = (root / "docs/algorithms.md").read_text(encoding="utf8")
    template = (root / "configs/template_opt.json").read_text(encoding="utf8")
    examples = [json.loads(text) for text in re.findall(r"```json\n(.*?)\n```", guide, re.DOTALL)]
    assert {item["algorithm"]["method"] for item in examples if "algorithm" in item} == {
        "de", "pso", "bo", "cmaes", "nsga2"}
    assert len([item for item in examples if "history" in item]) == 1
    for item in examples:
        config = json.loads(template)
        if "history" in item:
            config.update(next(ex for ex in examples if ex.get("algorithm", {}).get("method") == "bo"))
        config.update(item)
        assert validate_task_config(config) == "opt"
        method = config["algorithm"]["method"]
        if method == "cmaes" and find_spec("cma") is None:
            continue
        _, calc, algorithm = _prepare_optimization(config)
        assert bool(calc.is_multi_objective) == (method == "nsga2")
        assert algorithm_details(config)["method"] == method
        assert algorithm is not None
    for ref in re.findall(r"\]\(([^)#]+)\)", guide):
        assert (root / "docs" / ref).is_file(), ref


def test_plot_output_is_headless_and_an_interrupted_render_preserves_previous_image(tmp_path, monkeypatch):
    from optimizer.plots import plot_figure, finish_plot

    monkeypatch.setitem(sys.modules, "matplotlib.pyplot", None)
    path = tmp_path / "plots" / "curve.png"
    figure = plot_figure((3, 2), path)
    figure.subplots().plot([1, 2], [2, 1])
    finish_plot(figure, path)
    original = path.read_bytes()
    assert original.startswith(b"\x89PNG\r\n\x1a\n")
    assert not figure.axes

    def interrupted(dest, **kwargs):
        Path(dest).write_bytes(b"incomplete")
        raise OSError("interrupted")

    other = plot_figure((3, 2), path)
    monkeypatch.setattr(other, "savefig", interrupted)
    with pytest.raises(OSError, match="interrupted"):
        finish_plot(other, path)
    assert path.read_bytes() == original
    assert list(path.parent.iterdir()) == [path]


def test_export_html_is_standalone_read_only_and_escapes_embedded_data(tmp_path, monkeypatch):
    from optimizer.dashboard import serve_dashboard as server

    run = tmp_path / "run"
    run.mkdir()
    path = run / "val_dashboard_state.json"
    title = 'sample </script><span>curve</span> & 中文'
    snapshot = {"task_type": "val", "title": title, "status": {"label": "Running"},
                "runtime": {"run_started_at": "2026-01-01T12:00:00", "active_sim_started_at": "12:00"}}
    path.write_text(json.dumps(snapshot), encoding="utf8")
    out = tmp_path / "view.html"
    monkeypatch.setattr(sys, "argv", ["dashboard", "--task-dir", str(run), "--export-html", str(out)])
    assert server.main() == 0
    html = out.read_text(encoding="utf8")
    data = json.loads(re.search(r'id="dashboard-offline">(.*?)</script>', html, re.DOTALL).group(1))
    assert data["mode"] == "离线快照" and data["title"] == title
    assert data["runtime"]["run_started_at"] is None
    assert data["runtime"]["active_sim_started_at"] is None
    assert 'connect-src \'none\'' in html and '<script src=' not in html and 'href="./styles.css"' not in html
    assert title not in html
    assert json.loads(path.read_text(encoding="utf8")) == snapshot
    with pytest.raises(FileExistsError):
        server.export_html(run, out)
    assert out.read_text(encoding="utf8") == html
    with pytest.raises(ValueError, match="html"):
        server.export_html(run, tmp_path / "report.md")
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(ValueError, match="snapshot"):
        server.export_html(empty, tmp_path / "empty.html")
    assert not (tmp_path / "empty.html").exists()


@pytest.mark.parametrize("algorithm,variant", [
    ({}, "jade"), ({"method": "de", "strategy": "current-to-pbest/1/bin"}, "jade"),
    ({"method": "de", "strategy": "current_to_pbest_1_bin"}, "jade"),
    ({"method": "de", "strategy": "best1bin"}, "best1bin"),
    ({"method": "de", "strategy": "rand1bin"}, "rand1bin"),
    ({"method": "pso"}, ""), ({"method": "bo"}, "tr"), ({"method": "bo", "strategy": "global"}, "global"),
    ({"method": "cmaes"}, "local"), ({"method": "cmaes", "mode": "global"}, "global"),
    ({"method": "nsga2"}, "constraint_domination"),
])
def test_method_and_seed_are_in_snapshot(algorithm, variant):
    config = {"algorithm": {**algorithm, "advanced": {"seed": 0}}}
    actual = build_dashboard_snapshot(config=config)["algorithm"]
    assert actual["variant"] == variant
    assert actual["seed"] == 0
    assert actual["display_name"] == algorithm_details(config)["display_name"]


def test_report_matches_stage_profile_and_uses_tightest_margin_instead_of_worst_s11():
    calc = FitnessCalculator((55., 65.), -10.,
        stages=[{"freq_band": [59., 61.], "s11_profile": {"edge_points": [
            {"freq": 59., "threshold": -14.}, {"freq": 59., "threshold": -15.}]}}])
    axis = np.array([58., np.nextafter(59., 0), 60., 61., 62.])
    result = calc.summarize_s11_band(axis, [0., -14., -20., -10., 0.])
    assert result == {"samples": 3, "passed": 2, "margin_db": -1., "limiting_ghz": 59., "worst_db": -10.}
    assert calc.summarize_s11_band([57., 63.], [-12., -15.]) is None
    assert calc.summarize_s11_band([60.], [np.nan]) is None
    state = build_dashboard_snapshot(config={"target": {"freq_band": [55, 65]}},
        optimization_summary={"evaluation_target": calc.evaluation_target()})
    assert state["target"]["freq_band"] == [59., 61.]
    assert state["target"]["s11_profile"]["edge_points"][-1]["threshold"] == -15


def test_sweep_report_compares_real_param_combinations_and_skips_metadata(tmp_path):
    from optimizer.reporting import sweep_markdown

    cfg = {"name": "sample | sweep", "study": {"freq_band": [59, 61]}}
    rows = [{"record_type": "far_field_meta"}]
    rows += [{"sim_id": i, "params": {"x": f"{i}mm", "y": "1.5mm"},
              "sweep_summary": {"s11_worst_db": -i, "s11_pass_count": 3, "point_count": 4}}
             for i in range(1, 22)]
    rows[1]["sweep_summary"]["s12_worst_db"] = -15
    (tmp_path / "sweep_summary.csv").touch()
    failed = [{"sim_id": 22, "failure_reason": "failed | <invalid>"}]
    report = sweep_markdown(cfg, rows, tmp_path, 23, failed, "user_stop")
    assert "21 个有效扫点" in report and "1 个失败" in report and "1 个未执行" in report
    assert "前 20" in report and "x = 21mm，y = 1.5mm" in report and "x = 1mm，" not in report
    assert "3 / 4" in report and "最差 S12" in report and "最差 S11 最低，为 -21.00 dB" in report
    assert "(sweep_summary.csv)" in report and "(sweep_summary.png)" not in report
    assert "<invalid>" not in report and "用户请求停止" in report and rows[1]["sim_id"] == 1
    assert "S12" not in sweep_markdown(cfg, rows[-1:], tmp_path, 1)
    assert "0 个有效扫点" in sweep_markdown(cfg, [], tmp_path, 1, failed)


def test_validation_markdown_preserves_order_escapes_names_and_lists_unfinished_cases(tmp_path):
    (tmp_path / "cases.jsonl").touch()
    rows = [{"case_name": "a | b", "case_index": 1, "cost": 2., "target_met": False, "s11_max": -9.},
            {"case_name": "a | b", "case_index": 3, "cost": 1., "target_met": True, "s11_max": -11.}]
    report = validation_markdown({"name": "run", "cases": [{}] * 4, "evaluation_mode": "existing_results"},
        rows, tmp_path, [{"case_name": "bad\nentry", "case_index": 2,
                         "failure_reason": "invalid <data> | [link](url)"}], "deadline")
    assert "1 项达标" in report and "1 项有效但未达标" in report
    assert "1 项失败" in report and "1 项未执行" in report
    assert report.index("| 1 |") < report.index("| 3 |")
    assert r"a \| b" in report and "<data>" not in report and "[link](url)" not in report
    assert "bad entry" in report and "读取已有结果" in report and "截止时间" in report
    assert "S12" not in report and "峰值损失" not in report and "最大指向" not in report
    assert "(cases.jsonl)" in report and "(val_results.csv)" not in report and str(tmp_path) not in report


@pytest.mark.parametrize("wrong", ["params", "result_params", "role", "cost", "empty", "duplicate", None])
def test_rebuilt_verified_curves_require_matching_final_record(tmp_path, wrong):
    config = {"task_type": "opt", "parameters": [{"name": "x", "unit": "mm"}],
              "target": {"freq_band": [1100., 1200.]}, "algorithm": {"method": "bo", "strategy": "global"}}
    summary = {"status": "Stopped", "termination_reason": "max_simulations", "best_params": [1.],
               "best_cost": 1., "export_verified": True, "target_met": True}
    event = {"record_type": "case_finished", "case_role": "export_verification", "status": "completed",
             "params": [1.], "evaluation": {"valid": True, "cost": 1., "target_met": True},
             "padding": "a" * 17000,
             "result": {"params": [1.], "s_freqs": [1100., 1200.], "s11": [-13., -14.]}}
    if wrong == "params":
        event["params"] = [2.]
    if wrong == "result_params":
        event["result"]["params"] = [2.]
    if wrong == "role":
        event["case_role"] = "periodic_export_verification"
    if wrong == "cost":
        event["evaluation"]["cost"] = 2.
    if wrong == "empty":
        event["result"]["s11"] = []
    if wrong == "duplicate":
        event["result"]["s_freqs"] = [1100., 1100.]
    for file, payload in [("config.json", config), ("optimization_summary.json", summary)]:
        (tmp_path / file).write_text(json.dumps(payload), encoding="utf8")
    terminal = {"record_type": "task_finished", "status": "Stopped"}
    (tmp_path / "cases.jsonl").write_text(json.dumps(event) + "\n" + json.dumps(terminal) + "\n", encoding="utf8")
    rebuilt = rebuild_dashboard_snapshot(tmp_path)
    snapshot = tmp_path / "opt_dashboard_state.json"
    legacy = {"task_type": "opt", "parameters": config["parameters"], "status": {"label": "Stopped"},
              "algorithm": {"method": "bo"}, "runtime": {}, "s11Curves": {"best": []}}
    snapshot.write_text(json.dumps(legacy), encoding="utf8")
    for state in (rebuilt, _load_snapshot(tmp_path)):
        assert state["algorithm"]["display_name"] == "BO · 全局"
        assert "cache_reused" not in state["runtime"]
        if wrong:
            assert not state["s11Curves"]["best"]
            assert state["selection"]["trace_source"] != "export_verification"
        else:
            assert state["s11Curves"]["best"][0]["freq"] == 1100.
            assert state["selection"]["trace_source"] == "export_verification"
    assert json.loads(snapshot.read_text(encoding="utf8")) == legacy
