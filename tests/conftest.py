"""Shared desktop fixture for cleanup tests. No AEDT process is started."""
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def owned_desktop(monkeypatch, tmp_path):
    def configure(adapter, calls, *, confirms_exit=True):
        working = tmp_path / "owned_work.aedt"
        adapter.work_project_path = str(working)
        adapter._desktop_pid = 432
        adapter._owns_desktop = True
        monkeypatch.setattr(adapter, "_process_ids", lambda: set())
        projects = [working.stem]

        def close_project(name):
            assert name == working.stem and projects == [working.stem]
            projects.clear()
            calls.append("project")
            return True

        def release(*, close_projects, close_on_exit):
            assert close_projects == close_on_exit
            calls.append("close" if close_on_exit else "detach")
            return confirms_exit

        adapter.app.project_file = str(working)
        adapter.app.desktop_class = SimpleNamespace(
            aedt_process_id=432, launched_by_pyaedt=True,
            project_list=lambda: projects.copy(), release_desktop=release,
            odesktop=SimpleNamespace(CloseProject=close_project),
        )
    return configure
