from pathlib import Path
import sys
script = '/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/wheels-final2/venvs/3.14/bin/pylint'
sys.argv[:] = [script, "--version"]
namespace = {"__name__": "__main__", "__file__": script, "__package__": None}
try:
    exec(compile(Path(script).read_text(encoding="utf-8"), script, "exec"), namespace)
except SystemExit as exc:
    assert exc.code == 0

from pathlib import Path
import os
with Path(os.environ["PYLINT_PACKAGING_WITNESS_LOG"]).open(
    "a", encoding="utf-8"
) as stream:
    stream.write('raw-exec-caller-survived' + "\n")

raise SystemExit(73)
