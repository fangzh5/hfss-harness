"""Configuration selection, writable defaults and packaged workspace resources."""

import re
import tomllib
from pathlib import Path

import pytest

from optimizer.config_io import load_config
from optimizer.path_utils import (
    resolve_config_path,
    resolve_runs_root,
    resolve_task_log_dir,
    resolve_task_work_dir,
    resolve_temp_root,
)
from optimizer.scaffold import CONFIGS, DOCS, PUBLIC_SKILLS


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def targets():
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return config["tool"]["hatch"]["build"]["targets"]


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    cwd = tmp_path / "用户 workspace"
    script_dir = tmp_path / "repo" / "optimizer"
    for root in (cwd, script_dir.parent, script_dir):
        (root / "configs").mkdir(parents=True)
    monkeypatch.chdir(cwd)
    return cwd, script_dir


@pytest.mark.parametrize("supplied", [
    "./val.json", "configs/val.json", "absent_lab_folder/configs/val.json",
    "optimizer/configs/absent/val.json",
])
def test_missing_explicit_path_never_uses_a_matching_filename(workspace, supplied):
    cwd, script = workspace
    (script.parent / "configs/val.json").write_text("{}")
    (script / "configs/val.json").write_text("{}")
    with pytest.raises(FileNotFoundError, match="val.json"):
        load_config(supplied, script)
    with pytest.raises(FileNotFoundError):
        load_config(cwd / "missing" / "val.json", script)


def test_bare_name_must_be_unique_and_explicit_path_disambiguates(workspace):
    cwd, script = workspace
    repo_config = script.parent / "configs/val.json"
    repo_config.write_text("{}")
    assert resolve_config_path("val.json", script) == repo_config
    user_config = cwd / "val.json"
    user_config.write_text('{"name": "chosen"}')
    with pytest.raises(ValueError, match="Ambiguous configuration"):
        resolve_config_path("val.json", script)
    assert load_config("./val.json", script)["name"] == "chosen"
    assert resolve_config_path(str(repo_config), script) == repo_config
    with pytest.raises(IsADirectoryError):
        resolve_config_path("configs", script)


def test_legacy_layout_preserves_subfolders_reports_migration_and_prefers_exact_path(workspace):
    cwd, script = workspace
    legacy = "optimizer/configs/lab/val.json"
    dest = cwd / "configs/lab/val.json"
    dest.parent.mkdir()
    dest.write_text("{}")
    with pytest.warns(FutureWarning, match="Legacy config path"):
        assert resolve_config_path(legacy, script) == dest
    existing = cwd / legacy
    existing.parent.mkdir(parents=True)
    existing.write_text("{}")
    assert resolve_config_path(legacy, script) == existing


def test_installed_config_search_and_defaults_stay_in_user_workspace(workspace):
    cwd, script = workspace
    (script / "_resources").mkdir()
    (script.parent / "configs/val.json").write_text("{}")
    with pytest.raises(FileNotFoundError):
        resolve_config_path("val.json", script)
    chosen = cwd / "configs/val.json"
    chosen.write_text("{}")
    assert resolve_config_path("val.json", script) == chosen
    assert resolve_task_log_dir({}, script, "stamp", "job") == cwd / "runs/job/stamp/logs"
    assert resolve_task_work_dir({}, script, "stamp", "job") == cwd / "temp/job/stamp"
    assert not (cwd / "runs").exists() and not (cwd / "temp").exists()


def test_source_defaults_and_project_relative_overrides(workspace):
    cwd, script = workspace
    assert resolve_runs_root({}, script) == script.parent / "runs"
    assert resolve_temp_root({}, script) == script.parent / "temp"
    config = {
        "simulator": {"hfss": {"project_path": str(cwd / "external/model.aedt")}},
        "output": {"output_dir": "outputs"},
        "optimization": {"work_dir": "../scratch"},
    }
    for location in (script, script.parent / "site-packages/optimizer"):
        assert resolve_runs_root(config, location) == cwd / "external/outputs"
        assert resolve_temp_root(config, location) == cwd / "scratch"


def test_distributions_only_force_named_workspace_files_and_include_skill_references(targets):
    wheel = targets["wheel"]
    files = wheel["force-include"]
    sdist = {name.lstrip("/") for name in targets["sdist"]["include"]}
    assert set(files) <= sdist
    assert all((ROOT / src).is_file() and dst == f"optimizer/_resources/{src}" for src, dst in files.items())
    assert {name for name in files if name.startswith("configs/")} == {f"configs/{n}" for n in CONFIGS}
    assert {name for name in files if name.startswith("docs/")} == {f"docs/{n}" for n in DOCS}
    skills = {Path(name).parts[2] for name in files if name.startswith(".agents/skills/")}
    assert skills == set(PUBLIC_SKILLS)
    for skill in skills:
        base = f".agents/skills/{skill}"
        assert f"{base}/SKILL.md" in files and f"{base}/agents/openai.yaml" in files
    for file in files:
        if not file.startswith(".agents/skills/") or not file.endswith(".md"):
            continue
        content = (ROOT / file).read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", content):
            target = link.partition("#")[0]
            if target and "://" not in target:
                reference = (ROOT / file).parent / target
                assert reference.resolve().relative_to(ROOT).as_posix() in files, (file, link)


def test_direct_wheel_filters_out_unrelated_data_by_default(targets):
    wheel = targets["wheel"]
    # The Hatch "packages" shorthand bypasses include globs. Its exclusion
    # list must reject unknown file types even when bypassing the sdist.
    assert wheel["packages"] == ["optimizer"]
    assert wheel["exclude"][0] == "/optimizer/**"
    assert {p[1:] for p in wheel["exclude"] if p.startswith("!")} == {
        "/optimizer/**/*.py", "/optimizer/dashboard/index.html",
        "/optimizer/dashboard/dashboard.js", "/optimizer/dashboard/styles.css",
    }
    assert {"/optimizer/runs/**", "/optimizer/legacy/**", "/optimizer/configs/**"} <= set(wheel["exclude"])
