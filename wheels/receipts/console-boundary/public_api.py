from pylint import run_pylint
try:
    run_pylint(["--version"])
except SystemExit as exc:
    assert exc.code == 0

from pathlib import Path
import os
with Path(os.environ["PYLINT_PACKAGING_WITNESS_LOG"]).open(
    "a", encoding="utf-8"
) as stream:
    stream.write('public-caller-survived' + "\n")

raise SystemExit(73)
