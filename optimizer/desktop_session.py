"""Ownership checks for the standalone PyAEDT inspection and CAM workflows."""

from pathlib import Path


def process_ids():
    """Return a PID-only snapshot. Do not connect to other users' sessions."""
    try:
        import psutil
        return set(psutil.pids())
    except (ImportError, OSError):
        return None


def owns_new_desktop(desktop, previous_pids, pid):
    return (type(pid) is int and pid > 0 and previous_pids is not None
            and pid not in previous_pids and getattr(desktop, "launched_by_pyaedt", False) is True)


def start_owned_desktop(factory, *, version, non_graphical):
    previous = process_ids()
    if previous is None:
        raise RuntimeError("Cannot verify AEDT process ownership before launch")
    desktop = factory(version=version, new_desktop=True, non_graphical=non_graphical, close_on_exit=False)
    try:
        pid = getattr(desktop, "aedt_process_id", None)
        if not owns_new_desktop(desktop, previous, pid):
            raise RuntimeError("Requested a new AEDT desktop but ownership could not be verified")
        return desktop, pid
    except Exception:
        desktop.release_desktop(close_projects=False, close_on_exit=False)
        raise


def close_owned_project(desktop, pid, working, *, required=True):
    """Check the active project's full path before issuing any close command."""
    if desktop.aedt_process_id != pid:
        raise RuntimeError("AEDT desktop identity changed")
    projects = desktop.project_list()
    if projects == [] and not required:
        return
    working = Path(working).resolve()
    if not isinstance(projects, (list, tuple)) or list(projects) != [working.stem]:
        raise RuntimeError("Unexpected AEDT project inventory")
    project = desktop.odesktop.GetActiveProject()
    actual = Path(project.GetPath()) / (str(project.GetName()) + ".aedt")
    if actual.resolve() != working:
        raise RuntimeError("Refusing to close a different AEDT project")
    if desktop.odesktop.CloseProject(working.stem) is False or desktop.project_list() != []:
        raise RuntimeError("AEDT working project closure was not confirmed")


def close_owned_desktop(desktop, pid, working):
    try:
        close_owned_project(desktop, pid, working, required=False)
    except Exception:
        desktop.release_desktop(close_projects=False, close_on_exit=False)
        raise
    if desktop.release_desktop(close_projects=True, close_on_exit=True) is not True:
        raise RuntimeError("Owned AEDT session closure was not confirmed")
    remaining = process_ids()
    if remaining is None or pid in remaining:
        raise RuntimeError("Owned AEDT process exit was not confirmed")
