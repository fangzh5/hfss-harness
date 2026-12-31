"""Offline ownership tests. Only synthetic project files and a fake PyAEDT module."""
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest

from optimizer.adapters.hfss_adapter import HFSSAdapter
from scripts import create_vias_safely as vias


@pytest.fixture
def api(monkeypatch):
    core = ModuleType("ansys.aedt.core")
    core.settings = SimpleNamespace(use_grpc_api=True)
    core.Hfss = Mock()
    core.Desktop = Mock()
    for name in ("ansys", "ansys.aedt"):
        monkeypatch.setitem(sys.modules, name, ModuleType(name))
    monkeypatch.setitem(sys.modules, "ansys.aedt.core", core)
    monkeypatch.setattr(HFSSAdapter, "_process_ids", staticmethod(lambda: {14, 23}))
    return core


@pytest.fixture
def source(tmp_path):
    path = tmp_path / "sample.aedt"
    path.write_bytes(b"Synthetic source")
    yield path
    assert path.read_bytes() == b"Synthetic source"


def adapter_for(source, *, readonly=False, **opts):
    cfg = dict(project_path=str(source), design_name="Design1", new_desktop=True,
               use_grpc_api=False, close_projects=True, close_desktop=True)
    cfg.update(opts)
    return HFSSAdapter(cfg, {"task_type": "val", "work_dir": str(source.parent / "work"),
                            "evaluation_mode": "existing_results" if readonly else "solve"})


def fake_connection(api, *, pid=42, launched=True, valid=True, wrong=None):
    desktop = SimpleNamespace(aedt_process_id=pid, launched_by_pyaedt=launched,
                              release_desktop=Mock(return_value=True), project_list=Mock())
    app = SimpleNamespace(desktop_class=desktop, valid_design=valid, save_project=Mock(return_value=True),
                          modeler=SimpleNamespace(fit_all=Mock()), release_desktop=Mock(),
                          close_desktop=Mock(), analyze=Mock())

    def connect(**kwargs):
        path = Path(kwargs["project"])
        app.project_file = str(path.parent / "elsewhere" / path.name) if wrong == "project" else str(path)
        app.design_name = "Other" if wrong == "design" else kwargs["design"]
        desktop.project_list.return_value = [path.stem]
        return app

    api.Hfss.side_effect = connect
    return app, desktop


@pytest.mark.parametrize("key", ["new_desktop", "close_desktop", "close_projects", "remove_lock"])
def test_dangerous_options_never_interpret_false_string_as_true(source, key):
    with pytest.raises(ValueError, match=key):
        adapter_for(source, **{key: "false"})


def test_direct_readonly_connection_never_closes_borrowed_projects_or_unlocks(api, source):
    app, desktop = fake_connection(api, pid=14, launched=False)
    adapter = adapter_for(source, readonly=True, new_desktop=False, remove_lock=True)
    assert adapter.connect()
    assert not api.Hfss.call_args.kwargs["remove_lock"]
    assert api.settings.use_grpc_api is False
    adapter.disconnect()
    app.save_project.assert_not_called()
    app.modeler.fit_all.assert_not_called()
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)
    assert api.settings.use_grpc_api is True


@pytest.mark.parametrize("pid,launched", [(14, True), (42, False)])
def test_reused_or_unverified_desktop_cannot_be_claimed_as_new(api, source, pid, launched):
    app, desktop = fake_connection(api, pid=pid, launched=launched)
    adapter = adapter_for(source)
    assert not adapter.connect()
    assert adapter.app is None
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)
    app.save_project.assert_not_called()
    assert Path(adapter.work_project_path).exists()


@pytest.mark.parametrize("pid", [None, True, 0, -1, "14"])
def test_missing_pid_never_grants_close_or_cleanup(api, source, pid):
    app, desktop = fake_connection(api, pid=pid, launched=True)
    adapter = adapter_for(source)
    assert not adapter.connect()
    app.release_desktop.assert_called_once_with(close_projects=False, close_desktop=False)
    app.save_project.assert_not_called()
    app.close_desktop.assert_not_called()
    desktop.release_desktop.assert_not_called()
    assert Path(adapter.work_project_path).is_file()


@pytest.mark.parametrize("wrong", ["project", "design"])
def test_wrong_project_or_design_is_never_accepted(api, source, wrong):
    app, desktop = fake_connection(api, pid=14, launched=False, wrong=wrong)
    adapter = adapter_for(source, readonly=True, new_desktop=False, close_desktop=False, close_projects=False)
    assert not adapter.connect()
    assert adapter.app is None and not adapter._is_connected
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)
    app.save_project.assert_not_called()
    app.analyze.assert_not_called()


def test_invalid_design_releases_owned_desktop_without_save_and_keeps_neighbor_lock(api, source):
    app, desktop = fake_connection(api, valid=False)
    adapter = adapter_for(source, close_desktop=False, close_projects=False)
    sibling = source.parent / "work" / "sample_task_aux.aedt.lock"
    sibling.parent.mkdir()
    sibling.write_bytes(b"unrelated")
    assert not adapter.connect()
    desktop.release_desktop.assert_called_once_with(close_projects=True, close_on_exit=True)
    app.save_project.assert_not_called()
    app.modeler.fit_all.assert_not_called()
    assert adapter.app is None and not Path(adapter.work_project_path).exists()
    assert sibling.read_bytes() == b"unrelated"
    assert api.settings.use_grpc_api is True


def test_existing_work_lock_refuses_copy_even_with_remove_lock(api, source):
    lock = source.parent / "work" / "sample_task.aedt.lock"
    lock.parent.mkdir()
    lock.write_bytes(b"active")
    adapter = adapter_for(source, remove_lock=True)
    assert not adapter.connect()
    api.Hfss.assert_not_called()
    assert lock.read_bytes() == b"active"
    assert not lock.with_suffix("").exists()


@pytest.mark.parametrize("failure", ["unconfirmed", "still_running", "other_project"])
def test_unconfirmed_closure_never_removes_owned_files(api, source, monkeypatch, failure):
    app, desktop = fake_connection(api)
    adapter = adapter_for(source, close_desktop=1, close_projects=1)
    assert adapter.connect()
    if failure == "unconfirmed":
        desktop.release_desktop.return_value = False
    if failure == "still_running":
        monkeypatch.setattr(adapter, "_process_ids", lambda: {14, 23, 42})
    if failure == "other_project":
        desktop.project_list.return_value.append("user_work")
    lock = Path(adapter.work_project_path + ".lock")
    lock.write_bytes(b"busy")
    adapter.disconnect()
    assert lock.read_bytes() == b"busy"
    assert Path(adapter.work_project_path).is_file()
    if failure == "other_project":
        desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)
    app.close_desktop.assert_not_called()
    app.release_desktop.assert_not_called()


def test_same_name_at_a_different_location_must_survive_disconnect(api, source):
    app, desktop = fake_connection(api)
    adapter = adapter_for(source)
    assert adapter.connect()
    app.project_file = str(source.parent / "elsewhere" / Path(adapter.work_project_path).name)
    adapter.disconnect()
    app.save_project.assert_not_called()
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)
    assert Path(adapter.work_project_path).exists()


def test_changed_design_blocks_parameter_and_save_paths(api, source):
    app, desktop = fake_connection(api)
    adapter = adapter_for(source)
    assert adapter.connect()
    app.design_name = "AnotherDesign"
    assert not adapter.apply_parameter_values({"x": 1})
    assert "differs" in adapter.last_parameter_error
    adapter.disconnect()
    app.save_project.assert_not_called()


def test_native_design_name_overrides_stale_wrapper_cache(api, source):
    app, desktop = fake_connection(api)
    app.oproject = SimpleNamespace(GetPath=lambda: str(source.parent), GetName=lambda: source.stem)
    app.odesign = SimpleNamespace(GetName=lambda: "HFSS;Design1")
    adapter = adapter_for(source, readonly=True)
    assert adapter.connect()
    app.odesign.GetName = lambda: "HFSS;Another"
    assert not adapter.apply_parameter_values({"x": 1})
    assert "Native AEDT" in adapter.last_parameter_error
    adapter.disconnect()
    app.save_project.assert_not_called()


@pytest.mark.parametrize("confirmed", [True, False])
def test_project_only_close_must_be_confirmed_before_cleanup(api, source, confirmed):
    app, desktop = fake_connection(api)
    adapter = adapter_for(source, close_desktop=False, close_projects=True)
    assert adapter.connect()
    work = Path(adapter.work_project_path)
    desktop.odesktop = Mock()
    desktop.project_list.side_effect = [[work.stem], [] if confirmed else [work.stem]]
    adapter.disconnect()
    desktop.odesktop.CloseProject.assert_called_once_with(work.stem)
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)
    assert work.exists() is not confirmed


def via_args(source):
    return SimpleNamespace(project=source, design="Design1", path_name="trace", prefix="via",
                           variable=[], check_variable=[], ownership_manifest=None, aedt_process_id=14,
                           temp_root=source.parent / "tmp", runs_root=source.parent / "result",
                           close_project=True, aedt_version="2023.2", spacing_mm=0.4, spacing_rule="max",
                           radius="0.1mm", z_start="0mm", height="1mm", color=(0, 0, 255))


def via_manifest(args):
    return json.loads(next(args.runs_root.glob("*/manifest.json")).read_text("utf-8"))


@pytest.mark.parametrize("mode", ["pid", "collision", "wrong_path", "open_failed"])
def test_via_rejection_never_closes_a_project_not_opened_here(api, source, mode):
    args = via_args(source)
    desktop = api.Desktop.return_value
    desktop.aedt_process_id = 99 if mode == "pid" else 14
    desktop.release_desktop.return_value = True
    desktop.project_list.side_effect = lambda: ([Path(via_manifest(args)["working"]).stem]
                                                if mode in ("pid", "collision") else [])
    desktop.odesktop.OpenProject.side_effect = lambda p: (
        None if mode == "open_failed" else SimpleNamespace(GetName=lambda: Path(p).stem,
                                                           GetPath=lambda: str(source.parent)))
    with pytest.raises(RuntimeError):
        vias.run(args)
    assert via_manifest(args)["status"] == "failed"
    desktop.odesktop.CloseProject.assert_not_called()
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)


@pytest.mark.parametrize("mode", ["success", "first_close_failed", "final_close_failed", "release_failed"])
def test_via_acceptance_depends_on_reopen_and_requested_closure(api, source, monkeypatch, mode, capsys):
    args = via_args(source)
    desktop = api.Desktop.return_value
    desktop.aedt_process_id = 14
    desktop.release_desktop.return_value = mode != "release_failed"
    projects = {"unrelated"}
    desktop.project_list.side_effect = lambda: list(projects)
    desktop.design_list.return_value = [args.design]
    names_closed = []

    def open_project(path):
        p = Path(path)
        projects.add(p.stem)
        return SimpleNamespace(GetName=lambda: p.stem, GetPath=lambda: str(p.parent))

    def close_project(name):
        names_closed.append(name)
        if ((mode == "first_close_failed" and len(names_closed) == 1)
                or (mode == "final_close_failed" and len(names_closed) == 2)):
            return None  # COM can return None even if the inventory did not change.
        projects.remove(name)

    desktop.odesktop.OpenProject.side_effect = open_project
    desktop.odesktop.CloseProject.side_effect = close_project
    backend = Mock()
    backend.assert_isolated_workspace = Mock()
    backend.variables.return_value = {}
    backend.snapshot.return_value = {}
    backend.save.return_value = True
    plan = SimpleNamespace(names=["via_1"], centers_mm=[(0, 0, 0)], to_dict=lambda: {})
    for key, value in {
        "NativeViaBackend": backend, "parse_design_polyline": {}, "capture_live_path": ([], []),
        "build_via_plan": plan, "path_position_expressions": [("0mm", "0mm")],
        "write_via_plan_csv": None, "create_checked_vias": {"protected_before": {}},
        "verify_cylinder": None, "snapshot_differences": [],
    }.items():
        monkeypatch.setattr(vias, key, Mock(return_value=value))
    backend.inspect.return_value = {}
    if mode == "success":
        assert vias.run(args)["status"] == "passed_geometry"
        assert projects == {"unrelated"}
        assert via_manifest(args)["working_project_closed_without_additional_save"]
    else:
        with pytest.raises(RuntimeError):
            vias.run(args)
        assert via_manifest(args)["status"] == "failed"
        assert "passed_geometry" not in capsys.readouterr().out
    assert names_closed == [Path(via_manifest(args)["working"]).stem] * (1 if mode == "first_close_failed" else 2)
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)
