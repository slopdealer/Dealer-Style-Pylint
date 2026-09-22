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
            stream.write(event + "\n")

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
