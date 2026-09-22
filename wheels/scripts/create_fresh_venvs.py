#!/usr/bin/env python3
"""Create fresh uv environments and install the two exact wheel pins."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
UV = Path("/root/.local/bin/uv")
FIND_LINKS = (ROOT / "find-links").as_uri() + "/"
PYTHONS = {
    "3.11": Path("/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/version-matrix/venvs/3.11/bin/python"),
    "3.13": Path("/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/version-matrix/venvs/3.13/bin/python"),
    "3.14": Path("/opt/zkgolf/corpus/pylint-stock-comparison-20260909/python/cpython-3.14.0-linux-x86_64-gnu/bin/python3.14"),
}
PINS = (
    "astroid==4.4.0.dev0+league.2",
    "pylint==4.1.0.dev0+league.2",
)


def run(command: list[str], environment: dict[str, str]) -> dict[str, object]:
    completed = subprocess.run(
        command,
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=300,
    )
    return {
        "command": command,
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--versions", nargs="+", choices=sorted(PYTHONS), default=["3.11", "3.13", "3.14"])
    arguments = parser.parse_args()
    environment = os.environ.copy()
    environment.update(
        {
            "PYTHONHASHSEED": "0",
            "PYTHONNOUSERSITE": "1",
            "PYTHONUTF8": "1",
            "UV_CACHE_DIR": str(ROOT / "build-work" / "uv-cache"),
            "TMPDIR": str(ROOT / "build-work" / "tmp"),
        }
    )
    for version in arguments.versions:
        base_python = PYTHONS[version]
        venv = ROOT / "venvs" / version
        if venv.exists():
            raise SystemExit(f"fresh target already exists: {venv}")
        steps: list[dict[str, object]] = []
        steps.append(run([str(UV), "venv", "--seed", "--python", str(base_python), str(venv)], environment))
        python = venv / "bin" / "python"
        for pin in PINS:
            steps.append(
                run(
                    [
                        str(python),
                        "-m",
                        "pip",
                        "--disable-pip-version-check",
                        "install",
                        "--no-cache-dir",
                        "--find-links",
                        FIND_LINKS,
                        pin,
                    ],
                    environment,
                )
            )
        steps.append(run([str(python), "-m", "pip", "check"], environment))
        steps.append(run([str(python), "-m", "pip", "freeze", "--all"], environment))
        probe = (
            "import importlib.metadata as m, json, pathlib, sys; "
            "import astroid, pylint; "
            "pd=m.distribution('pylint'); "
            "print(json.dumps({"
            "'python':sys.version,'executable':sys.executable,"
            "'astroid_version':astroid.__version__,'pylint_version':pylint.__version__,"
            "'astroid_metadata':m.version('astroid'),'pylint_metadata':m.version('pylint'),"
            "'astroid_file':astroid.__file__,'pylint_file':pylint.__file__,"
            "'console_record':[str(f) for f in (pd.files or ()) if pathlib.Path(f).name=='pylint'],"
            "'package_data':{"
            "'py_typed':str(pathlib.Path(pylint.__file__).with_name('py.typed')),"
            "'testing_pylintrc':str(pathlib.Path(pylint.__file__).parent/'testutils'/'testing_pylintrc')},"
            "'entry_points':sorted(str(e) for e in pd.entry_points)},sort_keys=True))"
        )
        steps.append(run([str(python), "-c", probe], environment))

        assert all(step["returncode"] == 0 for step in steps), steps
        probe_result = json.loads(str(steps[-1]["stdout"]))
        assert probe_result["astroid_version"] == "4.4.0-dev0+league.2"
        assert probe_result["pylint_version"] == "4.1.0-dev0+league.2"
        assert probe_result["astroid_metadata"] == "4.4.0.dev0+league.2"
        assert probe_result["pylint_metadata"] == "4.1.0.dev0+league.2"
        assert len(probe_result["console_record"]) == 1, probe_result
        assert any(
            "EntryPoint(name='pylint', value='pylint._console:_run_pylint_console'" in entry
            for entry in probe_result["entry_points"]
        ), probe_result
        assert all(Path(path).is_file() for path in probe_result["package_data"].values())
        assert str(venv) in probe_result["astroid_file"]
        assert str(venv) in probe_result["pylint_file"]

        receipt = {
            "status": "pass",
            "version_label": version,
            "base_python": str(base_python),
            "venv": str(venv),
            "find_links": FIND_LINKS,
            "pins_in_install_order": list(PINS),
            "steps": steps,
            "probe": probe_result,
        }
        output = ROOT / "receipts" / f"install-{version}.json"
        output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"{version}: fresh install PASS -> {output}")


if __name__ == "__main__":
    main()
