# Wheels final2 release gate

## Outcome

**PASS — all requested packaging-gate acceptance items passed.** No upload or change to BASE/S025/STOCK was made.

| Acceptance item | Result | Receipt |
|---|---|---|
| Rebuild Astroid and Pylint from RC2 with `+league.2` labels | PASS | [`receipts/wheel-inspection.json`](receipts/wheel-inspection.json) |
| Apply the supplied console metadata target `pylint._console:_run_pylint_console` | PASS | [`receipts/console-entry-point.patch`](receipts/console-entry-point.patch), [`receipts/wheel-inspection.json`](receipts/wheel-inspection.json) |
| Structural wheel/RECORD/source/package-data checks | PASS | [`receipts/wheel-inspection.json`](receipts/wheel-inspection.json) |
| Hash-pinned find-links page and two install lines | PASS | [`find-links/index.html`](find-links/index.html), [`INSTALL.md`](INSTALL.md) |
| Fresh installs on CPython 3.11, 3.13, and pinned 3.14 | PASS | [`receipts/install-3.11.json`](receipts/install-3.11.json), [`receipts/install-3.13.json`](receipts/install-3.13.json), [`receipts/install-3.14.json`](receipts/install-3.14.json) |
| Seven corpus phases through both installed entries, normalized JSON2 and exits vs stock | PASS, 63 processes / 42 comparisons | [`receipts/fresh-venv-parity.json`](receipts/fresh-venv-parity.json), [`receipts/parity-audit.json`](receipts/parity-audit.json) |
| `pylint --version` and `python -m pylint --version` show local labels | PASS on 3.11/3.13/3.14 | [`receipts/fresh-venv-parity.json`](receipts/fresh-venv-parity.json) |
| Two-build reproducibility | PASS, byte-identical wheels | [`receipts/build-reproducibility.json`](receipts/build-reproducibility.json) |
| Exact installed console ownership/decline witness | PASS, 21 cases | [`receipts/console-boundary.json`](receipts/console-boundary.json) |

## Scope and contract

- BASE: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/tree-final`
- Scratch: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/wheels-final2`
- Prior recipe: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/packaging`
- Required gate: rebuild both wheels, patch the console entry point, regenerate find-links, fresh-install on CPython 3.11/3.13/3.14, run all seven phases through both entries, compare normalized JSON2 and exits to stock, verify version labels, and build twice.

## Receipts

Receipts are listed inline below; `STATUS.md` is the chronological checkpoint log.

The prior scripts will be reused with only mechanical final-byte adaptations: `+league.2` labels, the RC2 paired Astroid requirement, and the supplied console-entry metadata patch. Validation will retain the prior seven-phase normalization rule (drop only quoted R0801 source lines) and use taskset CPUs 44–47.

## Staged inputs

The scratch staging projects start from the pinned upstream packaging trees. RC2 package bytes were overlaid into `src/astroid/astroid/` and `src/pylint/pylint/`; upstream `pylint/py.typed` and `pylint/testutils/testing_pylintrc` were restored because RC2 is a package-only tree. The supplied patch is preserved at [`receipts/console-entry-point.patch`](receipts/console-entry-point.patch) and applied cleanly to staged Pylint metadata. Source labels are `astroid 4.4.0-dev0+league.2` and `pylint 4.1.0-dev0+league.2`; the Pylint wheel requires the exact paired Astroid local version.

The reused validators were mechanically updated for the new labels, exact entry-point value, RELEASE-2 CPython 3.11/3.13 base interpreters, pinned 3.14, and the assigned `taskset -c 44-47` CPU set. The console-boundary witness was aligned with RC2’s strict `_console` guard: late callbacks and output closers must force ordinary finalization rather than the fast exit.

## Build

The first build completed with uv 0.12.17, setuptools build isolation, `SOURCE_DATE_EPOCH=1704067200`, and `taskset -c 44-47`. The produced wheels are:

- `dist/astroid-4.4.0.dev0+league.2-py3-none-any.whl`: 318,538 bytes, SHA-256 `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75`.
- `dist/pylint-4.1.0.dev0+league.2-py3-none-any.whl`: 602,745 bytes, SHA-256 `a06e3b5964d04c40a5ae2d6253fc50a037e71d2df1e7ee8d259a6cb5f09277d3`.

Structural inspection PASS is recorded in [`receipts/wheel-inspection.json`](receipts/wheel-inspection.json). It validates 103 Astroid members and 192 Pylint members, ZIP integrity, every `RECORD` hash/size, `py3-none-any`/purelib tags, exact `+league.2` versions and paired dependency, exact source Python identity, the four Pylint console scripts, and `py.typed`/`testing_pylintrc`.

The generated [`find-links/index.html`](find-links/index.html) has sibling-relative links to both wheels, each with its actual SHA-256 fragment and `data-requires-python="&gt;=3.10.0"`. [`INSTALL.md`](INSTALL.md) contains the two exact pinned install commands and the local file URL used by the fresh-install receipt.

## Fresh installs

Fresh-install PASS receipts are [`receipts/install-3.11.json`](receipts/install-3.11.json), [`receipts/install-3.13.json`](receipts/install-3.13.json), and [`receipts/install-3.14.json`](receipts/install-3.14.json). Each environment was created by uv from the requested interpreter, installed Astroid then Pylint through the local `find-links/index.html`, passed `pip check`, imported the wheel locations from the new venv, exposed the canonical `+league.2` metadata and runtime labels, retained both Pylint package-data files, and recorded exactly one generated `pylint` launcher. All three metadata probes report `pylint._console:_run_pylint_console` as the `pylint` entry target.

## Corpus parity

[`receipts/fresh-venv-parity.json`](receipts/fresh-venv-parity.json) is PASS for all seven canonical phases (`startup`, `werkzeug`, `jinja2`, `click`, `web`, `rich`, `click-ext`) at all three installed versions. The runner generated a fresh stock oracle per version and ran each phase through both `python -m pylint` and the installed `pylint` script under `taskset -c 44-47`, with the required rcfile, flags, environment, and pinned R0801 normalization. All 63 processes emitted valid JSON2 with empty stderr; all 42 installed-vs-stock message-set and exit-code comparisons passed; both installed entries matched each other on every phase. `pylint --version` and `python -m pylint --version` agree and show `4.1.0-dev0+league.2` / `4.4.0-dev0+league.2` on 3.11, 3.13, and 3.14.

The independent reader [`receipts/parity-audit.json`](receipts/parity-audit.json) reproduced all stored raw-output and normalized-output hashes, JSON2 statistics, complete message fields after only the established R0801 rule, exits, and empty stderr. It counts 18 raw JSON documents byte-identical to stock and 24 that differ only in the accepted nondeterministic representation.

## Reproducibility

The second build used the same staged inputs, uv 0.12.17, setuptools isolation, `SOURCE_DATE_EPOCH=1704067200`, and taskset 44–47. [`receipts/build-reproducibility.json`](receipts/build-reproducibility.json) records PASS: both wheels are byte-identical to the first build, with unchanged byte sizes and SHA-256 digests.

For the supplemental lifecycle witness only, coverage 7.16.1 was installed after the 3.14 fresh-install receipt was frozen. This does not alter the required fresh-install evidence; it supplies the coverage-owned callback needed by the boundary matrix.

## Console boundary witness

[`receipts/console-boundary.json`](receipts/console-boundary.json) is PASS for 21 cases on the exact installed Pylint wheel (`a06e3b…`). The generated launcher reaches the RC2 fast-exit boundary for direct, PATH, symlink, and `python SCRIPT` forms; copied scripts, raw `exec`, `runpy`, private/public callers, source shadows, duplicate metadata, pre-existing callbacks, live threads, coverage, and CPython 3.11/3.13 decline safely. Console and module output files are complete and equal. RC2’s strict console guard declines when an output closer or late plugin callback is present, and the late callback’s buffered file is preserved. Coverage measured 183 installed Pylint Python files.

The final consistency pass regenerated the index and reran the structural wheel inspection and independent parity audit. The two `find-links` SHA-256 fragments equal the current `dist/` hashes, and the final receipts all report `pass`.

## What remains outside this gate

This mechanical gate does not claim full upstream suites, CPython 3.10/3.12, Windows/macOS/PyPy, remote hosting, or timing/42-round performance numbers. Those are separate release-plan gates. The supplemental coverage install belongs only to the console witness; the required fresh-install receipts were frozen before it.

## Release recommendation

The exact `dist/` wheels are mechanically ready for the packaging handoff. Use only the recorded hashes and keep the supplied `INSTALL.md` pins and `find-links/index.html` together.
