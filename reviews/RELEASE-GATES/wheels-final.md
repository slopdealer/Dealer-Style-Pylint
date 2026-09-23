# Wheels-final release gate report

## Outcome

**PASS — every requested packaging-gate acceptance item passed on the rebuilt RC2 bytes.** No upload or external publication was performed.

| Acceptance item | Result | Receipts |
|---|---|---|
| Rebuild Astroid and Pylint from BASE with `+league.2` labels | PASS | `receipts/wheel-inspection.json`, `receipts/build-reproducibility.json` |
| Pylint console metadata targets `pylint._console:_run_pylint_console` | PASS | `receipts/wheel-inspection.json`, `receipts/console-boundary.json` |
| Hash-pinned find-links page regenerated | PASS | `find-links/index.html`, `receipts/find-links.json` |
| Fresh uv-venv installs on CPython 3.11, 3.13, pinned 3.14 | PASS | `receipts/install-3.11.json`, `receipts/install-3.13.json`, `receipts/install-3.14.json` |
| Seven phases through both `pylint` and `python -m pylint` | PASS, 42/42 installed comparisons | `receipts/fresh-venv-parity.json`, `receipts/parity-audit.json` |
| `pylint --version` exposes local labels | PASS | `receipts/fresh-venv-parity.json`, `receipts/console-boundary.json` |
| Build reproducibility (two builds) | PASS, byte-for-byte | `receipts/build-reproducibility.json` |

Final wheels:

- `dist/astroid-4.4.0.dev0+league.2-py3-none-any.whl` — 318,538 bytes, SHA-256 `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75`
- `dist/pylint-4.1.0.dev0+league.2-py3-none-any.whl` — 603,081 bytes, SHA-256 `3f133e3a22b36e450c6ca0cf082dfae530ff30b65315d0c880b78703c315ac5c`

The final deliverables are `dist/`, `find-links/`, `INSTALL.md`, `receipts/`, this report, and `POST.txt`.

## Governing inputs

- Acceptance plan: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/RELEASE-PLAN.md`
- Contract/switches: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC/repair/CHANGES.md` (the BASE-adjacent `CHANGES.md` path named in the brief was absent)
- Prior packaging evidence: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/packaging/REPORT.md`
- Scratch: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/wheels-final`

## Steps

1. Required inputs read; packaging work is pending.
2. Reusable packaging inputs inventoried. The prior lane’s scripts are +league.1/CPU-62-63 aware and will be copied into scratch and adjusted for +league.2/CPU-42-43. BASE has package-only trees, so the pinned upstream packaging staging will be retained and BASE package code overlaid.
3. Scratch staging prepared: BASE overlay counts are 97 Astroid and 183 Pylint Python files; the pinned upstream Pylint package data files are present, and the old `_console_entry.py` helper was removed. Receipt-producing scripts and build cache are now local to this scratch directory.
4. Metadata prepared: `astroid==4.4.0.dev0+league.2`, `pylint==4.1.0.dev0+league.2`, exact Pylint dependency on that Astroid label, and the supplied patch’s `pylint._console:_run_pylint_console` entry target. Patch SHA-256: `26dc9907860bd296a5f523361b08bf018133128df53733e9cc5c7e7068db33ab`. Copied validators are set to affinity 42/43 and the +league.2 label; syntax checks passed.
5. First deterministic build completed with uv 0.12.17, setuptools build isolation from the reused local cache, `SOURCE_DATE_EPOCH=1704067200`, and affinity 42-43. Artifacts: `dist/astroid-4.4.0.dev0+league.2-py3-none-any.whl` (318,538 bytes, SHA-256 `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75`) and `dist/pylint-4.1.0.dev0+league.2-py3-none-any.whl` (603,081 bytes, SHA-256 `3f133e3a22b36e450c6ca0cf082dfae530ff30b65315d0c880b78703c315ac5c`).
6. Independent second build in `build-work/repro-dist` is byte-for-byte identical for both wheels. Receipt: `receipts/build-reproducibility.json`; both `byte_for_byte_equal` checks are true and reproduce the first-build SHA-256 values.
7. `find-links/index.html` was regenerated from `dist/`; both relative wheel links are hash-pinned to the recorded digests and declare `>=3.10.0`. `INSTALL.md` contains the two exact `pip install --find-links` lines for `astroid==4.4.0.dev0+league.2` and `pylint==4.1.0.dev0+league.2`.
8. Fresh installs passed on CPython 3.11.16, 3.13.15, and pinned CPython 3.14.0. Each used the local `find-links/index.html`, installed Astroid then Pylint at the exact +league.2 pins, passed `pip check`, resolved imports inside the new venv, found one RECORD-owned `pylint` launcher, and found both declared Pylint package-data files. Receipts: `receipts/install-3.11.json`, `receipts/install-3.13.json`, `receipts/install-3.14.json`.
9. Corpus parity passed for all seven phases (`startup`, `werkzeug`, `jinja2`, `click`, `web`, `rich`, `click-ext`) on all three installed versions through both `python -m pylint` and the generated `pylint` console script. The validator recorded 63 valid JSON2 processes and 42 installed-vs-stock comparisons; normalized messages, exit bitmasks, module-vs-console outputs, version commands, and empty stderr all matched. Receipt: `receipts/fresh-venv-parity.json`; raw outputs: `receipts/parity/{3.11,3.13,3.14}/{stock,module,console}/`.
10. Independent parity audit passed from stored outputs without rerunning Pylint: 63 raw process outputs and 42 installed-vs-stock comparisons reproduced all stored hashes, full statistics, all message fields after only the established R0801 quoted-line normalization, and exits. Receipt: `receipts/parity-audit.json` (17 byte-identical JSONs; 25 canonical-only differences).
11. The exact installed console boundary matrix passed all 21 cases on pinned CPython 3.14.0: RECORD-owned direct/PATH/symlink/python-script launchers reached the guarded fast-exit route; copied/raw-exec/runpy/private/public wrappers, pre-existing callbacks, live threads, coverage, and 3.11/3.13 declined; output-file and late-plugin callbacks also declined and preserved complete buffered output. Receipt: `receipts/console-boundary.json`; coverage measured 183 installed Pylint Python files.
12. Final consistency pass regenerated and validated the index, reran wheel inspection, and reran the independent parity audit. All final receipt statuses are `pass`; wheel hashes are unchanged.
13. Final artifact audit passed: both wheels, find-links, INSTALL, all required receipts, this report, and POST are present; 63 stdout and 63 stderr parity files are present; POST is 1,176 bytes; and final hashes match the recorded receipts.

## Scope notes

The console matrix was an additional lifecycle witness: all 21 cases passed, including the RC2 automatic declines for output closers, late callbacks, wrappers, coverage, live threads, and unsupported versions. It is recorded in `receipts/console-boundary.json`.

This gate does not claim full upstream suites, CPython 3.10/3.12, non-Linux platforms, third-party plugin suites, or timing/42-round performance results. The release contract and switches were read from `RELEASE-RC/repair/CHANGES.md`; this packaging gate exercised the default corpus path and the installed console ownership boundary, not a separate switch matrix.
