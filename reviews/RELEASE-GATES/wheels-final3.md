# Release-gate packaging report

## Outcome

**PASS.** All requested packaging acceptance items pass on fresh `+league.2` artifacts. Nothing was uploaded; staging and all generated evidence stayed under this scratch directory.

| Acceptance item | Result | Receipt |
|---|---|---|
| Wheels rebuilt from BASE RC2 with `+league.2` | PASS | `dist/`, `receipts/wheel-inspection.json` |
| Console entry point targets `pylint._console:_run_pylint_console` | PASS (archive, installed metadata, 21-case witness) | `receipts/wheel-inspection.json`, `receipts/console-boundary.json` |
| Hash-pinned find-links and two-line install instructions | PASS | `find-links/index.html`, `INSTALL.md` |
| Fresh CPython 3.11/3.13/3.14 installs | PASS | `receipts/install-3.11.json`, `receipts/install-3.13.json`, `receipts/install-3.14.json` |
| Seven-phase installed parity at both entries | PASS: 42/42 comparisons, 63 processes | `receipts/fresh-venv-parity.json`, `receipts/parity-audit.json` |
| Version labels and reproducible second build | PASS | `receipts/build-reproducibility.json` |

The first scratch build was intentionally rejected before any install: it emitted plain `4.4.0.dev0` and `4.1.0.dev0` wheel filenames because the final runtime overlay had restored BASE's original `__pkginfo__` values after the initial version edit. Those invalid scratch outputs are not used; the label edit is being reapplied after overlay completion.

## Method

Inputs read: `RELEASE-PLAN.md`, `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/CHANGES.md`, the supplied RC console-entry patch, and the prior RELEASE-2 packaging report. All generated files remain under this scratch directory; BASE, S025, STOCK, and `evidence/` are read-only.

Staging uses pinned upstream project metadata/resources plus BASE RC2 runtime package directories. The runtime package identity check is exact for Astroid and exact for Pylint except for the seven intended upstream resources (`extensions/*.rst`, `py.typed`, `testutils/testing_pylintrc`) retained by the packaging tree. The supplied patch SHA-256 is `26dc9907860bd296a5f523361b08bf018133128df53733e9cc5c7e7068db33ab`; staged Pylint metadata now names `pylint._console:_run_pylint_console`, and the two versions/dependency are `4.4.0.dev0+league.2`, `4.1.0.dev0+league.2`, and exact paired Astroid respectively.

The first valid build produced `astroid-4.4.0.dev0+league.2-py3-none-any.whl` (318,538 bytes, SHA-256 `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75`) and `pylint-4.1.0.dev0+league.2-py3-none-any.whl` (603,256 bytes, SHA-256 `bad25228d2362e2ff6e94b088ab3ea06a97fe055d181d3aa4c2b1b51ce03dd5c`). The wheel audit passed all member hashes/sizes, pure-wheel tags, exact source identity, package data, and paired dependency checks.

The clean-copy second build reproduced both files byte-for-byte (`receipts/build-reproducibility.json`). `find-links/index.html` contains sibling-relative links and the corresponding SHA-256 fragments; `INSTALL.md` contains the two exact `pip install --find-links` lines for the `+league.2` labels.

Fresh uv-seeded environments installed both exact pins through the local HTML page on CPython 3.11.16, 3.13.15, and 3.14.0. All three `pip check`/import probes passed, distribution metadata reported `astroid 4.4.0.dev0+league.2` and `pylint 4.1.0.dev0+league.2`, the generated `pylint` launcher was RECORD-owned once, and the required Pylint package data files were present. Receipts: `receipts/install-3.11.json`, `receipts/install-3.13.json`, and `receipts/install-3.14.json`.

The seven phases (`startup`, `werkzeug`, `jinja2`, `click`, `web`, `rich`, `click-ext`) passed at all three versions through both installed entries. The pinned STOCK oracle, installed module route, and installed console route produced valid JSON2; all 42 installed-vs-stock message digests and exit bitmasks matched, both installed routes matched one another, version commands showed the local labels, and stderr was empty. The raw receipt set contains 63 process records. The independent audit reproduced every stored stdout/stderr hash and normalized digest, complete JSON2 statistics/message fields after only the established R0801 quoted-line normalization, and all exits: 19 raw outputs were equal and 23 differed only in that allowed rendering. Receipts: `receipts/fresh-venv-parity.json` and `receipts/parity-audit.json`.

The adapted prior console witness passed all 21 cases on CPython 3.14 under CPUs 44–47. Direct/PATH/symlink/python-script RECORD-owned launchers reached the guarded module exit; copied scripts, raw exec, runpy, private/public callers, source shadows, duplicate metadata, pre-existing callbacks, live threads, and 3.11/3.13 declined safely. Output-file and late-callback cases preserved their bytes under the RC2 automatic-decline contract, module/console outputs were complete and equal, and a real coverage 7.16.1 run preserved coverage data. Receipt: `receipts/console-boundary.json`.

Commands used the pinned CPython 3.14 interpreter/dependency environment, the canonical corpus and seven phases, the required JSON2 flags, `PYTHONHASHSEED=0 PYTHONNOUSERSITE=1 PYTHONUTF8=1`, and CPUs 44–47.

## Final artifact inventory

- `dist/astroid-4.4.0.dev0+league.2-py3-none-any.whl`: 318,538 bytes; SHA-256 `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75`.
- `dist/pylint-4.1.0.dev0+league.2-py3-none-any.whl`: 603,256 bytes; SHA-256 `bad25228d2362e2ff6e94b088ab3ea06a97fe055d181d3aa4c2b1b51ce03dd5c`.
- `find-links/index.html` is hash-pinned to those two sibling wheels; `INSTALL.md` contains the two exact install lines.
- `receipts/wheel-inspection.json`: ZIP/RECORD/metadata/source identity audit.
- `receipts/build-reproducibility.json`: clean-copy second build, both wheels byte-identical.
- `receipts/install-3.11.json`, `install-3.13.json`, `install-3.14.json`: fresh install probes.
- `receipts/fresh-venv-parity.json`, `receipts/parity-audit.json`: 63-process corpus evidence and independent audit.
- `receipts/console-boundary.json`: 21-case installed-console lifecycle witness.
- `receipts/console-entry-point.patch`: applied patch, SHA-256 `26dc9907860bd296a5f523361b08bf018133128df53733e9cc5c7e7068db33ab`.

## What remains untested

This gate did not run full upstream suites, CPython 3.10/3.12, Windows/macOS/PyPy, remote HTTP hosting, or performance/42-round timing confirmation. The 3.14 venv received coverage 7.16.1 only after its fresh-install receipt for the supplemental boundary witness; the required install/parity receipts were already frozen and remain valid.

## Release action

Use these exact wheels and the hash-pinned find-links page for the release handoff; retain the console metadata patch and publish the two pins in `INSTALL.md`.
