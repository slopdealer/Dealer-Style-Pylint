from pylint._console import _run_pylint_console
try:
    _run_pylint_console()
except SystemExit as exc:
    assert exc.code == 0

from pathlib import Path
import os
with Path(os.environ["PYLINT_PACKAGING_WITNESS_LOG"]).open(
    "a", encoding="utf-8"
) as stream:
    stream.write('private-caller-survived' + "\n")

raise SystemExit(73)
