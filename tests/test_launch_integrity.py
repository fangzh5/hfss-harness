"""Launch preflight must precede files, a simulator or a change to caller state."""
import copy
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from optimizer import config_io, task_runner
from optimizer.core.parameter import ParameterManager
from optimizer.task_config import TaskConfigError, resolve_initial_point, validate_task_config


@pytest.fixture
def cfg(tmp_path, monkeypatch):
    monkeypatch.delenv("PY_AEDT_RUN_STAMP", raising=False)
    monkeypatch.delenv("PY_AEDT_TASK_OUTPUT_DIR", raising=False)
    return {
        "name": "launch", "task_type": "val", "target": {"freq_band": [59, 61]},
        "cases": [{"name": "base", "params": {"x": "1mm"}}],
        "simulator": {"hfss": {"new_desktop": True}},
        "optimization": {"work_dir": str(tmp_path / "work")},
        "output": {"output_dir": str(tmp_path / "runs")},
    }


def test_parallel_auto_stamps_are_unique_and_inputs_reusable(cfg, monkeypatch):
    monkeypatch.setattr(config_io, "resolve_run_stamp", lambda _: "same_second")
    original = copy.deepcopy(cfg)
    with ThreadPoolExecutor(max_workers=8) as pool:
        runs = list(pool.map(lambda _: config_io.reserve_run(cfg), range(12)))
    assert {r.stamp for r in runs} == {"same_second", *(f"same_second_{i:03}" for i in range(1, 12))}
    assert len({r.work for r in runs}) == len({r.output for r in runs}) == 12
    for run in runs:
        assert run.work.name == run.output.name == run.stamp
        assert json.loads((run.output / "input_config.json").read_text(encoding="utf8")) == original
    assert cfg == original


def test_only_one_explicit_stamp_wins(cfg):
    def launch(_):
        try:
            return config_io.reserve_run(cfg, run_stamp="reserved")
        except FileExistsError:
            return None

    with ThreadPoolExecutor(max_workers=8) as pool:
        winners = [run for run in pool.map(launch, range(12)) if run]
    assert len(winners) == 1
    assert winners[0].stamp == "reserved"


@pytest.mark.parametrize("filename", ["config.json", "cases.jsonl", "logs/console.log", "other/data.bin"])
def test_existing_run_is_immutable_before_adapter(cfg, tmp_path, monkeypatch, filename):
    target = tmp_path / "old"
    sentinel = target / filename
    sentinel.parent.mkdir(parents=True)
    sentinel.write_bytes(b"preserve existing data")
    monkeypatch.setattr(task_runner, "create_adapter", lambda *_: pytest.fail("unexpected simulator"))
    with pytest.raises(FileExistsError):
        task_runner.run_task(cfg, task_output_dir=target)
    assert [p for p in target.rglob("*") if p.is_file()] == [sentinel]
    assert sentinel.read_bytes() == b"preserve existing data"


@pytest.mark.parametrize("stamp", ["..", ".", "../out", "A/B", "A\\B", "X:run", " "])
def test_explicit_stamp_cannot_be_a_path(cfg, stamp):
    with pytest.raises(ValueError, match="run_stamp"):
        config_io.reserve_run(cfg, run_stamp=stamp)


def test_reusing_dict_does_not_nest_paths_or_mutate_input(cfg, monkeypatch):
    original = copy.deepcopy(cfg)
    captured = []
    adapter = SimpleNamespace(connect=lambda: True, disconnect=lambda: None)
    monkeypatch.setattr(task_runner, "create_adapter", lambda *_: adapter)
    monkeypatch.setattr(task_runner, "run_val_cases", lambda c, _: captured.append(c))
    for stamp in ("a", "b"):
        assert task_runner.run_task(cfg, run_stamp=stamp) == 0
    assert cfg == original
    for c, stamp in zip(captured, ("a", "b")):
        opts = c["optimization"]
        assert opts["run_stamp"] == stamp
        assert Path(opts["work_dir"]) == Path(original["optimization"]["work_dir"]) / "launch" / stamp
        out = Path(opts["task_output_dir"])
        assert json.loads((out / "input_config.json").read_text(encoding="utf8")) == original
        assert json.loads((out / "config.json").read_text(encoding="utf8")) == c


@pytest.mark.parametrize("options", [
    {"new_desktop": "false"}, {"non_graphical": "false"}, {"close_desktop": "0"},
    {"new_desktop": 0, "close_projects": 1}, {"new_desktop": 0, "close_desktop": True},
    {"new_desktop": False, "remove_lock": True}, {"remove_lock": True},
])
def test_unsafe_read_only_config_rejected_before_adapter(cfg, options, tmp_path, monkeypatch):
    cfg["evaluation_mode"] = "existing_results"
    cfg["simulator"]["hfss"].update(options)
    monkeypatch.setattr(task_runner, "create_adapter", lambda *_: pytest.fail("unexpected simulator"))
    with pytest.raises(TaskConfigError):
        task_runner.run_task(cfg)
    assert not list(tmp_path.iterdir())


def test_legacy_flags_and_flat_parameters(cfg):
    cfg["simulator"]["hfss"] = {"new_desktop": 0, "close_desktop": 0, "non_graphical": 1}
    cfg["cases"] = [{"name": "flat", "x": 1.0}]
    assert validate_task_config(cfg) == "val"
    cfg["cases"] = [{"name": "missing"}]
    with pytest.raises(TaskConfigError):
        validate_task_config(cfg)


@pytest.fixture
def manager():
    return ParameterManager([
        {"name": "x", "min": 0, "max": 1},
        {"name": "y", "min": 0, "max": 2, "constraint": "y >= x"},
    ])


@pytest.mark.parametrize("seed", [
    {"y": 1}, {"y": 1, "x": 1, "z": 1}, [0], [0, 1, 2], [[0], [1]], [[0], 1],
    [False, 1], [0, float("nan")], [0, float("inf")], [0, "1mm"], [-0.1, 1], [1, 0],
])
def test_invalid_initial_point_fails_preflight(manager, seed):
    with pytest.raises(TaskConfigError, match="initial_point"):
        resolve_initial_point({"initial_point": seed}, manager)


def test_named_seed_follows_parameter_order(manager):
    np.testing.assert_array_equal(resolve_initial_point({"seed_point": {"y": 1, "x": 0.5}}, manager), [0.5, 1])


def test_snapshot_update_is_atomic_on_write_failure(tmp_path, monkeypatch):
    previous = config_io.save_config_snapshot(tmp_path, {"case": "first"})
    original = previous.read_bytes()

    def interrupted(staged, destination):
        assert Path(destination) == previous
        assert previous.read_bytes() == original
        assert json.loads(Path(staged).read_text(encoding="utf-8")) == {"case": "second"}
        raise OSError("interrupted")

    monkeypatch.setattr(config_io.os, "replace", interrupted)
    with pytest.raises(OSError, match="interrupted"):
        config_io.save_config_snapshot(tmp_path, {"case": "second"})
    assert list(tmp_path.iterdir()) == [previous]
    assert previous.read_bytes() == original
