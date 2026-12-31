"""Serve the dashboard UI and expose a minimal state API."""

from __future__ import annotations

import argparse
import json
import math
import time
import sys
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

if __package__ in (None, ""):
    package_root = Path(__file__).resolve().parents[1]
    if str(package_root) not in sys.path:
        sys.path.insert(0, str(package_root))

try:
    from .state_bridge import apply_optimization_summary, rebuild_dashboard_snapshot, _write_json_atomic, read_terminal_event
    from ..output_names import task_dashboard_state_file_name
    from ..reporting import algorithm_details
    from ..task_config import normalize_task_type
except ImportError:
    from state_bridge import apply_optimization_summary, rebuild_dashboard_snapshot, _write_json_atomic, read_terminal_event
    from output_names import task_dashboard_state_file_name
    from reporting import algorithm_details
    from task_config import normalize_task_type


def _existing_task_file(task_dir: Path, suffix: str) -> Path | None:
    for task_type in ("opt", "sweep", "val"):
        candidate = task_dir / f"{task_type}_{suffix}"
        if candidate.exists():
            return candidate
    return None


def _run_config(task_dir: Path) -> dict:
    try:
        config = json.loads((task_dir / "config.json").read_text(encoding="utf-8-sig"))
        return config if isinstance(config, dict) else {}
    except (OSError, ValueError):
        return {}


def _resolve_state_path(task_dir: Path, config: dict | None = None) -> Path:
    task_type = normalize_task_type(_run_config(task_dir) if config is None else config)
    preferred = task_dir / task_dashboard_state_file_name(task_type)
    if preferred.exists():
        return preferred

    existing = _existing_task_file(task_dir, "dashboard_state.json")
    if existing is not None:
        return existing

    legacy = task_dir / "dashboard_state.json"
    if legacy.exists():
        return legacy

    return preferred


def _resolve_control_path(task_dir: Path, config: dict | None = None) -> Path:
    task_type = normalize_task_type(_run_config(task_dir) if config is None else config)
    preferred = task_dir / f"{task_type}_dashboard_control.json"
    if preferred.exists():
        return preferred

    existing = _existing_task_file(task_dir, "dashboard_control.json")
    if existing is not None:
        return existing

    legacy = task_dir / "dashboard_control.json"
    if legacy.exists():
        return legacy

    return preferred


TERMINAL = {"Completed", "Failed", "Stopped"}


def _finished(state):
    return bool((state.get("runtime") or {}).get("finished_at")) or (
        (state.get("status") or {}).get("label") in TERMINAL
    )


def _load_snapshot(task_dir: Path) -> dict | None:
    """Serve a consistent view without writing to the runner's state file."""
    config = _run_config(task_dir)
    state_path = _resolve_state_path(task_dir, config)
    snapshot = None
    if state_path.is_file():
        try:
            snapshot = json.loads(state_path.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError:
            pass  # A crash or a legacy non-atomic writer may have left a partial file.
    if not isinstance(snapshot, dict):
        return rebuild_dashboard_snapshot(task_dir)
    if not isinstance(snapshot.get("runtime"), dict):
        rebuilt = rebuild_dashboard_snapshot(task_dir)
        if rebuilt and _finished(rebuilt):
            return rebuilt
        snapshot.setdefault("runtime", {})
    terminal = read_terminal_event(task_dir)
    if terminal and terminal["status"] != (snapshot.get("status") or {}).get("label"):
        # A terminal event can survive a failed final snapshot write.
        rebuilt = rebuild_dashboard_snapshot(task_dir)
        if rebuilt is not None:
            return rebuilt
        snapshot["status"] = {"label": terminal["status"], "detail": terminal.get("reason")}
    if snapshot.get("task_type", "opt") == "opt" and isinstance(config.get("algorithm"), dict):
        # Enrich legacy snapshots in memory, using the selected run's actual configuration.
        metadata = snapshot.get("algorithm")
        snapshot["algorithm"] = {**(metadata if isinstance(metadata, dict) else {}), **algorithm_details(config)}
    if _finished(snapshot) and snapshot.get("task_type", "opt") == "opt":
        try:
            summary = json.loads((task_dir / "optimization_summary.json").read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            summary = None
        if isinstance(summary, dict) and summary.get("status") == (snapshot.get("status") or {}).get("label"):
            apply_optimization_summary(snapshot, summary, task_dir=task_dir)
    if not _finished(snapshot):
        control_path = _resolve_control_path(task_dir, config)
        if control_path.is_file():
            control = json.loads(control_path.read_text(encoding="utf-8"))
            if isinstance(control, dict) and control.get("stop_requested"):
                snapshot["control"] = control
                snapshot["status"] = {"label": "Stopping", "tone": "paused", "detail": "已请求在本次仿真结束后停止"}
    return snapshot


def _sanitize_json_value(value):
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, list):
        return [_sanitize_json_value(item) for item in value]
    if isinstance(value, dict):
        return {key: _sanitize_json_value(item) for key, item in value.items()}
    return value


class DashboardHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, dashboard_dir: str, task_dir: str | None, **kwargs):
        self.dashboard_dir = Path(dashboard_dir).resolve()
        self.task_dir = Path(task_dir).resolve() if task_dir else None
        self.run_root = self.task_dir or Path.cwd().resolve()
        super().__init__(*args, directory=str(self.dashboard_dir), **kwargs)

    def log_message(self, format: str, *args):  # noqa: A003
        print(format % args)

    def do_GET(self):  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/api/state":
            self._serve_api(parsed, stop=False)
            return
        if parsed.path in {"/", "/index.html"} and self.task_dir:
            query = parse_qs(parsed.query)
            if not ({"task_dir", "state_file", "preview"} & query.keys()):
                query["task_dir"] = [str(self.task_dir)]
                self.send_response(HTTPStatus.FOUND)
                self.send_header("Location", "/?" + urlencode(query, doseq=True))
                self.end_headers()
                return
        super().do_GET()

    def do_POST(self):  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/api/control/stop":
            self._serve_api(parsed, stop=True)
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Unsupported endpoint")

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def _send_json(self, value):
        payload = json.dumps(_sanitize_json_value(value), ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _serve_api(self, parsed, *, stop):
        query = parse_qs(parsed.query)
        requested = query.get("task_dir", [None])[0]
        state_file = query.get("state_file", [None])[0]
        try:
            if state_file:
                if requested or stop:
                    raise ValueError("Static and live requests must be separate")
                state_path = (self.run_root / state_file).resolve()
                if not state_path.is_relative_to(self.run_root) or state_path.suffix.lower() != ".json":
                    raise PermissionError("Select a JSON snapshot within the configured directory")
                # An explicitly selected snapshot must never fall back to a different run.
                state = json.loads(state_path.read_text(encoding="utf-8-sig"))
                if not isinstance(state, dict) or not {"status", "runtime", "metrics", "s11Curves"}.intersection(state):
                    raise ValueError("Not a dashboard snapshot")
                self._send_json(state)
                return

            # Legacy links may use the same relative path as --task-dir.
            task_dir = self.task_dir
            if requested and Path(requested).resolve() != self.task_dir:
                task_dir = (self.run_root / requested).resolve()
            if task_dir is None:
                raise ValueError("Select a task directory or state file")
            if (self.task_dir and task_dir != self.task_dir) or not task_dir.is_relative_to(self.run_root):
                raise PermissionError("Task is outside this server's configured directory")
            if not task_dir.is_dir():
                raise FileNotFoundError
            # A bound run is a single directory. Do not follow linked artifacts outside it.
            for item in task_dir.iterdir():
                if item.suffix.lower() in {".json", ".jsonl", ".csv"} and item.is_symlink():
                    raise PermissionError("Linked task artifacts are not supported")
            snapshot = _load_snapshot(task_dir)
            if not snapshot:
                raise FileNotFoundError
            if not stop:
                self._send_json(snapshot)
                return
            if _finished(snapshot):
                self._send_json({"ok": False, "finished": True, "status": snapshot.get("status")})
                return
            control = snapshot.get("control") or {}
            if control.get("stop_requested"):
                self._send_json({"ok": True, "control": control})
                return
            if (snapshot.get("status") or {}).get("label") != "Running":
                self.send_error(HTTPStatus.CONFLICT, "No active run to stop")
                return
            now = time.time()
            control = {
                "stop_requested": True, "reason": "user_request", "requested_at": now,
                "requested_at_iso": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now)),
            }
            # Only the runner owns the state. A concurrent finalize always wins over stop.
            if not _write_json_atomic(_resolve_control_path(task_dir), control):
                self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR, "Could not persist stop request")
                return
            self._send_json({"ok": True, "control": control})
        except FileNotFoundError:
            self.send_error(HTTPStatus.NOT_FOUND, "Dashboard data not found")
        except PermissionError:
            self.send_error(HTTPStatus.FORBIDDEN, "Dashboard path not permitted")
        except (ValueError, TypeError, KeyError, AttributeError):
            self.send_error(HTTPStatus.BAD_REQUEST, "Invalid dashboard request or snapshot")
        except OSError:
            self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR, "Dashboard data unavailable")


def export_html(task_dir: Path, destination: Path) -> Path:
    """Freeze the selected task without starting a server, browser or solver."""
    task_dir, destination = Path(task_dir).resolve(), Path(destination).absolute()
    if destination.suffix.lower() != ".html":
        raise ValueError("Choose a new .html file for the dashboard")
    if not task_dir.is_dir():
        raise FileNotFoundError("Task directory does not exist")
    if any(item.is_symlink() for item in task_dir.iterdir() if item.suffix.lower() in {".json", ".jsonl", ".csv"}):
        raise PermissionError("Linked task artifacts are not supported")
    state = _load_snapshot(task_dir)
    if not state:
        raise ValueError("No dashboard snapshot or rebuildable run in this directory")
    state.update(mode="离线快照", subtitle="仅显示导出时的数据，不会自动更新")
    # Keep duration values, but do not advance the clock for an in-progress snapshot.
    runtime = state.get("runtime")
    if isinstance(runtime, dict):
        runtime.update(run_started_at=None, active_sim_started_at=None)
    payload = json.dumps(_sanitize_json_value(state), ensure_ascii=False, allow_nan=False,
                         separators=(",", ":")).replace("<", "\\u003c")
    assets = Path(__file__).resolve().parent
    html = (assets / "index.html").read_text(encoding="utf-8")
    css = (assets / "styles.css").read_text(encoding="utf-8")
    js = (assets / "dashboard.js").read_text(encoding="utf-8")
    policy = ("default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
              "connect-src 'none'; base-uri 'none'; form-action 'none'")
    html = html.replace('<meta charset="UTF-8" />',
                        f'<meta charset="UTF-8" /><meta http-equiv="Content-Security-Policy" content="{policy}">')
    html = html.replace('<link rel="stylesheet" href="./styles.css" />', f"<style>{css}</style>")
    html = html.replace('<script src="./dashboard.js"></script>',
                        f'<script type="application/json" id="dashboard-offline">{payload}</script>\n'
                        f'<script>{js}</script>')
    with destination.open("x", encoding="utf-8") as stream:
        stream.write(html)
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve the optimizer dashboard.")
    parser.add_argument(
        "--task-dir",
        default=None,
        help="Optimization output directory that contains config.json/opt_history.csv/opt_data.jsonl/opt_dashboard_state.json.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind host.")
    parser.add_argument("--port", type=int, default=8765, help="Bind port.")
    parser.add_argument("--export-html", type=Path, help="Write a self-contained, read-only task snapshot and exit.")
    args = parser.parse_args()

    if args.export_html:
        if not args.task_dir:
            parser.error("--export-html requires --task-dir")
        try:
            saved = export_html(Path(args.task_dir), args.export_html)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        print(f"Saved dashboard: {saved}")
        return 0

    dashboard_dir = Path(__file__).resolve().parent
    handler = partial(DashboardHandler, dashboard_dir=str(dashboard_dir), task_dir=args.task_dir)
    server = ThreadingHTTPServer((args.host, args.port), handler)

    base = f"http://{args.host}:{server.server_port}/"
    query = "?" + urlencode({"task_dir": str(Path(args.task_dir).resolve())}) if args.task_dir else ""
    print(f"Serving dashboard at {base}{query}")
    if args.task_dir:
        print(f"Task dir: {Path(args.task_dir).resolve()}")
        print(f"State API: {base}api/state")
    print("Use ?task_dir=<abs-path-to-output-dir> for live polling.")
    print("Use ?state_file=<abs-path-to-*opt_dashboard_state.json> for static JSON viewing.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
