import runpy
import sys
sys.argv[:] = ['/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/wheels-final2/venvs/3.14/bin/pylint', "--version"]
try:
    runpy.run_path('/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/wheels-final2/venvs/3.14/bin/pylint', run_name="__main__")
except SystemExit as exc:
    assert exc.code == 0

from pathlib import Path
import os
with Path(os.environ["PYLINT_PACKAGING_WITNESS_LOG"]).open(
    "a", encoding="utf-8"
) as stream:
    stream.write('runpy-caller-survived' + "\n")

raise SystemExit(73)
