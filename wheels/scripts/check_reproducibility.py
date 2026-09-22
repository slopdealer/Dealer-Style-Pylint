#!/usr/bin/env python3
"""Compare the independent second wheel build with the first build."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "dist"
REBUILD = ROOT / "build-work" / "repro-dist"
OUTPUT = ROOT / "receipts" / "build-reproducibility.json"
NAMES = (
    "astroid-4.4.0.dev0+league.2-py3-none-any.whl",
    "pylint-4.1.0.dev0+league.2-py3-none-any.whl",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    wheels: dict[str, dict[str, object]] = {}
    for name in NAMES:
        original = ORIGINAL / name
        rebuild = REBUILD / name
        original_bytes = original.read_bytes()
        rebuild_bytes = rebuild.read_bytes()
        wheels[name] = {
            "byte_identical": original_bytes == rebuild_bytes,
            "original_bytes": len(original_bytes),
            "rebuild_bytes": len(rebuild_bytes),
            "original_sha256": digest(original),
            "rebuild_sha256": digest(rebuild),
        }
        assert wheels[name]["byte_identical"]
        assert wheels[name]["original_sha256"] == wheels[name]["rebuild_sha256"]
    result = {
        "status": "pass",
        "affinity": [44, 45, 46, 47],
        "build_frontend": "uv 0.12.17",
        "source_date_epoch": 1704067200,
        "wheels": wheels,
    }
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS -> {OUTPUT}")


if __name__ == "__main__":
    main()
