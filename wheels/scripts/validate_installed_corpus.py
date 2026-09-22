#!/usr/bin/env python3
"""Run both installed entry points through all seven phases against stock oracles."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
LEAGUE = Path("/opt/zkgolf/corpus/pylint-stock-comparison-20260909")
EVIDENCE_PATH = LEAGUE / "project" / "tools" / "league_evidence.py"
CORPUS = LEAGUE / "project" / "workloads" / "corpus" / "packages"
RCFILE = LEAGUE / "project" / "workloads" / "league.pylintrc"
STOCK = Path("/opt/zkgolf/corpus/Leagues/fireworks-deepseek/pylint-v5/workspace/upstream")
PHASES = ("startup", "werkzeug", "jinja2", "click", "web", "rich", "click-ext")
VERSIONS = {"3.11": "44-47", "3.13": "44-47", "3.14": "44-47"}
COMMON_ARGS = (
    f"--rcfile={RCFILE}",
    "--jobs=1",
    "--persistent=no",
    "--score=n",
    "--reports=n",
    "--output-format=json2",
)


def load_evidence() -> Any:
    spec = importlib.util.spec_from_file_location("packaging_league_evidence", EVIDENCE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


EVIDENCE = load_evidence()


def digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def normalized_digest(payload: dict[str, Any]) -> tuple[str, int]:
    normalized = EVIDENCE.normalize_messages(payload, CORPUS)
    encoded = json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode()
    return digest(encoded), len(normalized)


def environment(version: str, route: str, phase: str) -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "PATH": os.pathsep.join((str(ROOT / "venvs" / version / "bin"), env.get("PATH", ""))),
            "PYTHONHASHSEED": "0",
            "PYTHONNOUSERSITE": "1",
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYLINTHOME": str(ROOT / "build-work" / "run-state" / version / route / phase / "pylint"),
            "TMPDIR": str(ROOT / "build-work" / "run-state" / version / route / phase / "tmp"),
        }
    )
    if route == "stock":
        env["PYTHONPATH"] = os.pathsep.join((str(STOCK / "pylint"), str(STOCK / "astroid")))
    else:
        env.pop("PYTHONPATH", None)
    Path(env["PYLINTHOME"]).mkdir(parents=True, exist_ok=True)
    Path(env["TMPDIR"]).mkdir(parents=True, exist_ok=True)
    return env


def command(version: str, core: int, route: str, phase: str) -> list[str]:
    venv = ROOT / "venvs" / version
    python = venv / "bin" / "python"
    prefix = ["taskset", "-c", str(core)]
    executable = [str(venv / "bin" / "pylint")] if route == "console" else [str(python), "-m", "pylint"]
    phase_spec = EVIDENCE.PHASES[phase]
    return [*prefix, *executable, *COMMON_ARGS, *phase_spec["args"], *phase_spec["targets"]]


def run_phase(version: str, core: int, route: str, phase: str) -> dict[str, Any]:
    output_dir = ROOT / "receipts" / "parity" / version / route
    output_dir.mkdir(parents=True, exist_ok=True)
    stdout_path = output_dir / f"{phase}.stdout.json"
    stderr_path = output_dir / f"{phase}.stderr.txt"
    argv = command(version, core, route, phase)
    completed = subprocess.run(
        argv,
        cwd=CORPUS,
        env=environment(version, route, phase),
        capture_output=True,
        check=False,
        timeout=300,
    )
    stdout_path.write_bytes(completed.stdout)
    stderr_path.write_bytes(completed.stderr)
    try:
        parsed = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"invalid JSON2 for {version}/{route}/{phase}: {exc}") from exc
    normalized_sha256, message_count = normalized_digest(parsed)
    assert 0 <= completed.returncode < 32, (version, route, phase, completed.returncode)
    assert not completed.stderr, (version, route, phase, completed.stderr[-1000:])
    return {
        "version": version,
        "route": route,
        "phase": phase,
        "command": argv,
        "cwd": str(CORPUS),
        "exit_code": completed.returncode,
        "message_count": message_count,
        "normalized_sha256": normalized_sha256,
        "stdout_bytes": len(completed.stdout),
        "stdout_sha256": digest(completed.stdout),
        "stdout_path": str(stdout_path.relative_to(ROOT)),
        "stderr_bytes": len(completed.stderr),
        "stderr_sha256": digest(completed.stderr),
        "stderr_path": str(stderr_path.relative_to(ROOT)),
    }


def version_commands(version: str, core: int) -> list[dict[str, Any]]:
    venv = ROOT / "venvs" / version
    commands = {
        "console": ["taskset", "-c", str(core), str(venv / "bin" / "pylint"), "--version"],
        "module": ["taskset", "-c", str(core), str(venv / "bin" / "python"), "-m", "pylint", "--version"],
    }
    rows = []
    for route, argv in commands.items():
        env = environment(version, route, "version")
        completed = subprocess.run(argv, cwd=CORPUS, env=env, capture_output=True, check=False, timeout=60)
        stdout = completed.stdout.decode("utf-8")
        stderr = completed.stderr.decode("utf-8")
        assert completed.returncode == 0, (version, route, completed.returncode, stderr)
        assert not stderr, (version, route, stderr)
        assert "pylint 4.1.0-dev0+league.2" in stdout, (version, route, stdout)
        assert "astroid 4.4.0-dev0+league.2" in stdout, (version, route, stdout)
        rows.append(
            {
                "version": version,
                "route": route,
                "command": argv,
                "exit_code": completed.returncode,
                "stdout": stdout,
                "stderr": stderr,
            }
        )
    assert rows[0]["stdout"] == rows[1]["stdout"], rows
    return rows


def import_probe(version: str, core: int, route: str) -> dict[str, Any]:
    venv = ROOT / "venvs" / version
    python = venv / "bin" / "python"
    code = (
        "import astroid,json,pylint,sys;"
        "print(json.dumps({'python':sys.version,'pylint':pylint.__file__,"
        "'astroid':astroid.__file__,'pylint_version':pylint.__version__,"
        "'astroid_version':astroid.__version__},sort_keys=True))"
    )
    argv = ["taskset", "-c", str(core), str(python), "-c", code]
    completed = subprocess.run(
        argv,
        cwd=CORPUS,
        env=environment(version, route, "imports"),
        capture_output=True,
        check=False,
        timeout=60,
    )
    assert completed.returncode == 0 and not completed.stderr, (completed.returncode, completed.stderr)
    result = json.loads(completed.stdout)
    if route == "stock":
        assert result["pylint"].startswith(str(STOCK / "pylint"))
        assert result["astroid"].startswith(str(STOCK / "astroid"))
    else:
        assert result["pylint"].startswith(str(venv))
        assert result["astroid"].startswith(str(venv))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--versions", nargs="+", choices=sorted(VERSIONS), default=["3.11", "3.13"])
    parser.add_argument("--append", action="store_true")
    arguments = parser.parse_args()
    summary_path = ROOT / "receipts" / "fresh-venv-parity.json"
    if arguments.append:
        complete: dict[str, Any] = json.loads(summary_path.read_text(encoding="utf-8"))
        complete["status"] = "in_progress"
        complete.pop("checks", None)
    else:
        complete = {
            "status": "in_progress",
            "method": "one process per route/phase under taskset; normalized with pinned league_evidence.normalize_messages",
            "timing_claim": None,
            "phases": list(PHASES),
            "versions": {},
        }
    for version in arguments.versions:
        core = VERSIONS[version]
        result: dict[str, Any] = {
            "python": version,
            "cpu": core,
            "imports": {
                "stock": import_probe(version, core, "stock"),
                "installed": import_probe(version, core, "module"),
            },
            "version_commands": version_commands(version, core),
            "runs": [],
            "phase_checks": {},
        }
        for phase in PHASES:
            rows = {
                route: run_phase(version, core, route, phase)
                for route in ("stock", "module", "console")
            }
            oracle = rows["stock"]
            checks: dict[str, bool] = {}
            for route in ("module", "console"):
                checks[f"{route}_messages"] = rows[route]["normalized_sha256"] == oracle["normalized_sha256"]
                checks[f"{route}_exit"] = rows[route]["exit_code"] == oracle["exit_code"]
            checks["installed_entry_points_equal"] = (
                rows["module"]["normalized_sha256"] == rows["console"]["normalized_sha256"]
                and rows["module"]["exit_code"] == rows["console"]["exit_code"]
            )
            assert all(checks.values()), (version, phase, checks, rows)
            result["runs"].extend(rows.values())
            result["phase_checks"][phase] = checks
            complete["versions"][version] = result
            summary_path.write_text(json.dumps(complete, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            print(f"{version} {phase}: stock == installed module == installed console")
        result["status"] = "pass"
        complete["versions"][version] = result
        summary_path.write_text(json.dumps(complete, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    complete["status"] = "pass"
    process_count = sum(len(item["runs"]) for item in complete["versions"].values())
    installed_comparisons = sum(2 * len(item["phase_checks"]) for item in complete["versions"].values())
    assert all(item.get("status") == "pass" for item in complete["versions"].values())
    complete["checks"] = {
        "all_processes_valid_json2": True,
        "all_installed_phase_runs_match_stock_messages": True,
        "all_installed_phase_runs_match_stock_exit_codes": True,
        "both_entry_points_match_each_other": True,
        "both_version_commands_show_local_labels": True,
        "stderr_empty": True,
    }
    complete["counts"] = {
        "processes": process_count,
        "installed_stock_comparisons": installed_comparisons,
        "versions": len(complete["versions"]),
        "phases_per_version": len(PHASES),
    }
    summary_path.write_text(json.dumps(complete, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS -> {summary_path}")


if __name__ == "__main__":
    main()
