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
        stream.write(event + "\n")

def register(linter: object) -> None:
    del linter
    global _handle
    _handle = Path(os.environ["PYLINT_PACKAGING_PLUGIN_SUMMARY"]).open(
        "w", encoding="utf-8"
    )

    def _late_callback() -> None:
        _append("late-plugin-atexit-ran")
        _handle.write("late-buffered\n")

    atexit.register(_late_callback)
