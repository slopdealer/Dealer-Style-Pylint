#!/usr/bin/env python3
"""Independently audit stored corpus outputs without rerunning Pylint."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "receipts" / "fresh-venv-parity.json"
OUTPUT = ROOT / "receipts" / "parity-audit.json"
CORPUS = Path("/opt/zkgolf/corpus/pylint-stock-comparison-20260909/project/workloads/corpus/packages")
EVIDENCE_PATH = Path("/opt/zkgolf/corpus/pylint-stock-comparison-20260909/project/tools/league_evidence.py")


def load_evidence() -> Any:
    spec = importlib.util.spec_from_file_location("packaging_audit_evidence", EVIDENCE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


EVIDENCE = load_evidence()


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def complete_message_view(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Retain every JSON2 message field, applying only the established R0801 text rule."""
    rows = []
    for original in payload["messages"]:
        row = dict(original)
        if row.get("messageId") == "R0801" and isinstance(row.get("message"), str):
            row["message"] = "\n".join(
                line
                for line in row["message"].splitlines()
                if line.startswith(("Similar lines", "=="))
            )
        rows.append(row)
    rows.sort(key=lambda row: json.dumps(row, sort_keys=True, separators=(",", ":")))
    return rows


def main() -> None:
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    assert summary["status"] == "pass"
    audit: dict[str, Any] = {"status": "pass", "versions": {}, "checks": {}}
    total_runs = 0
    installed_comparisons = 0
    raw_equal = 0
    raw_different_but_canonical_equal = 0
    for version, version_result in sorted(summary["versions"].items()):
        by_phase: dict[str, dict[str, dict[str, Any]]] = {}
        for row in version_result["runs"]:
            by_phase.setdefault(row["phase"], {})[row["route"]] = row
        version_audit: dict[str, Any] = {}
        for phase, routes in sorted(by_phase.items()):
            assert set(routes) == {"stock", "module", "console"}, (version, phase, routes)
            loaded: dict[str, tuple[bytes, dict[str, Any]]] = {}
            for route, row in routes.items():
                stdout = (ROOT / row["stdout_path"]).read_bytes()
                stderr = (ROOT / row["stderr_path"]).read_bytes()
                assert sha256(stdout) == row["stdout_sha256"]
                assert sha256(stderr) == row["stderr_sha256"]
                assert stderr == b""
                payload = json.loads(stdout)
                normalized = EVIDENCE.normalize_messages(payload, CORPUS)
                normalized_sha = sha256(
                    json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode()
                )
                assert normalized_sha == row["normalized_sha256"]
                assert len(normalized) == row["message_count"]
                loaded[route] = (stdout, payload)
                total_runs += 1

            stock_stdout, stock_payload = loaded["stock"]
            stock_complete = complete_message_view(stock_payload)
            phase_audit: dict[str, Any] = {
                "stock_messages": len(stock_complete),
                "stock_exit_code": routes["stock"]["exit_code"],
                "installed": {},
            }
            for route in ("module", "console"):
                stdout, payload = loaded[route]
                raw_match = stdout == stock_stdout
                full_messages_match = complete_message_view(payload) == stock_complete
                statistics_match = payload["statistics"] == stock_payload["statistics"]
                exit_match = routes[route]["exit_code"] == routes["stock"]["exit_code"]
                assert full_messages_match and statistics_match and exit_match
                installed_comparisons += 1
                raw_equal += int(raw_match)
                raw_different_but_canonical_equal += int(not raw_match)
                phase_audit["installed"][route] = {
                    "raw_json_equal": raw_match,
                    "all_message_fields_equal_after_r0801_rule": full_messages_match,
                    "statistics_equal": statistics_match,
                    "exit_code_equal": exit_match,
                }
            version_audit[phase] = phase_audit
        audit["versions"][version] = version_audit

    expected_runs = len(summary["versions"]) * len(summary["phases"]) * 3
    expected_comparisons = len(summary["versions"]) * len(summary["phases"]) * 2
    assert total_runs == expected_runs == summary["counts"]["processes"]
    assert installed_comparisons == expected_comparisons == summary["counts"]["installed_stock_comparisons"]
    audit["counts"] = {
        "raw_process_outputs": total_runs,
        "installed_stock_comparisons": installed_comparisons,
        "raw_json_equal_to_stock": raw_equal,
        "raw_json_different_but_canonical_equal": raw_different_but_canonical_equal,
    }
    audit["checks"] = {
        "stored_hashes_reproduced": True,
        "all_stderr_empty": True,
        "all_normalized_hashes_reproduced": True,
        "all_json2_statistics_equal": True,
        "all_json2_message_fields_equal_after_only_r0801_rule": True,
        "all_exit_codes_equal": True,
    }
    OUTPUT.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(audit["counts"], sort_keys=True))
    print(f"PASS -> {OUTPUT}")


if __name__ == "__main__":
    main()
