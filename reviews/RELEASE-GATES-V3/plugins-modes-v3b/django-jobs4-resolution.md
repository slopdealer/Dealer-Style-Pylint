# plugins-modes-v3b "release blocker" — resolved as a harness artifact (2026-09-24)

Gate report: full-Django `--jobs=4` differed from stock (stock E0401 `Unable to import 'yaml'` at
django/core/serializers/pyyaml.py:10; wheel R0901 at :24), 6/6 rounds.

Cause: the gate harness gave the release arms a different PYTHONPATH. The wheel arms' path included
`scouts/RELEASE-2/plugins-modes/witness-venv/lib/python3.14/site-packages`, which contains PyYAML 6.0.3; the stock
arm's path did not. With `yaml` importable, the class hierarchy resolves and R0901 replaces E0401 — correct behaviour
for that environment.

Checks (box, CPUs 60-63, CPython 3.14.0):
- Source trees stock / RC2 tree-final / V3 tree-v3 / work-L / work-G with identical paths: all 14,759 messages,
  E0401=56, R0901=138, same pyyaml.py rows (`tmp/v3_django_jobs.py`).
- Installed +league.3 wheel venv vs stock, same tail path (linux-deps, plugins venv, plugins), `--jobs=4 django`,
  two rounds each: rc 30, 14,759 messages, normalized message hash 172e55bdd14d314b identical in all four runs,
  pyyaml.py E0401 at line 10 in all four.
Verdict: no divergence in the release bytes; the gate's other items stand as PASS.
