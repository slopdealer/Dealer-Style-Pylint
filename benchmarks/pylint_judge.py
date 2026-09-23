"""Sandboxed Linux Pylint league judge with fresh paired measurements.

The judge and its stock oracle stay in the parent namespace. Each Pylint process
sees only one read-only source tree, the read-only corpus/dependencies/runtime,
the fixed rcfile, and that operation's writable cache.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import signal
import statistics
import subprocess
import sys
import time
import uuid
from xml.etree import ElementTree


SCHEMA = "pylint-linux-judge-v1"
FULL_PHASES = ["startup", "werkzeug", "jinja2", "click", "web", "rich", "click-ext"]
# Match screening rounds: 2 -> 6 on 2026-09-14. With three arms, `orders()` has exactly six
# rotation/reversal patterns. Two rounds used only two of them, so the candidate never ran in
# second position and stock never ran first: a position/predecessor effect that does not cancel.
# Six rounds uses every pattern once, giving each arm 2/2/2 across the three positions, and cuts
# the standard error of the median from about 0.174% to 0.101% (measured per-pair SD 0.2466%).
MATCH_ROUNDS = int(os.environ.get("PYLINT_JUDGE_MATCH_ROUNDS", "6"))
# Promotion confirmation: 8/7 -> 12/10 -> 42 rounds / 29 wins on 2026-09-14 (second revision). Twelve rounds is
# two complete cycles of the six order patterns, so every arm sits 4/4/4 across the three positions;
# eight rounds was unbalanced at 3/2/3. The win threshold moves with the round count because 7 of 8
# and 10 of 12 are different tests. Measured against per-pair SD 0.2466%, 10-of-12 beats 7-of-8 on
# both axes at once: false-positive rate under the null falls 3.52% -> 1.93%, while power to promote
# a true +0.3% effect rises 77.7% -> 85.7% (and +0.2%: 47.8% -> 52.8%).
# Sized to catch a genuine +0.2% improvement 95% of the time (operator instruction 2026-09-14).
# The floor must sit BELOW the effect being targeted: a median floor set at the true effect size is a
# coin flip at any number of rounds, because the median is unbiased. Hence floor 0.1% for a 0.2% target.
# 42 rounds is 7 complete cycles of the 6 order patterns (every arm 14/14/14). Simulated against the
# measured per-pair SD 0.2466%: power 95.3% on a true +0.2%, 32% on +0.1%, false positive 0.34%.
# 40 rounds / 27 wins was the unrounded answer but leaves 4 unbalanced leftover patterns.
PROMOTION_ROUNDS = int(os.environ.get("PYLINT_JUDGE_PROMOTION_ROUNDS", "42"))
PROMOTION_WINS = int(os.environ.get("PYLINT_JUDGE_PROMOTION_WINS", "29"))
# A season whose best row cannot plausibly clear the floor still owes the next season its
# calibration constant: incumbent against stock, read precisely enough to flag a disturbed
# match job at the 0.15% tolerance. Twelve rounds reads it to about +/-0.035%, which is four
# times tighter than the tolerance needs, for a fifth of the promotion job's wall clock.
# Reference mode can never promote: eligibility requires exactly PROMOTION_ROUNDS.
REFERENCE_ROUNDS = int(os.environ.get("PYLINT_JUDGE_REFERENCE_ROUNDS", "12"))
# Peak-RSS growth below this band is not evidence of growth: a runtime-identical tree measured
# "grown" 0.2895% at 42 rounds (2026-09-17, baseline V0), because per-round peak RSS is quantised in
# ~0.75 MB steps whose placement differs systematically between identical arms. The 2:1 rule
# charges only the growth beyond the band; the 2%-of-stock cap is unchanged.
RSS_NOISE_BAND_PCT = float(os.environ.get("PYLINT_JUDGE_RSS_NOISE_BAND_PCT", "0.3"))


def required_speed_for_rss_growth(growth_pct: float, ratio: float = 2.0, band_pct: float | None = None) -> float:
    """Speed gain (percent) the 2:1 rule demands for a peak-RSS growth, charging only beyond the band."""
    band = RSS_NOISE_BAND_PCT if band_pct is None else band_pct
    excess = growth_pct - band
    return ratio * excess if excess > 0 else 0.0
MODE = {
    "probe": {"phases": ["startup", "flask"], "rounds": 1},
    "match": {"phases": FULL_PHASES, "rounds": MATCH_ROUNDS},
    "promotion": {"phases": FULL_PHASES, "rounds": PROMOTION_ROUNDS},
    "reference": {"phases": FULL_PHASES, "rounds": REFERENCE_ROUNDS},
}

# These are copied byte-for-byte from the controller's trusted upstream
# tests-only source.  The candidate sees the copy read-only at /tests and never
# sees the stock implementation.
COMPATIBILITY_FILES = (
    "pylint/tests/conftest.py",
    "pylint/tests/test_pylint_runners.py",
    "pylint/tests/lint/test_pylinter.py",
    "astroid/tests/test_inference_calls.py",
)
COMPATIBILITY_NODES = (
    "/tests/pylint/tests/test_pylint_runners.py::test_runner_with_arguments",
    "/tests/pylint/tests/test_pylint_runners.py::test_query_cpu_cgroupv2",
    "/tests/pylint/tests/lint/test_pylinter.py::test_open_pylinter_denied_modules",
    "/tests/pylint/tests/lint/test_pylinter.py::test_open_pylinter_prefer_stubs",
    "/tests/astroid/tests/test_inference_calls.py",
)
RUNTIME_SUBDIRS = ("pylint/pylint", "astroid/astroid")
PAYLOAD_EXECUTABLE = "/runtime/bin/python3.14"
RSS_POLL_SECONDS = 0.01
RSS_MEASUREMENT_METHOD = "bubblewrap-info-fd-proc-vmhwm-pid2-v1"
# Promotion floor for the median paired runtime gain versus the incumbent.
# Lowered 0.5 -> 0.2 on operator instruction 2026-09-14. The 7-of-8 paired-win requirement
# remains the primary noise guard: identical-source control readings have moved as much as
# 0.157%, so a 0.2% median alone is near that band, while 7 of 8 wins is not.
MINIMUM_MEDIAN_RUNTIME_GAIN_PCT = float(os.environ.get("PYLINT_JUDGE_MIN_GAIN_PCT", "0.1"))


def parse_vm_hwm_bytes(status: str) -> int:
    """Parse Linux VmHWM as bytes without accepting another memory field."""
    for line in status.splitlines():
        if not line.startswith("VmHWM:"):
            continue
        parts = line.split()
        if len(parts) != 3 or parts[0] != "VmHWM:" or parts[2] != "kB":
            raise ValueError(f"Malformed VmHWM line: {line!r}")
        value = int(parts[1]) * 1024
        if value <= 0:
            raise ValueError(f"Non-positive VmHWM line: {line!r}")
        return value
    raise ValueError("Linux process status has no VmHWM field")


def _proc_snapshot(pid: int, proc_root: Path = Path("/proc")) -> dict | None:
    """Read one process identity and peak RSS from the trusted host procfs."""
    root = proc_root / str(pid)
    try:
        status_text = (root / "status").read_text(encoding="utf-8")
        status = {
            key: value.strip()
            for line in status_text.splitlines()
            if ":" in line
            for key, value in (line.split(":", 1),)
        }
        cmdline = tuple(
            value.decode("utf-8", "surrogateescape")
            for value in (root / "cmdline").read_bytes().split(b"\0")
            if value
        )
        children = tuple(
            int(value)
            for value in (root / "task" / str(pid) / "children").read_text().split()
        )
        try:
            peak_rss_bytes = parse_vm_hwm_bytes(status_text)
        except ValueError:
            peak_rss_bytes = None
        return {
            "pid": pid,
            "exe": os.readlink(root / "exe"),
            "cmdline": cmdline,
            "children": children,
            "nspid": tuple(int(value) for value in status.get("NSpid", "").split()),
            "ppid": int(status["PPid"]),
            "peak_rss_bytes": peak_rss_bytes,
        }
    except (FileNotFoundError, PermissionError, ProcessLookupError, ValueError):
        return None


def _payload_argv(command: list[str]) -> tuple[str, ...]:
    try:
        index = command.index(PAYLOAD_EXECUTABLE)
    except ValueError as exc:
        raise ValueError(f"Sandbox command lacks {PAYLOAD_EXECUTABLE}") from exc
    return tuple(command[index:])


def locate_payload_process(
    info_child_pid: int,
    expected_argv: tuple[str, ...],
    snapshot_reader=None,
) -> dict | None:
    """Find the exact Python PID 2 below bwrap's reported PID 1 reaper."""
    reader = snapshot_reader or _proc_snapshot
    root = reader(info_child_pid)
    if (
        root is None
        or root.get("exe") != "/usr/bin/bwrap"
        or not root.get("nspid")
        or root["nspid"][-1] != 1
    ):
        return None
    pending = [(child, [info_child_pid, child]) for child in root.get("children", ())]
    seen = {info_child_pid}
    while pending:
        pid, ancestry = pending.pop(0)
        if pid in seen:
            continue
        seen.add(pid)
        process = reader(pid)
        if process is None:
            continue
        if (
            process.get("exe") == PAYLOAD_EXECUTABLE
            and process.get("cmdline") == expected_argv
            and process.get("nspid")
            and process["nspid"][-1] == 2
        ):
            return {
                "info_child": root,
                "payload": process,
                "ancestry": ancestry,
            }
        pending.extend(
            (child, [*ancestry, child]) for child in process.get("children", ())
        )
    return None


def run_sandboxed_process(
    command: list[str],
    stdout,
    stderr,
    timeout_seconds: float,
    pass_fds: tuple[int, ...],
    *,
    heartbeat=None,
    poll_seconds: float = RSS_POLL_SECONDS,
) -> dict:
    """Run bwrap and measure only its verified PID 2 Python payload."""
    if not command or command[0] != "/usr/bin/bwrap":
        raise ValueError("Trusted payload measurement requires the fixed bubblewrap command")
    expected_argv = _payload_argv(command)
    expected_argv_sha256 = hashlib.sha256(
        json.dumps(expected_argv, separators=(",", ":")).encode()
    ).hexdigest()
    read_fd, write_fd = os.pipe()
    os.set_blocking(read_fd, False)
    instrumented_command = [command[0], "--info-fd", str(write_fd), *command[1:]]
    began = time.perf_counter()
    launched_at = now()
    process = None
    try:
        process = subprocess.Popen(
            instrumented_command,
            stdin=subprocess.DEVNULL,
            stdout=stdout,
            stderr=stderr,
            start_new_session=True,
            pass_fds=tuple(dict.fromkeys((*pass_fds, write_fd))),
        )
    except Exception:
        os.close(read_fd)
        raise
    finally:
        os.close(write_fd)

    info_buffer = bytearray()
    info = None
    info_error = None
    topology = None
    peak_rss_bytes = 0
    rss_samples = 0
    timed_out = False
    wait_status = None
    usage = None
    next_heartbeat = time.perf_counter() + 2

    def drain_info() -> None:
        nonlocal info, info_error
        if info is not None or info_error is not None:
            return
        while True:
            try:
                chunk = os.read(read_fd, 65536)
            except BlockingIOError:
                break
            if not chunk:
                break
            info_buffer.extend(chunk)
            if len(info_buffer) > 65536:
                info_error = "bubblewrap info exceeded 65536 bytes"
                return
        if not info_buffer:
            return
        try:
            candidate = json.loads(info_buffer)
        except (UnicodeDecodeError, json.JSONDecodeError):
            return
        if (
            not isinstance(candidate, dict)
            or isinstance(candidate.get("child-pid"), bool)
            or not isinstance(candidate.get("child-pid"), int)
            or candidate["child-pid"] <= 0
        ):
            info_error = "bubblewrap info lacks a valid child-pid"
            return
        info = candidate

    def sample_payload() -> None:
        nonlocal topology, peak_rss_bytes, rss_samples
        if info is None:
            return
        if topology is None:
            topology = locate_payload_process(info["child-pid"], expected_argv)
        if topology is None:
            return
        payload = _proc_snapshot(topology["payload"]["pid"])
        if (
            payload is None
            or payload.get("exe") != PAYLOAD_EXECUTABLE
            or payload.get("cmdline") != expected_argv
            or not payload.get("nspid")
            or payload["nspid"][-1] != 2
            or not payload.get("peak_rss_bytes")
        ):
            return
        peak_rss_bytes = max(peak_rss_bytes, payload["peak_rss_bytes"])
        rss_samples += 1

    try:
        while True:
            drain_info()
            sample_payload()
            pid, wait_status, usage = os.wait4(process.pid, os.WNOHANG)
            if pid:
                drain_info()
                sample_payload()
                break
            elapsed = time.perf_counter() - began
            if elapsed > timeout_seconds:
                timed_out = True
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                _, wait_status, usage = os.wait4(process.pid, 0)
                drain_info()
                sample_payload()
                break
            if heartbeat is not None and time.perf_counter() >= next_heartbeat:
                heartbeat({
                    "wrapper_pid": process.pid,
                    "payload_pid": topology["payload"]["pid"] if topology else None,
                    "payload_peak_rss_bytes": peak_rss_bytes or None,
                    "child_elapsed_seconds": elapsed,
                })
                next_heartbeat = time.perf_counter() + 2
            time.sleep(poll_seconds)
    finally:
        os.close(read_fd)

    process.returncode = os.waitstatus_to_exitcode(wait_status)
    if info_error:
        measurement_error = info_error
    elif info is None:
        measurement_error = "bubblewrap emitted no parseable --info-fd record"
    elif topology is None:
        measurement_error = "no exact PID 2 Python payload was found below bubblewrap child-pid"
    elif rss_samples <= 0 or peak_rss_bytes <= 0:
        measurement_error = "verified Python payload produced no VmHWM sample"
    else:
        measurement_error = None
    measurement_valid = measurement_error is None
    info_child = topology["info_child"] if topology else None
    payload = topology["payload"] if topology else None
    return {
        "pid": process.pid,
        "payload_pid": payload["pid"] if payload else None,
        "started_at": launched_at,
        "completed_at": now(),
        "duration_seconds": time.perf_counter() - began,
        "peak_rss_bytes": peak_rss_bytes if measurement_valid else None,
        "rss_measurement_valid": measurement_valid,
        "rss_measurement": {
            "method": RSS_MEASUREMENT_METHOD,
            "valid": measurement_valid,
            "source": "trusted-parent /proc/PID/status VmHWM",
            "semantics": "verified bubblewrap namespace PID 2 Python payload only",
            "error": measurement_error,
            "poll_seconds": poll_seconds,
            "samples": rss_samples,
            "peak_rss_bytes": peak_rss_bytes if measurement_valid else None,
            "expected_argv_sha256": expected_argv_sha256,
            "bubblewrap_info": info,
            "info_child_pid": info_child["pid"] if info_child else None,
            "info_child_executable": info_child["exe"] if info_child else None,
            "info_child_namespace_pid": info_child["nspid"][-1] if info_child else None,
            "payload_pid": payload["pid"] if payload else None,
            "payload_executable": payload["exe"] if payload else None,
            "payload_namespace_pid": payload["nspid"][-1] if payload else None,
            "payload_ancestry": topology["ancestry"] if topology else None,
        },
        "wrapper_process_usage": {
            "source": "wait4 on the outer bubblewrap process",
            "excluded_from_payload_scoring": True,
            "user_seconds": usage.ru_utime,
            "system_seconds": usage.ru_stime,
            "peak_rss_bytes": usage.ru_maxrss * 1024,
        },
        "exit_code": process.returncode,
        "timed_out": timed_out,
        "command": command,
        "execution_instrumentation": "bubblewrap --info-fd; canonical command preserved in command",
    }


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def atomic(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def append(path: Path, value) -> None:
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(value, sort_keys=True, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sandbox_cache_storage_path(requested: Path) -> Path:
    """Return the host path that the trusted supervisor binds at /cache."""
    requested = requested.resolve()
    cache_root = os.environ.get("PYLINT_SANDBOX_CACHE_ROOT")
    if not cache_root:
        return requested
    return Path(cache_root).resolve() / hashlib.sha256(str(requested).encode()).hexdigest()


def retain_regular_file(source: Path, destination: Path, maximum_bytes: int) -> None:
    """Copy a completed sandbox artifact into parent-owned durable evidence."""
    if source.is_symlink() or not source.is_file():
        raise FileNotFoundError(source)
    size = source.stat().st_size
    if size > maximum_bytes:
        raise ValueError(f"Sandbox artifact exceeds {maximum_bytes} bytes: {source}")
    payload = source.read_bytes()
    if len(payload) != size:
        raise RuntimeError(f"Sandbox artifact changed while being retained: {source}")
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    temporary.write_bytes(payload)
    os.replace(temporary, destination)


def directory_identity(root: Path) -> dict:
    entries = {
        path.relative_to(root).as_posix(): sha(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    }
    canonical = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    return {"path": str(root), "sha256": hashlib.sha256(canonical).hexdigest(), "files": len(entries)}


def prepare_compatibility_bundle(test_source: Path, bundle: Path) -> dict:
    """Copy the fixed upstream test subset without exposing any package code."""
    bundle.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for relative_name in COMPATIBILITY_FILES:
        relative = Path(relative_name)
        source = test_source / relative
        destination = bundle / relative
        if not source.is_file():
            raise FileNotFoundError(f"Missing trusted stock compatibility test: {source}")
        source_sha = sha(source)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            if not destination.is_file() or sha(destination) != source_sha:
                raise RuntimeError(f"Saved compatibility test differs from trusted stock: {destination}")
        else:
            temporary = destination.with_suffix(destination.suffix + ".tmp")
            temporary.write_bytes(source.read_bytes())
            os.replace(temporary, destination)
        manifest[relative.as_posix()] = source_sha
    observed = {
        path.relative_to(bundle).as_posix()
        for path in bundle.rglob("*")
        if path.is_file()
    }
    if observed != set(COMPATIBILITY_FILES):
        raise RuntimeError("Compatibility bundle contains files outside the fixed upstream subset")
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    return {
        "source_path": str(test_source),
        "path": str(bundle),
        "sha256": hashlib.sha256(canonical).hexdigest(),
        "files": manifest,
        "nodes": list(COMPATIBILITY_NODES),
    }


def prepare_runtime_view(source: Path, view: Path, suffixes: set[str]) -> tuple[dict, dict[str, str]]:
    """Materialize exactly the package files covered by the source digest."""
    source = source.resolve()
    view.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for subdir_name in RUNTIME_SUBDIRS:
        base = source / subdir_name
        if not base.is_dir():
            raise ValueError(f"Candidate tree lacks {subdir_name}: {source}")
        for path in sorted(base.rglob("*")):
            if (
                not path.is_file()
                or path.suffix not in suffixes
                or "__pycache__" in path.parts
            ):
                continue
            if path.is_symlink():
                raise ValueError(f"Runtime source cannot contain links: {path}")
            relative = path.relative_to(source)
            payload = path.read_bytes()
            source_sha = hashlib.sha256(payload).hexdigest()
            if sha(path) != source_sha:
                raise RuntimeError(f"Runtime source changed while constructing its view: {path}")
            destination = view / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                if destination.is_symlink() or not destination.is_file() or sha(destination) != source_sha:
                    raise RuntimeError(f"Saved runtime view differs from its source: {destination}")
            else:
                temporary = destination.with_suffix(destination.suffix + ".tmp")
                temporary.write_bytes(payload)
                os.replace(temporary, destination)
            manifest[relative.as_posix()] = source_sha
    observed = {
        path.relative_to(view).as_posix()
        for path in view.rglob("*")
        if path.is_file()
    }
    if observed != set(manifest):
        raise RuntimeError("Runtime view contains files outside the source-identity contract")
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    identity = {
        "source_path": str(source),
        "path": str(view),
        "sha256": hashlib.sha256(canonical).hexdigest(),
        "files": len(manifest),
        "subdirs": list(RUNTIME_SUBDIRS),
        "suffixes": sorted(suffixes),
        "policy": "only files covered by the recorded source digest are executable",
    }
    return identity, manifest


def posix_path_is_within(value: str, root: str) -> bool:
    path = PurePosixPath(value)
    return path.is_absolute() and path.is_relative_to(PurePosixPath(root))


def valid_import_receipt(receipt: dict) -> bool:
    imports = receipt.get("imports", {})
    return (
        posix_path_is_within(str(imports.get("pylint", {}).get("file", "")), "/candidate/pylint")
        and posix_path_is_within(str(imports.get("astroid", {}).get("file", "")), "/candidate/astroid")
        and posix_path_is_within(str(imports.get("pytest", {}).get("file", "")), "/test-deps")
    )


def junit_summary(path: Path) -> dict:
    root = ElementTree.parse(path).getroot()
    cases = [
        {
            "classname": case.attrib.get("classname"),
            "name": case.attrib.get("name"),
            "time": case.attrib.get("time"),
        }
        for case in root.findall(".//testcase")
    ]
    suites = [root] if root.tag.rsplit("}", 1)[-1] == "testsuite" else list(root.findall("./testsuite"))

    def total(name: str) -> int:
        if name in root.attrib:
            return int(root.attrib[name])
        return sum(int(suite.attrib.get(name, 0)) for suite in suites)

    return {
        "tests": total("tests"),
        "failures": total("failures"),
        "errors": total("errors"),
        "skipped": total("skipped"),
        "cases": cases,
    }


def line_ending_neutral_identity(view: Path, manifest: dict[str, str]) -> str:
    """Digest of a runtime view with CRLF folded to LF, over exactly the byte identity's files.

    The pinned stock is CRLF throughout while builder-typed writes cannot carry a CR byte, so a
    rewrite that changes no code re-encodes whole files as LF and is byte-distinct from a tree it is
    runtime-identical to. Python compiles both encodings to the same bytecode.
    """
    folded = {
        relative: hashlib.sha256((view / relative).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for relative in sorted(manifest)
    }
    canonical = json.dumps(folded, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).hexdigest()


def unchanged_match_sources(
    mode: str, candidate_sha256: str, comparators: dict, candidate_neutral_sha256: str | None = None
) -> list[str]:
    """Identify a match candidate that cannot become a distinct nominee.

    Byte identity is the first test. The second treats a tree that differs from a comparator only in
    line endings as unchanged too: S019's maintenance merge adopted exactly such a tree - one file,
    zero content change - because every identity in the judge was byte-exact.
    """
    if mode != "match":
        return []
    names = []
    for name in ("stock", "incumbent"):
        if candidate_sha256 == comparators[name]["sha256"]:
            names.append(name)
        elif candidate_neutral_sha256 and candidate_neutral_sha256 == comparators[name].get("neutral_sha256"):
            names.append(name)
    return names


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load trusted module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BenchmarkLock:
    """Kernel-owned global lock; an owner crash releases it without deleting peers."""

    def __init__(self, path: Path, timeout: float = 1800.0):
        self.path = path
        self.timeout = timeout
        self.stream = None
        self.token = uuid.uuid4().hex

    def acquire(self, waiting=None) -> None:
        import fcntl

        # Managed jobs mount shared controller inputs read-only. flock(2) can
        # still take an exclusive advisory lock on a pre-created read-only FD.
        # Keep ownership/liveness in this job's status, not in the shared file.
        self.stream = self.path.open("rb", buffering=0)
        started = time.monotonic()
        while True:
            try:
                fcntl.flock(self.stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() - started >= self.timeout:
                    self.stream.close()
                    self.stream = None
                    raise TimeoutError(f"Benchmark lock held for more than {self.timeout}s")
                if waiting:
                    waiting()
                time.sleep(2)

    def release(self) -> None:
        if self.stream is None:
            return
        import fcntl

        try:
            fcntl.flock(self.stream.fileno(), fcntl.LOCK_UN)
        finally:
            self.stream.close()
            self.stream = None


def orders(arms: list[str], rounds: int) -> list[list[str]]:
    """Rotations plus their reverses balance position and predecessor effects."""
    rotations = [arms[offset:] + arms[:offset] for offset in range(len(arms))]
    reversed_arms = list(reversed(arms))
    rotations += [reversed_arms[offset:] + reversed_arms[:offset] for offset in range(len(arms))]
    return [rotations[index % len(rotations)] for index in range(rounds)]


def next_attempt(root: Path, prefix: str) -> Path:
    attempt = 1
    while (root / f"{prefix}-attempt-{attempt:02d}").exists():
        attempt += 1
    result = root / f"{prefix}-attempt-{attempt:02d}"
    result.mkdir(parents=True)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--incumbent", type=Path, help="defaults to stock")
    parser.add_argument("--s11", type=Path)
    parser.add_argument("--s18", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--mode", choices=MODE, required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--deps", type=Path, required=True)
    parser.add_argument("--test-deps", type=Path, required=True)
    parser.add_argument("--tests", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--operation-timeout", type=float, default=180.0)
    parser.add_argument("--lock-timeout", type=float, default=1800.0)
    args = parser.parse_args(argv)
    if sys.platform != "linux" or not hasattr(os, "wait4"):
        parser.error("This judge requires Linux wait4 and the verified bubblewrap sandbox")

    project = args.project.resolve()
    out = args.out.resolve()
    deps = args.deps.resolve()
    test_deps = args.test_deps.resolve()
    trusted_tests = args.tests.resolve()
    runtime = args.runtime.resolve()
    candidate = args.candidate.resolve()
    stock = args.stock.resolve()
    incumbent = args.incumbent.resolve() if args.incumbent else stock
    s11 = args.s11.resolve() if args.s11 else None
    s18 = args.s18.resolve() if args.s18 else None
    corpus = project / "workloads" / "corpus" / "packages"
    rcfile = project / "workloads" / "league.pylintrc"
    trusted_evidence = project / "tools" / "league_evidence.py"
    sandbox_path = Path(__file__).resolve().with_name("pylint_sandbox.py")
    for required in (
        project,
        deps,
        test_deps,
        trusted_tests,
        runtime,
        candidate,
        stock,
        incumbent,
        corpus,
        rcfile,
        trusted_evidence,
        sandbox_path,
    ):
        if not required.exists():
            parser.error(f"Missing fixed judge input: {required}")
    if out.exists() and any(out.iterdir()) and not args.resume:
        parser.error("Output is not empty; pass --resume for this exact configuration")
    out.mkdir(parents=True, exist_ok=True)

    compatibility_bundle = out / "compatibility-tests"
    compatibility_bundle_identity = prepare_compatibility_bundle(trusted_tests, compatibility_bundle)
    atomic(out / "compatibility-test-manifest.json", compatibility_bundle_identity)

    evidence = load_module("trusted_pylint_league_evidence", trusted_evidence)
    sandbox = load_module("trusted_pylint_sandbox", sandbox_path)
    phases = list(MODE[args.mode]["phases"])
    rounds_required = MODE[args.mode]["rounds"]
    requested = {"stock": stock, "incumbent": incumbent}
    if s11:
        requested["s11"] = s11
    if s18:
        requested["s18"] = s18
    arms = {"candidate": candidate, "stock": stock}
    aliases = {}
    if incumbent == stock:
        aliases["incumbent"] = "stock"
    else:
        arms["incumbent"] = incumbent
    if s11:
        arms["s11"] = s11
    if s18:
        arms["s18"] = s18
    tree_identities = {
        name: {"path": str(tree), "sha256": evidence.tree_digest(tree)[0], "files": evidence.tree_digest(tree)[1]}
        for name, tree in arms.items()
    }
    runtime_views = {}
    runtime_view_identities = {}
    runtime_view_manifests = {}
    neutral_identities = {}
    for name, tree in arms.items():
        view = out / "runtime-views" / name
        view_identity, view_manifest = prepare_runtime_view(tree, view, set(evidence.TREE_SUFFIXES))
        neutral_identities[name] = line_ending_neutral_identity(view, view_manifest)
        if (
            view_identity["sha256"] != tree_identities[name]["sha256"]
            or view_identity["files"] != tree_identities[name]["files"]
        ):
            raise RuntimeError(f"Runtime view identity differs from original {name} source identity")
        manifest_path = out / "runtime-view-manifests" / f"{name}.json"
        atomic(manifest_path, {"identity": view_identity, "files": view_manifest})
        runtime_views[name] = view
        runtime_view_identities[name] = {
            **view_identity,
            "manifest_path": str(manifest_path),
            "manifest_sha256": sha(manifest_path),
        }
        runtime_view_manifests[name] = view_manifest
    requested_identities = {
        name: {
            "path": str(tree),
            "sha256": tree_identities[aliases.get(name, name)]["sha256"],
            "neutral_sha256": neutral_identities[aliases.get(name, name)],
            "measured_as": aliases.get(name, name),
        }
        for name, tree in requested.items()
    }
    corpus_sha, corpus_files = evidence.corpus_digest(corpus)
    deps_identity = directory_identity(deps)
    test_deps_identity = directory_identity(test_deps)
    runtime_python = runtime / "bin" / "python3.14"
    if not runtime_python.is_file():
        parser.error(f"Runtime lacks bin/python3.14: {runtime}")
    version = subprocess.run(
        [str(runtime_python), "--version"], capture_output=True, text=True, timeout=30, check=True
    )
    config = {
        "schema": SCHEMA,
        "mode": args.mode,
        "rounds": rounds_required,
        "phases": phases,
        "arms": tree_identities,
        "runtime_views": runtime_view_identities,
        "comparators": requested_identities,
        "aliases": aliases,
        "corpus": {"path": str(corpus), "sha256": corpus_sha, "files": corpus_files},
        "dependencies": deps_identity,
        "test_dependencies": test_deps_identity,
        "candidate_compatibility": {
            "scope": "fixed authoritative upstream subset; this does not assert full API compatibility",
            "bundle": compatibility_bundle_identity,
        },
        "runtime": {
            "path": str(runtime),
            "python": (version.stdout or version.stderr).strip(),
            "python_sha256": sha(runtime_python),
        },
        "rcfile": {"path": str(rcfile), "sha256": sha(rcfile)},
        "pylint_args": [
            "--jobs=1",
            "--persistent=no",
            "--score=n",
            "--reports=n",
            "--output-format=json2",
        ],
        "cache_policy": "fresh writable cache per arm/round; unmeasured pylint --version prewarm; OS cache not flushed",
        "measurement": (
            "parent monotonic wall clock; bwrap --info-fd child-pid is verified as namespace PID 1; "
            "the exact /runtime/bin/python3.14 namespace PID 2 descendant is measured from host "
            "/proc/PID/status VmHWM; outer-bwrap wait4 CPU/RSS is diagnostic and excluded"
        ),
        "rss_measurement_method": RSS_MEASUREMENT_METHOD,
        "pairing": "all arms consecutive per phase in rotated and reversed balanced orders",
        "sandbox": "linux-bwrap-pylint-v2; no network; judge, oracle and evidence not mounted",
        "cpu_affinity": sorted(os.sched_getaffinity(0)),
    }
    config_sha = evidence.digest(config)
    config_path = out / "config.json"
    if config_path.exists():
        if json.loads(config_path.read_text(encoding="utf-8")) != config:
            parser.error("--resume configuration differs from the saved run")
    else:
        atomic(config_path, config)

    status_path = out / "status.json"
    events_path = out / "events.jsonl"
    prior_status = json.loads(status_path.read_text(encoding="utf-8")) if status_path.exists() else {}
    started_at = prior_status.get("started_at", now())
    unchanged_from = unchanged_match_sources(
        args.mode, tree_identities["candidate"]["sha256"], requested_identities, neutral_identities["candidate"]
    )
    skip_reason = None
    if unchanged_from:
        byte_same = [
            name for name in unchanged_from
            if tree_identities["candidate"]["sha256"] == requested_identities[name]["sha256"]
        ]
        skip_reason = (
            ("Unchanged candidate is byte-identical to " if byte_same == unchanged_from
             else "Unchanged candidate differs only in line endings from ")
            + "/".join(unchanged_from)
            + "; it cannot become a promotion nominee"
        )
    units_total = 0 if skip_reason else 1 + len(phases) + rounds_required * len(arms) * len(phases)
    units_done = 0
    invocation_started = time.monotonic()

    def progress(stage: str, state: str = "running") -> None:
        value = {
            "status": state,
            "units_done": units_done,
            "units_total": units_total,
            "started_at": started_at,
            "updated_at": now(),
            "stage": stage,
            "pid": os.getpid(),
            "elapsed_seconds_this_invocation": time.monotonic() - invocation_started,
        }
        atomic(status_path, value)
        print(json.dumps(value, sort_keys=True), flush=True)

    def event(value) -> None:
        append(events_path, {"timestamp": now(), **value})

    if skip_reason:
        result = {
            "schema": SCHEMA,
            "rss_measurement_method": RSS_MEASUREMENT_METHOD,
            "status": "skipped",
            "mode": args.mode,
            "started_at": started_at,
            "completed_at": now(),
            "config_sha256": config_sha,
            "measurement_valid": False,
            "skip": {"reason": skip_reason, "equivalent_to": unchanged_from},
            "correctness": {
                "candidate_compatibility_tests_passed": None,
                "all_arms_matched_parent_stock_oracle": False,
                "scope": "No correctness claim; unchanged match candidate was not measured",
            },
            "arms": {
                "candidate": {"source": tree_identities["candidate"]},
                **{
                    name: {"source": identity, "measured_as": identity["measured_as"]}
                    for name, identity in requested_identities.items()
                },
            },
            "runtime_views": runtime_view_identities,
            "comparisons": {},
            "eligibility": {"eligible": False, "why": [skip_reason]},
        }
        atomic(out / "result.json", result)
        event({"event": "unchanged_candidate_skipped", "reason": skip_reason})
        progress(skip_reason, "complete")
        print(json.dumps({"skip": result["skip"], "eligibility": result["eligibility"]}, sort_keys=True))
        return 0

    def sandbox_argv(arm: str, cache: Path, python_args: list[str]) -> list[str]:
        return sandbox.sandbox_command(runtime_views[arm], corpus, deps, runtime, rcfile, python_args, cache)

    def warm(arm: str, folder: Path) -> None:
        cache = folder / "cache"
        cache.mkdir(parents=True, exist_ok=True)
        command = sandbox_argv(arm, cache, ["-m", "pylint", "--version"])
        completed = subprocess.run(command, capture_output=True, timeout=90, check=False,
                                   pass_fds=sandbox.sandbox_pass_fds())
        receipt = {
            "measured": False,
            "command": command,
            "exit_code": completed.returncode,
            "stdout": completed.stdout.decode("utf-8", "replace"),
            "stderr": completed.stderr.decode("utf-8", "replace"),
        }
        atomic(folder / "warmup.json", receipt)
        if completed.returncode:
            raise RuntimeError(f"Warm-up failed for {arm}: {receipt['stderr'][-1200:]}")

    def measure(phase: str, arm: str, folder: Path):
        stdout_path = folder / f"{phase}.stdout.json"
        stderr_path = folder / f"{phase}.stderr.txt"
        python_args = [
            "-m",
            "pylint",
            "--rcfile=/league.pylintrc",
            *config["pylint_args"],
            *evidence.PHASES[phase]["args"],
            *evidence.PHASES[phase]["targets"],
        ]
        command = sandbox_argv(arm, folder / "cache", python_args)
        with stdout_path.open("wb") as stdout, stderr_path.open("wb") as stderr:
            operation = run_sandboxed_process(
                command,
                stdout,
                stderr,
                args.operation_timeout,
                sandbox.sandbox_pass_fds(),
            )
        row = {
            "phase": phase,
            "arm": arm,
            "tree_sha256": tree_identities[arm]["sha256"],
            "runtime_view_sha256": runtime_view_identities[arm]["sha256"],
            **operation,
            "stdout_path": str(stdout_path),
            "stdout_sha256": sha(stdout_path),
            "stderr_path": str(stderr_path),
            "stderr_sha256": sha(stderr_path),
        }
        atomic(folder / f"{phase}.operation.json", row)
        event({"event": "operation", **row})
        if row["timed_out"] or not evidence.ok_exit(row["exit_code"]):
            tail = stderr_path.read_text(encoding="utf-8", errors="replace")[-1200:]
            raise RuntimeError(
                f"{arm}/{phase}: exit {row['exit_code']}, timeout={row['timed_out']}: {tail}"
            )
        if (
            row["duration_seconds"] <= 0
            or not row["rss_measurement_valid"]
            or not isinstance(row["peak_rss_bytes"], int)
            or row["peak_rss_bytes"] <= 0
        ):
            raise RuntimeError(
                f"{arm}/{phase}: invalid payload RSS measurement: "
                f"{row['rss_measurement']['error']}"
            )
        try:
            payload = json.loads(stdout_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise RuntimeError(f"{arm}/{phase}: stdout is not Pylint json2: {exc}") from exc
        actual = {
            "exit_code": row["exit_code"],
            "messages": evidence.normalize_messages(payload, corpus),
        }
        actual_path = folder / f"{phase}.actual.json"
        atomic(actual_path, actual)
        row["actual_path"] = str(actual_path)
        row["actual_sha256"] = sha(actual_path)
        row["normalized_sha256"] = evidence.digest(actual)
        return row, actual

    compatibility_path = out / "compatibility.json"

    def compatibility_receipt_valid(receipt: dict) -> bool:
        try:
            operation = receipt["operation"]
            junit = operation["junit"]
            return (
                receipt.get("status") == "complete"
                and receipt.get("config_sha256") == config_sha
                and receipt.get("candidate_sha256") == tree_identities["candidate"]["sha256"]
                and receipt.get("runtime_view_sha256") == runtime_view_identities["candidate"]["sha256"]
                and receipt.get("test_bundle_sha256") == compatibility_bundle_identity["sha256"]
                and valid_import_receipt(operation["import_receipt"])
                and sha(Path(operation["import_receipt_path"])) == operation["import_receipt_sha256"]
                and sha(Path(operation["junit_path"])) == operation["junit_sha256"]
                and sha(Path(operation["stdout_path"])) == operation["stdout_sha256"]
                and sha(Path(operation["stderr_path"])) == operation["stderr_sha256"]
                and operation.get("exit_code") == 0
                and not operation.get("timed_out")
                and operation.get("rss_measurement_valid") is True
                and isinstance(operation.get("peak_rss_bytes"), int)
                and operation["peak_rss_bytes"] > 0
                and junit.get("tests", 0) >= 12
                and junit.get("failures") == 0
                and junit.get("errors") == 0
                and junit.get("skipped") == 0
            )
        except (KeyError, OSError, TypeError, ValueError):
            return False

    def run_candidate_compatibility() -> dict:
        folder = next_attempt(out, "compatibility")
        cache = folder / "cache"
        cache.mkdir()
        stdout_path = folder / "pytest.stdout.txt"
        stderr_path = folder / "pytest.stderr.txt"
        sandbox_cache = sandbox_cache_storage_path(cache)
        sandbox_import_receipt_path = sandbox_cache / "imports.json"
        sandbox_junit_path = sandbox_cache / "pytest.junit.xml"
        import_receipt_path = folder / "imports.json"
        junit_path = folder / "pytest.junit.xml"
        driver = r'''
import json
import os
from pathlib import Path
import sys

os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
sys.dont_write_bytecode = True
import pytest
import pylint
import astroid

def module_details(module):
    return {
        "file": str(Path(module.__file__).resolve()),
        "version": getattr(module, "__version__", None),
    }

receipt = {
    "imports": {
        "pytest": module_details(pytest),
        "pylint": module_details(pylint),
        "astroid": module_details(astroid),
    },
    "python": sys.executable,
    "python_version": sys.version,
    "sys_path": sys.path,
}
for name, root in (("pylint", "/candidate/pylint"), ("astroid", "/candidate/astroid")):
    path = Path(receipt["imports"][name]["file"])
    if not path.is_relative_to(Path(root)):
        raise RuntimeError(f"{name} imported outside candidate: {path}")
pytest_path = Path(receipt["imports"]["pytest"]["file"])
if not pytest_path.is_relative_to(Path("/test-deps")):
    raise RuntimeError(f"pytest imported outside fixed test dependencies: {pytest_path}")
Path("/cache/imports.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
# Real counterexample recovered from the earlier season review: inference must
# observe a newly registered transform even after the expression was inferred.
from astroid import nodes
from astroid.transforms import TransformVisitor
semantic_module = astroid.parse("x=1\ny=x+1\n")
semantic_constant = astroid.parse("10").body[0].value
semantic_expression = semantic_module.body[1].value
assert [v.value for v in semantic_expression.infer()] == [2]
def semantic_replacement(node, context=None):
    yield semantic_constant
semantic_visitor = TransformVisitor()
semantic_visitor.register_transform(nodes.Name, astroid.inference_tip(semantic_replacement), lambda node: node.name == "x")
semantic_visitor.visit(semantic_module)
assert [v.value for v in semantic_expression.infer()] == [11], "stale inference after transform registration"
print("SEMANTIC_CHECK transform_after_inference PASS", flush=True)
astroid.MANAGER.clear_cache()
pytest_args = [
    "-q",
    "-p", "no:cacheprovider",
    "--import-mode=importlib",
    "--basetemp=/cache/pytest-tmp",
    "--junitxml=/cache/pytest.junit.xml",
    *TEST_NODES,
]
raise SystemExit(pytest.main(pytest_args))
'''.replace("TEST_NODES", repr(list(COMPATIBILITY_NODES)))
        command = sandbox.sandbox_command(
            runtime_views["candidate"],
            corpus,
            deps,
            runtime,
            rcfile,
            ["-c", driver],
            cache,
            tests=compatibility_bundle,
            test_deps=test_deps,
        )
        with stdout_path.open("wb") as stdout, stderr_path.open("wb") as stderr:
            operation = run_sandboxed_process(
                command,
                stdout,
                stderr,
                args.operation_timeout,
                sandbox.sandbox_pass_fds(),
            )

        failures = []
        import_receipt = None
        junit = None
        try:
            retain_regular_file(sandbox_import_receipt_path, import_receipt_path, 1024 * 1024)
        except (OSError, ValueError, RuntimeError) as exc:
            failures.append(f"candidate import receipt was not retained: {exc}")
        try:
            retain_regular_file(sandbox_junit_path, junit_path, 16 * 1024 * 1024)
        except (OSError, ValueError, RuntimeError) as exc:
            failures.append(f"pytest JUnit evidence was not retained: {exc}")
        if import_receipt_path.is_file():
            try:
                import_receipt = json.loads(import_receipt_path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                failures.append(f"invalid import receipt: {exc}")
        else:
            failures.append("candidate import receipt was not created")
        if import_receipt is not None and not valid_import_receipt(import_receipt):
            failures.append("pylint/astroid/pytest did not import from the required mounted trees")
        if junit_path.is_file():
            try:
                junit = junit_summary(junit_path)
            except (ElementTree.ParseError, OSError, TypeError, ValueError) as exc:
                failures.append(f"invalid pytest JUnit evidence: {exc}")
        else:
            failures.append("pytest JUnit evidence was not created")
        if operation["timed_out"]:
            failures.append(f"compatibility tests exceeded {args.operation_timeout}s")
        if operation["exit_code"] != 0:
            failures.append(f"pytest exited {operation['exit_code']}")
        if not operation["rss_measurement_valid"]:
            failures.append(
                "pytest payload RSS measurement invalid: "
                + str(operation["rss_measurement"]["error"])
            )
        if junit is not None:
            if junit["tests"] < 12:
                failures.append(f"pytest ran only {junit['tests']} tests; expected at least 12")
            if junit["failures"] or junit["errors"] or junit["skipped"]:
                failures.append(
                    "pytest reported "
                    f"{junit['failures']} failures, {junit['errors']} errors and {junit['skipped']} skips"
                )
        operation = {
            "candidate_sha256": tree_identities["candidate"]["sha256"],
            "runtime_view": runtime_view_identities["candidate"],
            **operation,
            "nodes": list(COMPATIBILITY_NODES),
            "stdout_path": str(stdout_path),
            "stdout_sha256": sha(stdout_path),
            "stderr_path": str(stderr_path),
            "stderr_sha256": sha(stderr_path),
            "import_receipt": import_receipt,
            "import_receipt_path": str(import_receipt_path) if import_receipt_path.is_file() else None,
            "import_receipt_sha256": sha(import_receipt_path) if import_receipt_path.is_file() else None,
            "junit": junit,
            "junit_path": str(junit_path) if junit_path.is_file() else None,
            "junit_sha256": sha(junit_path) if junit_path.is_file() else None,
        }
        receipt = {
            "status": "failed" if failures else "complete",
            "config_sha256": config_sha,
            "candidate_sha256": tree_identities["candidate"]["sha256"],
            "runtime_view_sha256": runtime_view_identities["candidate"]["sha256"],
            "test_bundle_sha256": compatibility_bundle_identity["sha256"],
            "test_dependencies_sha256": test_deps_identity["sha256"],
            "scope": "selected upstream Pylint/Astroid tests; not a full API compatibility claim",
            "operation": operation,
            "failures": failures,
        }
        atomic(compatibility_path, receipt)
        event({
            "event": "candidate_compatibility",
            "status": receipt["status"],
            "tests": junit["tests"] if junit else 0,
            "failures": failures,
            "candidate_sha256": tree_identities["candidate"]["sha256"],
        })
        if failures:
            tail = stderr_path.read_text(encoding="utf-8", errors="replace")[-1200:]
            raise RuntimeError("Candidate compatibility failed: " + "; ".join(failures) + f"; stderr: {tail}")
        return receipt

    judge_cpus = os.environ.get("PYLINT_JUDGE_CPUS")
    shared_lock = Path(__file__).resolve().parent / "shared" / "benchmark.lock"
    if judge_cpus:
        # Official judge lanes: hold the global lock in shared mode and pin this job to
        # one exclusive physical CPU from the official pool, so several candidates can
        # be judged at once. Each candidate/stock pair still shares one CPU.
        from remote_lanes import ResearchLane
        pool = tuple(int(part) for part in judge_cpus.split(",") if part)
        lock = ResearchLane(shared_lock, timeout=args.lock_timeout, pool=pool, lane_dir_name="official-lanes")
    else:
        lock = BenchmarkLock(shared_lock, timeout=args.lock_timeout)
    progress("waiting for the global benchmark lock")
    try:
        lock.acquire(lambda *stage: progress(stage[0] if stage else "waiting for the global benchmark lock"))
        if judge_cpus:
            progress(f"official judge lane CPU {lock.cpu} acquired")
        else:
            progress("global benchmark lock acquired")

        compatibility = None
        if args.resume and compatibility_path.exists():
            saved_compatibility = json.loads(compatibility_path.read_text(encoding="utf-8"))
            if not compatibility_receipt_valid(saved_compatibility):
                raise RuntimeError("Saved candidate compatibility evidence is incomplete or changed")
            compatibility = saved_compatibility
            units_done += 1
            progress("reused complete candidate compatibility evidence")
        if compatibility is None:
            progress("run candidate compatibility tests from the trusted upstream subset")
            compatibility = run_candidate_compatibility()
            units_done += 1
            progress(
                f"candidate compatibility passed: {compatibility['operation']['junit']['tests']} tests"
            )

        oracle_path = out / "oracle.json"
        oracle = None
        if args.resume and oracle_path.exists():
            candidate_oracle = json.loads(oracle_path.read_text(encoding="utf-8"))
            if (
                candidate_oracle.get("status") == "complete"
                and candidate_oracle.get("config_sha256") == config_sha
                and set(candidate_oracle.get("messages", {})) == set(phases)
                and all(
                    sha(Path(row["stdout_path"])) == row["stdout_sha256"]
                    and sha(Path(row["actual_path"])) == row["actual_sha256"]
                    for row in candidate_oracle.get("operations", [])
                )
            ):
                oracle = candidate_oracle
                units_done += len(phases)
                progress("reused complete parent-owned stock oracle")
        if oracle is None:
            oracle_root = next_attempt(out, "oracle")
            stock_folder = oracle_root / "stock"
            stock_folder.mkdir()
            warm("stock", stock_folder)
            oracle_messages = {}
            oracle_operations = []
            for phase in phases:
                progress(f"generate parent-owned stock oracle: {phase}")
                row, actual = measure(phase, "stock", stock_folder)
                row["actual_path"] = str(stock_folder / f"{phase}.actual.json")
                row["actual_sha256"] = sha(Path(row["actual_path"]))
                oracle_messages[phase] = actual
                oracle_operations.append(row)
                units_done += 1
                event({"event": "oracle_phase_complete", "phase": phase, "normalized_sha256": row["normalized_sha256"]})
                progress(f"stock oracle complete: {phase}")
            oracle = {
                "status": "complete",
                "config_sha256": config_sha,
                "stock_sha256": tree_identities["stock"]["sha256"],
                "created_at": now(),
                "messages": oracle_messages,
                "operations": oracle_operations,
                "sandbox_visibility": "oracle stayed in the parent namespace and was never mounted",
            }
            atomic(oracle_path, oracle)

        completed_rounds = []
        round_orders = orders(list(arms), rounds_required)
        for round_index in range(1, rounds_required + 1):
            round_path = out / f"round-{round_index:02d}.json"
            if args.resume and round_path.exists():
                saved = json.loads(round_path.read_text(encoding="utf-8"))
                valid_saved = (
                    saved.get("status") == "complete"
                    and saved.get("config_sha256") == config_sha
                    and len(saved.get("operations", [])) == len(arms) * len(phases)
                    and all(
                        sha(Path(row["stdout_path"])) == row["stdout_sha256"]
                        and sha(Path(row["actual_path"])) == row["actual_sha256"]
                        for row in saved.get("operations", [])
                    )
                )
                if not valid_saved:
                    raise RuntimeError(f"Saved round {round_index} is incomplete or changed")
                completed_rounds.append(saved)
                units_done += len(arms) * len(phases)
                progress(f"reused complete round {round_index}")
                continue

            attempt = next_attempt(out, f"round-{round_index:02d}")
            order = round_orders[round_index - 1]
            folders = {arm: attempt / arm for arm in order}
            for arm in order:
                folders[arm].mkdir()
                warm(arm, folders[arm])
            operations = []
            for phase in phases:
                expected = oracle["messages"][phase]
                expected_digest = evidence.digest(expected)
                for arm in order:
                    progress(f"round {round_index}/{rounds_required}: {arm}/{phase}")
                    row, actual = measure(phase, arm, folders[arm])
                    row["verified"] = evidence.digest(actual) == expected_digest
                    row["expected_sha256"] = expected_digest
                    atomic(folders[arm] / f"{phase}.verified.json", row)
                    event(
                        {
                            "event": "parity",
                            "round": round_index,
                            "phase": phase,
                            "arm": arm,
                            "verified": row["verified"],
                        }
                    )
                    if not row["verified"]:
                        raise RuntimeError(f"{arm}/{phase} differs from the parent-owned stock oracle")
                    operations.append(row)
                    units_done += 1
                    progress(f"verified round {round_index}: {arm}/{phase}")
            values = {
                arm: {
                    "seconds": sum(row["duration_seconds"] for row in operations if row["arm"] == arm),
                    "peak_rss_bytes": max(row["peak_rss_bytes"] for row in operations if row["arm"] == arm),
                }
                for arm in order
            }
            comparisons = {}
            for comparator, identity in requested_identities.items():
                measured_as = identity["measured_as"]
                comparisons[f"candidate_vs_{comparator}"] = {
                    "time_saved_pct": 100 * (1 - values["candidate"]["seconds"] / values[measured_as]["seconds"]),
                    "rss_saved_pct": 100
                    * (1 - values["candidate"]["peak_rss_bytes"] / values[measured_as]["peak_rss_bytes"]),
                }
            saved = {
                "status": "complete",
                "config_sha256": config_sha,
                "round": round_index,
                "order": order,
                "operations": operations,
                "values": values,
                "comparisons": comparisons,
            }
            atomic(round_path, saved)
            completed_rounds.append(saved)
            event({"event": "round_complete", "round": round_index, "comparisons": comparisons})

        current_identities = {name: evidence.tree_digest(tree)[0] for name, tree in arms.items()}
        if current_identities != {name: identity["sha256"] for name, identity in tree_identities.items()}:
            raise RuntimeError("A measured source tree changed during the judge run")
        for name, tree in arms.items():
            current_view, current_manifest = prepare_runtime_view(
                tree, runtime_views[name], set(evidence.TREE_SUFFIXES)
            )
            saved_view = runtime_view_identities[name]
            if (
                current_view["sha256"] != saved_view["sha256"]
                or current_view["files"] != saved_view["files"]
                or current_manifest != runtime_view_manifests[name]
                or sha(Path(saved_view["manifest_path"])) != saved_view["manifest_sha256"]
            ):
                raise RuntimeError(f"The parent-owned {name} runtime view changed during the judge run")
        if evidence.corpus_digest(corpus)[0] != corpus_sha or sha(rcfile) != config["rcfile"]["sha256"]:
            raise RuntimeError("The corpus or rcfile changed during the judge run")
        if (
            directory_identity(deps) != deps_identity
            or directory_identity(test_deps) != test_deps_identity
            or sha(runtime_python) != config["runtime"]["python_sha256"]
        ):
            raise RuntimeError("The dependencies or CPython runtime changed during the judge run")
        current_bundle = directory_identity(compatibility_bundle)
        if (
            current_bundle["sha256"] != compatibility_bundle_identity["sha256"]
            or current_bundle["files"] != len(compatibility_bundle_identity["files"])
            or prepare_compatibility_bundle(trusted_tests, compatibility_bundle)
            != compatibility_bundle_identity
        ):
            raise RuntimeError("The trusted compatibility test bundle changed during the judge run")

        arm_summary = {}
        for arm in arms:
            seconds = [round_row["values"][arm]["seconds"] for round_row in completed_rounds]
            rss = [round_row["values"][arm]["peak_rss_bytes"] for round_row in completed_rounds]
            arm_summary[arm] = {
                "median_total_seconds": statistics.median(seconds),
                "median_peak_rss_bytes": statistics.median(rss),
                "maximum_peak_rss_bytes": max(rss),
                "round_seconds": seconds,
                "round_peak_rss_bytes": rss,
            }
        comparisons = {}
        for comparator in requested_identities:
            key = f"candidate_vs_{comparator}"
            changes = [round_row["comparisons"][key] for round_row in completed_rounds]
            comparisons[key] = {
                "time_saved_pct": statistics.median(row["time_saved_pct"] for row in changes),
                "rss_saved_pct": statistics.median(row["rss_saved_pct"] for row in changes),
                "runtime_wins": sum(row["time_saved_pct"] > 0 for row in changes),
                "rounds": rounds_required,
                "pair_changes": changes,
            }

        result_arms = {
            "candidate": {
                **arm_summary["candidate"],
                "source": tree_identities["candidate"],
                "measured_as": "candidate",
                "correctness_passed": True,
            }
        }
        for comparator, identity in requested_identities.items():
            measured_as = identity["measured_as"]
            result_arms[comparator] = {
                **arm_summary[measured_as],
                "source": identity,
                "measured_as": measured_as,
                "correctness_passed": True,
            }

        reasons = []
        incumbent_result = comparisons["candidate_vs_incumbent"]
        stock_result = comparisons["candidate_vs_stock"]
        if args.mode != "promotion":
            reasons.append(f"{args.mode} evidence is measured but cannot promote; promotion requires {PROMOTION_ROUNDS} fresh rounds")
        else:
            if rounds_required != PROMOTION_ROUNDS:
                reasons.append(f"Promotion requires {PROMOTION_ROUNDS} rounds; got {rounds_required}")
            if tree_identities["candidate"]["sha256"] == requested_identities["incumbent"]["sha256"]:
                reasons.append("Candidate is byte-identical to the incumbent")
            if tree_identities["candidate"]["sha256"] == requested_identities["stock"]["sha256"]:
                reasons.append("Candidate is byte-identical to stock")
            for name in ("incumbent", "stock"):
                if (
                    tree_identities["candidate"]["sha256"] != requested_identities[name]["sha256"]
                    and neutral_identities["candidate"] == requested_identities[name]["neutral_sha256"]
                ):
                    reasons.append(f"Candidate differs from {name} only in line endings")
            if incumbent_result["runtime_wins"] < PROMOTION_WINS:
                reasons.append(
                    f"Candidate won {incumbent_result['runtime_wins']}/{PROMOTION_ROUNDS} runtime pairs; "
                    f"at least {PROMOTION_WINS} are required"
                )
            if incumbent_result["time_saved_pct"] < MINIMUM_MEDIAN_RUNTIME_GAIN_PCT:
                reasons.append(
                    f"Median paired runtime gain {incumbent_result['time_saved_pct']:.4f}% is below "
                    f"{MINIMUM_MEDIAN_RUNTIME_GAIN_PCT}%"
                )
            stock_peak = arm_summary[requested_identities["stock"]["measured_as"]]["maximum_peak_rss_bytes"]
            candidate_peak = arm_summary["candidate"]["maximum_peak_rss_bytes"]
            if candidate_peak > stock_peak * 1.02:
                reasons.append(
                    f"Candidate maximum peak RSS exceeds fresh stock by {100 * (candidate_peak / stock_peak - 1):.4f}% (limit 2%)"
                )
            incumbent_growth = -incumbent_result["rss_saved_pct"]
            required_speed = required_speed_for_rss_growth(incumbent_growth)
            if required_speed > 0 and incumbent_result["time_saved_pct"] < required_speed:
                reasons.append(
                    f"RSS grew {incumbent_growth:.4f}% versus incumbent, {incumbent_growth - RSS_NOISE_BAND_PCT:.4f}% "
                    f"beyond the {RSS_NOISE_BAND_PCT}% instrument band, requiring {required_speed:.4f}% speed gain (2:1)"
                )
            if stock_result["time_saved_pct"] <= 0:
                reasons.append(
                    f"Candidate did not beat fresh stock runtime ({stock_result['time_saved_pct']:.4f}%)"
                )
        eligible = args.mode == "promotion" and not reasons
        result = {
            "schema": SCHEMA,
            "rss_measurement_method": RSS_MEASUREMENT_METHOD,
            "status": "complete",
            "mode": args.mode,
            "started_at": started_at,
            "completed_at": now(),
            "config_sha256": config_sha,
            "measurement_valid": True,
            "correctness": {
                "candidate_compatibility_tests_passed": True,
                "candidate_compatibility_path": str(compatibility_path),
                "candidate_compatibility_sha256": sha(compatibility_path),
                "all_arms_matched_parent_stock_oracle": True,
                "verified_units": units_done,
                "total_units": units_total,
                "oracle_path": str(oracle_path),
                "oracle_sha256": sha(oracle_path),
                "scope": "selected upstream compatibility tests plus frozen corpus parity; not full API compatibility",
            },
            "compatibility": compatibility,
            "runtime_views": runtime_view_identities,
            "arms": result_arms,
            "comparisons": comparisons,
            "rounds": completed_rounds,
            "eligibility": {
                "eligible": eligible,
                "why": reasons,
                "policy": {
                    "rounds": PROMOTION_ROUNDS,
                    "reference_rounds": REFERENCE_ROUNDS,
                    "runtime_wins": PROMOTION_WINS,
                    "minimum_median_runtime_gain_pct": MINIMUM_MEDIAN_RUNTIME_GAIN_PCT,
                    "maximum_peak_rss_vs_stock_pct": 2.0,
                    "rss_noise_band_pct": RSS_NOISE_BAND_PCT,
                    "speed_to_incumbent_rss_growth_ratio": 2.0,
                    "must_beat_fresh_stock_runtime": True,
                },
            },
            "ranking_basis": "measured paired runtime and RSS only; no exploration or creativity score",
            "analysis_engine": "Python statistics.median over within-round ratios; raw operation evidence retained",
        }
        atomic(out / "result.json", result)
        progress("all arms matched the parent stock oracle", "complete")
        print(json.dumps({"comparisons": comparisons, "eligibility": result["eligibility"]}, sort_keys=True))
        return 0
    except Exception as exc:
        atomic(out / "error.json", {"error": repr(exc), "timestamp": now(), "config_sha256": config_sha})
        # A broken candidate is a measured failure that must survive and must not
        # erase the other teams' outcomes. The controller still sees exit/status.
        failed_compatibility = None
        if compatibility_path.exists():
            try:
                failed_compatibility = json.loads(compatibility_path.read_text(encoding="utf-8"))
            except ValueError:
                failed_compatibility = {"status": "unreadable", "path": str(compatibility_path)}
        atomic(
            out / "result.json",
            {
                "schema": SCHEMA,
                "rss_measurement_method": RSS_MEASUREMENT_METHOD,
                "status": "failed",
                "mode": args.mode,
                "measurement_valid": False,
                "error": str(exc),
                "started_at": started_at,
                "completed_at": now(),
                "config_sha256": config_sha,
                "arms": tree_identities,
                "runtime_views": runtime_view_identities,
                "compatibility": failed_compatibility,
                "correctness": {
                    "candidate_compatibility_tests_passed": (
                        failed_compatibility is not None and failed_compatibility.get("status") == "complete"
                    ),
                    "all_arms_matched_parent_stock_oracle": False,
                    "scope": "Incomplete or failed run; no performance or full compatibility claim",
                },
                "eligibility": {"eligible": False, "why": [str(exc)]},
                "note": "Incomplete or failed measurement; no performance or correctness claim is permitted.",
            },
        )
        progress(str(exc), "failed")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    finally:
        lock.release()


if __name__ == "__main__":
    raise SystemExit(main())
