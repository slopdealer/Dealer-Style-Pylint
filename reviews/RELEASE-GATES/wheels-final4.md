# Release packaging gate — RC2 `+league.2`

## Outcome

**PASS.** The RC2 `+league.2` wheels, find-links page, fresh installations, both-entry corpus parity, console boundary witness, and byte-for-byte rebuild have all passed. No prior `+league.1` artifact is being treated as a result.

| Acceptance item | Result | Receipt |
|---|---|---|
| Rebuild Astroid and Pylint wheels from BASE as `+league.2` | PASS | `receipts/wheel-inspection.json` |
| Console entry point targets `pylint._console:_run_pylint_console` | PASS | `receipts/wheel-inspection.json`, `receipts/console-boundary.json` |
| Hash-pinned find-links page and two-line install instructions | PASS | `find-links/index.html`, `INSTALL.md` |
| Fresh CPython 3.11, 3.13, and pinned 3.14 installs | PASS | `receipts/install-3.11.json`, `receipts/install-3.13.json`, `receipts/install-3.14.json` |
| Seven-phase corpus parity at `pylint` and `python -m pylint` | PASS | `receipts/fresh-venv-parity.json`, `receipts/parity-audit.json` |
| `pylint --version` reports local labels | PASS | `receipts/fresh-venv-parity.json`, `receipts/console-boundary.json` |
| Byte-for-byte reproducible second build | PASS | `receipts/build-reproducibility.json` |

## Scope and inputs

- Scratch: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/wheels-final4`
- BASE: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/tree-final`
- Reusable packaging lane: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/packaging`
- Console patch: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC/repair/packaging-metadata/console-entry-point.patch`
- CPU affinity: `taskset -c 44-47`

Detailed receipts and reproduction commands will be added as each checkpoint completes.

## Staging checkpoint

The staging roots are complete pinned upstream projects with the RC2 package directories overlaid:

- `src/astroid/`: upstream packaging plus BASE `astroid/astroid/`; 97 Python package files.
- `src/pylint/`: upstream packaging plus BASE `pylint/pylint/`; 183 Python package files.
- Upstream-declared Pylint package data `pylint/py.typed` and `pylint/testutils/testing_pylintrc` are present.
- The staged versions are `4.4.0-dev0+league.2` and `4.1.0-dev0+league.2`.
- Pylint metadata pins `astroid==4.4.0.dev0+league.2`.
- The supplied patch is copied at [`receipts/console-entry-point.patch`](receipts/console-entry-point.patch), SHA-256 `26dc9907860bd296a5f523361b08bf018133128df53733e9cc5c7e7068db33ab`, and the staged script target is `pylint._console:_run_pylint_console`.

The staging source and copied reusable scripts compile successfully under the host Python. Old copied upstream `build/` and `*.egg-info` directories were moved under `build-work/old-staging-artifacts/` inside scratch before building so generated metadata cannot be reused accidentally.

## First wheel build

The wheel builds used `uv 0.12.17`, `SOURCE_DATE_EPOCH=1704067200`, a scratch-local `UV_CACHE_DIR`, scratch `TMPDIR`, and `taskset -c 44-47`. The initial Astroid invocation briefly resolved its output/cache relative to `src/astroid`; that wheel was moved within scratch, and the independent second build used the corrected absolute paths. Both final wheels are pure Python and passed [`receipts/wheel-inspection.json`](receipts/wheel-inspection.json): ZIP integrity, every `RECORD` hash and size, exact package Python-source identity, local versions, exact paired Astroid dependency, Pylint package data, and all four console scripts.

| Wheel | Size | SHA-256 |
|---|---:|---|
| `dist/astroid-4.4.0.dev0+league.2-py3-none-any.whl` | 318,538 bytes | `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75` |
| `dist/pylint-4.1.0.dev0+league.2-py3-none-any.whl` | 603,362 bytes | `9a6718f1dacf6b3fec59ef2638bf8b9cb9eb415c45609e25a181ef8a2c53c650` |

The generated Pylint entry-point metadata is exactly `pylint = pylint._console:_run_pylint_console`; the remaining upstream `pylint-config`, `pyreverse`, and `symilar` entries are retained.

## Find-links and install instructions

[`find-links/index.html`](find-links/index.html) was regenerated from the two wheel files. It contains sibling-relative links to `dist/`, SHA-256 fragments matching the inspection receipt, and `data-requires-python=">=3.10.0"` on both links. [`INSTALL.md`](INSTALL.md) contains the two exact `pip install --find-links` lines for the `+league.2` pins plus the local file URL used by the fresh-install runner.

## Build reproducibility

The second independent build used the same staged inputs, `uv 0.12.17`, `SOURCE_DATE_EPOCH=1704067200`, and `taskset -c 44-47`, writing to `build-work/repro-dist/`. `cmp` and SHA-256 matched both first-build wheels byte-for-byte. See [`receipts/build-reproducibility.json`](receipts/build-reproducibility.json).

## Fresh installation checkpoint

Fresh uv-seeded environments were created at `venvs/3.11`, `venvs/3.13`, and `venvs/3.14` using the reusable CPython 3.11/3.13 interpreters and the pinned CPython 3.14 interpreter. Each installed, in order, `astroid==4.4.0.dev0+league.2` and `pylint==4.1.0.dev0+league.2` through the local `find-links/index.html`; `pip check` and import probes passed. The receipts also verify that imports resolve inside the new venv, the generated `pylint` launcher appears exactly once in installed `RECORD`, both upstream-declared Pylint data files exist, and all expected entry points are present: [`receipts/install-3.11.json`](receipts/install-3.11.json), [`receipts/install-3.13.json`](receipts/install-3.13.json), and [`receipts/install-3.14.json`](receipts/install-3.14.json).

## Corpus parity checkpoint

The installed wheels were run from the corpus cwd with the required rcfile and flags through both installed routes, alongside a pinned-stock oracle, under `PYTHONHASHSEED=0`, `PYTHONNOUSERSITE=1`, `PYTHONUTF8=1`, and cores 44–46. All seven phases (`startup`, `werkzeug`, `jinja2`, `click`, `web`, `rich`, `click-ext`) passed on each of CPython 3.11, 3.13, and 3.14. The result is 63 valid JSON2 processes, 42 installed-vs-stock comparisons, empty stderr, equal normalized messages after the established R0801 source-line normalization, equal JSON2 exit bitmasks, and equal installed entry points. The complete raw-output receipt is [`receipts/fresh-venv-parity.json`](receipts/fresh-venv-parity.json).

The independent audit re-read all 126 stored stdout/stderr files and reproduced their hashes, normalized hashes, complete JSON2 statistics, every message field after only the R0801 rule, and exits. It reports 17 raw JSON2 equalities and 25 canonical-only equalities: [`receipts/parity-audit.json`](receipts/parity-audit.json).

## Console-entry boundary checkpoint

The adapted reusable installed-wheel witness passed all 21 cases on CPython 3.14/core 44. The RECORD-owned direct/PATH/symlink/Python-script forms reached the fast-exit path; copied scripts, raw exec, runpy, private/public callers, source shadows, duplicate metadata, pre-existing callbacks, live threads, coverage, and 3.11/3.13 declined as required. Console and module output files were complete and equal. RC2's strict console guard declined on an output-file closer and on the late plugin callback, preserving the late callback's buffered file; coverage saved data for 183 installed Pylint Python files. The full receipt is [`receipts/console-boundary.json`](receipts/console-boundary.json).

## Version-label confirmation

Every installed version command in the parity receipt passed for both entries on all three interpreters and showed:

```text
pylint 4.1.0-dev0+league.2
astroid 4.4.0-dev0+league.2
```

The console and module version output was identical within each interpreter.

## Reproduction

From this directory, the corrected build shape was:

```console
SCRATCH="$PWD"
cd "$SCRATCH/src/astroid"
SOURCE_DATE_EPOCH=1704067200 UV_CACHE_DIR="$SCRATCH/build-work/uv-cache" TMPDIR="$SCRATCH/build-work/tmp" taskset -c 44-47 uv build --wheel --out-dir "$SCRATCH/dist"
cd "$SCRATCH/src/pylint"
SOURCE_DATE_EPOCH=1704067200 UV_CACHE_DIR="$SCRATCH/build-work/uv-cache" TMPDIR="$SCRATCH/build-work/tmp" taskset -c 44-47 uv build --wheel --out-dir "$SCRATCH/dist"
```

Run it once from each of `src/astroid/` and `src/pylint/`, then repeat with `build-work/repro-dist/`. The installed gate is:

```console
taskset -c 44-47 python3.14 scripts/create_fresh_venvs.py --versions 3.11 3.13 3.14
taskset -c 44-47 python3.14 scripts/validate_installed_corpus.py --versions 3.11 3.13 3.14
```

The scripts record all raw output and compare normalized JSON2 plus exit bitmasks to the pinned-stock oracle.

## What remains untested

This gate does not claim full upstream suites, CPython 3.10/3.12, Windows/macOS/PyPy, remote HTTP hosting, or timings. It does not cover `--jobs=N`, persistent mode, or the wider plugin/third-corpus gates assigned elsewhere. Coverage 7.16.1 was installed only in the scratch 3.14 venv for the boundary witness and is not a wheel dependency. No upload or external publication was performed.

## Release recommendation

**The `+league.2` artifacts pass this packaging gate; after the other release gates pass, publish these exact wheel hashes and the accompanying find-links page.**
