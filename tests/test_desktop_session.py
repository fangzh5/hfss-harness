"""No global close may follow uncertain ownership, PID changes, or a path collision."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from optimizer import desktop_session as ds


def desktop_for(target):
    project = SimpleNamespace(GetName=lambda: target.stem, GetPath=lambda: str(target.parent))
    api = SimpleNamespace(GetActiveProject=lambda: project, CloseProject=Mock(return_value=True))
    return SimpleNamespace(odesktop=api, project_list=Mock(return_value=[target.stem]),
        aedt_process_id=432, launched_by_pyaedt=True, release_desktop=Mock(return_value=True))


@pytest.mark.parametrize("pid,flag", [(None, True), (0, True), (True, True), (100, True), (432, False)])
def test_an_unowned_session_is_only_detached(tmp_path, monkeypatch, pid, flag):
    monkeypatch.setattr(ds, "process_ids", lambda: {100})
    desktop = desktop_for(tmp_path / "model.aedt")
    desktop.aedt_process_id, desktop.launched_by_pyaedt = pid, flag
    with pytest.raises(RuntimeError, match="ownership"):
        ds.start_owned_desktop(lambda **kwargs: desktop, version="2023.2", non_graphical=True)
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)
    desktop.odesktop.CloseProject.assert_not_called()


def test_no_desktop_is_launched_if_process_identity_is_unavailable(monkeypatch):
    monkeypatch.setattr(ds, "process_ids", lambda: None)
    launch = Mock()
    with pytest.raises(RuntimeError, match="ownership"):
        ds.start_owned_desktop(launch, version="2023.2", non_graphical=True)
    launch.assert_not_called()


@pytest.mark.parametrize("issue", ["pid", "other", "path", "unknown"])
def test_desktop_identity_is_checked_again_on_cleanup(tmp_path, issue):
    target = tmp_path / "model.aedt"
    desktop = desktop_for(tmp_path / "other" / target.name if issue == "path" else target)
    if issue == "pid":
        desktop.aedt_process_id = 500
    if issue == "other":
        desktop.project_list.return_value = [target.stem, "user"]
    if issue == "unknown":
        desktop.project_list.return_value = None
    with pytest.raises(RuntimeError):
        ds.close_owned_desktop(desktop, 432, target)
    desktop.odesktop.CloseProject.assert_not_called()
    desktop.release_desktop.assert_called_once_with(close_projects=False, close_on_exit=False)


@pytest.mark.parametrize("issue", ["rejected", "still_open", "api", "pid", "unknown", "ok"])
def test_confirmation_requires_project_removal_release_and_process_exit(tmp_path, monkeypatch, issue):
    target = tmp_path / "model.aedt"
    desktop = desktop_for(target)
    if issue != "still_open":
        desktop.project_list.side_effect = [[target.stem], []]
    if issue == "rejected":
        desktop.odesktop.CloseProject.return_value = False
    if issue == "api":
        desktop.release_desktop.return_value = None
    after = {"pid": {432}, "unknown": None}.get(issue, set())
    monkeypatch.setattr(ds, "process_ids", lambda: after)
    if issue == "ok":
        ds.close_owned_desktop(desktop, 432, target)
    else:
        with pytest.raises(RuntimeError):
            ds.close_owned_desktop(desktop, 432, target)
    desktop.odesktop.CloseProject.assert_called_once_with("model")
    closed = issue not in {"rejected", "still_open"}
    desktop.release_desktop.assert_called_once_with(close_projects=closed, close_on_exit=closed)
