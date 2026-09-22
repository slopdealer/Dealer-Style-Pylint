#!/usr/bin/env python3
"""Exercise the exact installed Pylint wheel's console ownership boundary.

This is a functional witness only. It intentionally records no wall-clock measurements.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import textwrap


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "receipts" / "console-boundary"
PYTHON = ROOT / "venvs" / "3.14" / "bin" / "python"
SCRIPT = ROOT / "venvs" / "3.14" / "bin" / "pylint"
EXPECTED_AFFINITY = [44, 45, 46, 47]


def _write(path: Path, source: str) -> None:
    path.write_text(textwrap.dedent(source).lstrip(), encoding="utf-8")


def _environment(event_log: Path, **updates: str) -> dict[str, str]:
    environment = os.environ.copy()
    environment.update(
        {
            "PYTHONHASHSEED": "0",
            "PYTHONNOUSERSITE": "1",
            "PYTHONUTF8": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYLINT_PACKAGING_WITNESS_LOG": str(event_log),
            "PYTHONPATH": str(WORK / "witness"),
        }
    )
    environment.update(updates)
    return environment


def _run(
    name: str,
    argv: list[str],
    *,
    cwd: Path | None = None,
    environment: dict[str, str] | None = None,
) -> dict[str, object]:
    event_log = WORK / f"{name}.events"
    event_log.unlink(missing_ok=True)
    env = _environment(event_log)
    if environment:
        env.update(environment)
    completed = subprocess.run(
        argv,
        cwd=cwd or WORK,
        env=env,
        capture_output=True,
        timeout=120,
        check=False,
    )
    stdout = completed.stdout
    stderr = completed.stderr
    return {
        "name": name,
        "argv": argv,
        "returncode": completed.returncode,
        "stdout": stdout.decode("utf-8", "replace"),
        "stdout_bytes": len(stdout),
        "stdout_sha256": hashlib.sha256(stdout).hexdigest(),
        "stderr": stderr.decode("utf-8", "replace"),
        "stderr_bytes": len(stderr),
        "stderr_sha256": hashlib.sha256(stderr).hexdigest(),
        "events": event_log.read_text(encoding="utf-8").splitlines()
        if event_log.exists()
        else [],
    }


def _append_from_wrapper(label: str) -> str:
    return f"""
        from pathlib import Path
        import os
        with Path(os.environ["PYLINT_PACKAGING_WITNESS_LOG"]).open(
            "a", encoding="utf-8"
        ) as stream:
            stream.write({label!r} + "\\n")
    """


def main() -> int:
    affinity = sorted(os.sched_getaffinity(0))
    if affinity != EXPECTED_AFFINITY:
        raise RuntimeError(f"expected affinity {EXPECTED_AFFINITY}, got {affinity}")
    if not SCRIPT.is_file():
        raise RuntimeError(f"missing installed script: {SCRIPT}")

    if WORK.exists():
        shutil.rmtree(WORK)
    witness = WORK / "witness"
    witness.mkdir(parents=True)

    _write(
        witness / "sitecustomize.py",
        '''
        """Instrument terminal behavior without registering a callback by default."""
        from __future__ import annotations

        import atexit
        import os
        from pathlib import Path
        import threading
        import time

        def _append(event: str) -> None:
            path = os.environ.get("PYLINT_PACKAGING_WITNESS_LOG")
            if path:
                with Path(path).open("a", encoding="utf-8") as stream:
                    stream.write(event + "\\n")

        _real_exit = os._exit

        def _traced_exit(status: int) -> None:
            _append(f"os._exit:{status}")
            _real_exit(status)

        os._exit = _traced_exit
        mode = os.environ.get("PYLINT_PACKAGING_WITNESS_MODE")
        if mode == "preexisting-atexit":
            atexit.register(_append, "preexisting-atexit-ran")
        elif mode == "non-daemon-thread":
            def _worker() -> None:
                time.sleep(0.25)
                _append("non-daemon-thread-finished")
            threading.Thread(target=_worker, name="packaging-boundary-witness").start()
        ''',
    )
    _write(
        witness / "packaging_late_plugin.py",
        '''
        """Register a callback whose buffered output needs normal finalization."""
        from __future__ import annotations

        import atexit
        import os
        from pathlib import Path

        _handle = None

        def _append(event: str) -> None:
            with Path(os.environ["PYLINT_PACKAGING_WITNESS_LOG"]).open(
                "a", encoding="utf-8"
            ) as stream:
                stream.write(event + "\\n")

        def register(linter: object) -> None:
            del linter
            global _handle
            _handle = Path(os.environ["PYLINT_PACKAGING_PLUGIN_SUMMARY"]).open(
                "w", encoding="utf-8"
            )

            def _late_callback() -> None:
                _append("late-plugin-atexit-ran")
                _handle.write("late-buffered\\n")

            atexit.register(_late_callback)
        ''',
    )

    target = WORK / "target.py"
    target.write_text("value = 1\n", encoding="utf-8")
    common = [
        "--rcfile=/dev/null",
        "--jobs=1",
        "--persistent=no",
        "--score=n",
        "--reports=n",
    ]
    version_fragment = "pylint 4.1.0-dev0+league.2"
    rows: list[dict[str, object]] = []

    direct = _run("console-direct", [str(SCRIPT), "--version"])
    assert direct["returncode"] == 0 and direct["events"] == ["os._exit:0"], direct
    assert version_fragment in str(direct["stdout"]), direct
    rows.append(direct)

    module = _run("module-direct", [str(PYTHON), "-m", "pylint", "--version"])
    assert module["returncode"] == 0 and module["events"] == ["os._exit:0"], module
    assert module["stdout"] == direct["stdout"], (module, direct)
    rows.append(module)

    path_run = _run(
        "console-path",
        ["pylint", "--version"],
        environment={"PATH": f"{SCRIPT.parent}{os.pathsep}{os.environ['PATH']}"},
    )
    assert path_run["returncode"] == 0 and path_run["events"] == ["os._exit:0"], path_run
    rows.append(path_run)

    symlink = WORK / "pylint-link"
    symlink.symlink_to(SCRIPT)
    symlink_run = _run("console-symlink", [str(symlink), "--version"])
    assert symlink_run["returncode"] == 0 and symlink_run["events"] == ["os._exit:0"], symlink_run
    rows.append(symlink_run)

    python_script = _run(
        "python-script", [str(PYTHON), str(SCRIPT), "--version"]
    )
    assert python_script["returncode"] == 0, python_script
    assert python_script["events"] == ["os._exit:0"], python_script
    rows.append(python_script)

    copied = WORK / "copied-pylint"
    shutil.copy2(SCRIPT, copied)
    copied_run = _run("copied-script", [str(copied), "--version"])
    assert copied_run["returncode"] == 0 and not copied_run["events"], copied_run
    rows.append(copied_run)

    private = WORK / "private_call.py"
    _write(
        private,
        f'''
        from pylint._console import _run_pylint_console as run
        try:
            run()
        except SystemExit as exc:
            assert exc.code == 0
        {_append_from_wrapper("private-caller-survived")}
        raise SystemExit(73)
        ''',
    )
    private_run = _run(
        "private-call", [str(PYTHON), str(private), "--version"]
    )
    assert private_run["returncode"] == 73, private_run
    assert private_run["events"] == ["private-caller-survived"], private_run
    rows.append(private_run)

    raw = WORK / "raw_exec.py"
    _write(
        raw,
        f'''
        from pathlib import Path
        import sys
        script = {str(SCRIPT)!r}
        sys.argv[:] = [script, "--version"]
        namespace = {{"__name__": "__main__", "__file__": script, "__package__": None}}
        try:
            exec(compile(Path(script).read_text(encoding="utf-8"), script, "exec"), namespace)
        except SystemExit as exc:
            assert exc.code == 0
        {_append_from_wrapper("raw-exec-caller-survived")}
        raise SystemExit(73)
        ''',
    )
    raw_run = _run("raw-exec", [str(PYTHON), str(raw)])
    assert raw_run["returncode"] == 73, raw_run
    assert raw_run["events"] == ["raw-exec-caller-survived"], raw_run
    rows.append(raw_run)

    runpy = WORK / "runpy_wrapper.py"
    _write(
        runpy,
        f'''
        import runpy
        import sys
        sys.argv[:] = [{str(SCRIPT)!r}, "--version"]
        try:
            runpy.run_path({str(SCRIPT)!r}, run_name="__main__")
        except SystemExit as exc:
            assert exc.code == 0
        {_append_from_wrapper("runpy-caller-survived")}
        raise SystemExit(73)
        ''',
    )
    runpy_run = _run("runpy", [str(PYTHON), str(runpy)])
    assert runpy_run["returncode"] == 73, runpy_run
    assert runpy_run["events"] == ["runpy-caller-survived"], runpy_run
    rows.append(runpy_run)

    public = WORK / "public_api.py"
    _write(
        public,
        f'''
        from pylint import run_pylint
        try:
            run_pylint(["--version"])
        except SystemExit as exc:
            assert exc.code == 0
        {_append_from_wrapper("public-caller-survived")}
        raise SystemExit(73)
        ''',
    )
    public_run = _run("public-api", [str(PYTHON), str(public)])
    assert public_run["returncode"] == 73, public_run
    assert public_run["events"] == ["public-caller-survived"], public_run
    rows.append(public_run)

    preexisting = _run(
        "preexisting-atexit",
        [str(SCRIPT), "--version"],
        environment={"PYLINT_PACKAGING_WITNESS_MODE": "preexisting-atexit"},
    )
    assert preexisting["returncode"] == 0, preexisting
    assert preexisting["events"] == ["preexisting-atexit-ran"], preexisting
    rows.append(preexisting)

    thread = _run(
        "non-daemon-thread",
        [str(SCRIPT), "--version"],
        environment={"PYLINT_PACKAGING_WITNESS_MODE": "non-daemon-thread"},
    )
    assert thread["returncode"] == 0, thread
    assert thread["events"] == ["non-daemon-thread-finished"], thread
    rows.append(thread)

    shadow_run = _run(
        "source-shadow",
        [str(SCRIPT), "--version"],
        environment={
            "PYTHONPATH": os.pathsep.join((str(WORK / "witness"), str(ROOT / "src" / "pylint")))
        },
    )
    assert shadow_run["returncode"] == 0 and not shadow_run["events"], shadow_run
    rows.append(shadow_run)

    duplicate = WORK / "duplicate-metadata"
    duplicate.mkdir()
    (duplicate / "pylint").symlink_to(
        ROOT / "venvs" / "3.14" / "lib" / "python3.14" / "site-packages" / "pylint",
        target_is_directory=True,
    )
    duplicate_info = duplicate / "pylint_duplicate-0.0.dist-info"
    duplicate_info.mkdir()
    (duplicate_info / "METADATA").write_text(
        "Metadata-Version: 2.1\nName: pylint\nVersion: 0.0\n", encoding="utf-8"
    )
    (duplicate_info / "RECORD").write_text("pylint/__init__.py,,\n", encoding="utf-8")
    duplicate_run = _run(
        "duplicate-metadata",
        [str(SCRIPT), "--version"],
        environment={
            "PYTHONPATH": os.pathsep.join((str(WORK / "witness"), str(duplicate)))
        },
    )
    assert duplicate_run["returncode"] == 0 and not duplicate_run["events"], duplicate_run
    rows.append(duplicate_run)

    console_output = WORK / "console-output.json"
    output_console = _run(
        "console-output",
        [
            str(SCRIPT),
            *common,
            f"--output-format=json2:{console_output},json2",
            str(target),
        ],
    )
    assert output_console["returncode"] == 16, output_console
    assert output_console["events"] == [], output_console
    assert console_output.read_bytes() == str(output_console["stdout"]).encode(), output_console
    rows.append(output_console)

    module_output = WORK / "module-output.json"
    output_module = _run(
        "module-output",
        [
            str(PYTHON),
            "-m",
            "pylint",
            *common,
            f"--output-format=json2:{module_output},json2",
            str(target),
        ],
    )
    assert output_module["returncode"] == 16, output_module
    assert output_module["events"] == ["os._exit:16"], output_module
    assert module_output.read_bytes() == str(output_module["stdout"]).encode(), output_module
    assert module_output.read_bytes() == console_output.read_bytes(), (output_module, output_console)
    rows.append(output_module)

    late_summary = WORK / "late-console-summary.txt"
    late_console = _run(
        "late-console",
        [
            str(SCRIPT),
            *common,
            "--output-format=json2",
            "--load-plugins=packaging_late_plugin",
            str(target),
        ],
        environment={"PYLINT_PACKAGING_PLUGIN_SUMMARY": str(late_summary)},
    )
    assert late_console["returncode"] == 16, late_console
    assert late_console["events"] == ["late-plugin-atexit-ran"], late_console
    assert late_summary.read_bytes() == b"late-buffered\n", late_console
    rows.append(late_console)

    late_control_summary = WORK / "late-control-summary.txt"
    late_control = _run(
        "late-fallback-control",
        [
            str(copied),
            *common,
            "--output-format=json2",
            "--load-plugins=packaging_late_plugin",
            str(target),
        ],
        environment={"PYLINT_PACKAGING_PLUGIN_SUMMARY": str(late_control_summary)},
    )
    assert late_control["returncode"] == 16, late_control
    assert late_control["events"] == ["late-plugin-atexit-ran"], late_control
    assert late_control_summary.read_text(encoding="utf-8") == "late-buffered\n", late_control
    rows.append(late_control)

    coverage_file = WORK / ".coverage"
    coverage = _run(
        "coverage-module",
        [
            str(PYTHON),
            "-m",
            "coverage",
            "run",
            f"--data-file={coverage_file}",
            "--source=pylint",
            "-m",
            "pylint",
            *common,
            "--output-format=json2",
            str(target),
        ],
    )
    assert coverage["returncode"] == 16 and not coverage["events"], coverage
    assert coverage_file.is_file() and coverage_file.stat().st_size > 0, coverage
    coverage_probe = subprocess.run(
        [
            str(PYTHON),
            "-c",
            (
                "import coverage,json;"
                f"c=coverage.Coverage(data_file={str(coverage_file)!r});"
                "c.load();print(json.dumps(sorted(c.get_data().measured_files())))"
            ),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    coverage_files = json.loads(coverage_probe.stdout)
    assert any("site-packages/pylint/" in path for path in coverage_files), coverage_files
    rows.append(coverage)

    fallback_versions: dict[str, str] = {}
    for minor in ("3.11", "3.13"):
        old_script = ROOT / "venvs" / minor / "bin" / "pylint"
        old = _run(f"console-{minor}", [str(old_script), "--version"])
        assert old["returncode"] == 0 and not old["events"], old
        assert version_fragment in str(old["stdout"]), old
        fallback_versions[minor] = str(old["stdout"]).splitlines()[-1]
        rows.append(old)

    result = {
        "status": "pass",
        "affinity": affinity,
        "python": str(PYTHON),
        "installed_script": str(SCRIPT),
        "wheel_sha256": hashlib.sha256(
            (ROOT / "dist" / "pylint-4.1.0.dev0+league.2-py3-none-any.whl").read_bytes()
        ).hexdigest(),
        "coverage_version": subprocess.run(
            [str(PYTHON), "-m", "coverage", "--version"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()[0],
        "coverage_measured_files": coverage_files,
        "checks": {
            "record_owned_console_reaches_module_fast_exit": True,
            "module_fast_exit": True,
            "path_symlink_and_python_script_are_owned": True,
            "copy_raw_exec_runpy_and_private_call_decline": True,
            "public_api_caller_survives": True,
            "preexisting_callback_declines": True,
            "live_thread_declines": True,
            "source_shadow_and_duplicate_metadata_decline": True,
            "console_and_module_output_files_are_complete_and_equal": True,
            "coverage_data_is_preserved": True,
            "python_3_11_and_3_13_decline": True,
            "strict_console_declines_for_late_callback": True,
            "late_callback_buffer_is_preserved": True,
        },
        "fallback_version_lines": fallback_versions,
        "cases": rows,
    }
    receipt = ROOT / "receipts" / "console-boundary.json"
    receipt.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": result["status"],
                "cases": len(rows),
                "strict_console_guard": result["checks"]["strict_console_declines_for_late_callback"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
