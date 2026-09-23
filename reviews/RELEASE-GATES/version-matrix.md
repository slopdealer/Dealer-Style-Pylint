# Python 3.10–3.14 release matrix

## Outcome

**PASS for the assigned gate.** All requested suite differentials and timing/parity arms completed. The important exception is an observed Python 3.10 peak-RSS regression: BASE grows 6.7566% at defaults and 5.5385% with both switches off. It is measured and retained, not hidden.

| Acceptance item | Status | Receipt |
|---|---|---|
| Full Astroid BASE vs STOCK differential, Python 3.10–3.14 | **PASS** — no differential failures | `suites/<version>/astroid-comparison.json` |
| Full Pylint BASE vs STOCK differential, documented pyreverse fixtures only | **PASS** — refreshed fixtures applied; no differential failures | `suites/<version>/pylint-comparison.json`, `fixtures/` |
| Six paired seven-phase default rounds per version | **PASS** — 6/6 wall wins and parity | `benchmarks/<version>/summary.json` |
| Six paired seven-phase switches-off rounds per version | **PASS** — 6/6 wall wins and parity | `benchmarks/<version>/summary.json` |
| Peak RSS and active mechanisms per version | **PASS with 3.10 RSS warning** | `matrix.json`, `activation.json` |

## Scope and method

This scratch gate measures the read-only RC2 BASE tree against pinned STOCK using the supplied CPython 3.10–3.14 environments, the judge corpus/phases, `python -m pylint`, CPUs 44–47, and the required normalization (drop quoted R0801 source lines only). Timing arms will use BASE defaults and BASE with `PYLINT_FAST_EXIT=0 PYLINT_GC_MULTIPLE=1`, with STOCK controls. Full suites will be run from disposable copies under this directory.

Setup has passed. `setup-validation.json` records valid disposable trees and environments: RC2 contributes 280 runtime files with no changed or missing files in the BASE overlay; seven STOCK-only runtime resources are retained for the test checkout. Fixture source files are under `fixtures/` and the BASE test copy contains their exact four replacements. All probes use affinity `[44,45,46,47]`.

The compact aggregate is `matrix.json`; the operator handoff is `POST.txt` (1,637 bytes).

## Mechanism activation

`activation.json` is a dynamic `python -m pylint --version` witness with a non-atexit finalization marker and a wrapped `gc.set_threshold`. At RC2 defaults, fast exit and 10× pacing are active on Python 3.14 only. Python 3.10–3.13 keep ordinary finalization and no pacing calls. With `PYLINT_FAST_EXIT=0 PYLINT_GC_MULTIPLE=1`, 3.14 also finalizes normally and records no pacing call; all switch-off witnesses passed.

## Suite differential

**PASS — differential parity.** The 20 full upstream arms completed. For every version and both suites, normalized collection, skip lists, and BASE-vs-STOCK failure sets are identical; `new_failures` and `fixed_failures` are empty in all comparison receipts. The raw suites have shared dependency/environment failures (2 Astroid failures on 3.10/3.11, 1 on 3.12–3.14; 6 Pylint failures on every version), so this is a differential pass rather than a zero-failure claim. The refreshed four pyreverse expectations were installed in BASE, and no pyreverse differential remained.

The focused RC2 Astroid regression file passed 7/7. The focused RC2 Pylint regression file was 18/22 at defaults and 21/22 with both switches off; the four default failures, plus the one remaining off-arm failure, are stale assertions that expect RC’s former `(False, 1)` defaults and ordinary finalization. Receipts are in `suites/3.14/base-release-rc-*`.

## Timing matrix

Each `benchmarks/<version>/summary.json` contains six rounds, 28 operations per round (four arms × seven phases), per-phase raw walls/RSS, parity digests, and aggregate comparisons. All 840 scored operations passed their normalized STOCK oracle:

| Python | default wall saved vs STOCK | switches-off wall saved vs STOCK | default RSS vs STOCK | switches-off RSS vs STOCK | active mechanisms |
|---|---:|---:|---:|---:|---|
| 3.10 | 12.7565% (6/6) | 12.4920% (6/6) | 6.7566% growth (0/6) | 5.5385% growth (0/6) | neither |
| 3.11 | 11.8589% (6/6) | 11.6431% (6/6) | 4.5795% saved (6/6) | 4.5617% saved (6/6) | neither |
| 3.12 | 13.0117% (6/6) | 13.0809% (6/6) | 7.2348% saved (6/6) | 7.2159% saved (6/6) | neither |
| 3.13 | 14.4195% (6/6) | 14.4952% (6/6) | 5.3287% saved (6/6) | 5.2891% saved (6/6) | neither |
| 3.14 | 45.6131% (6/6) | 13.1106% (6/6) | 5.6070% saved (6/6) | 6.1101% saved (6/6) | fast exit + 10× pacing |

The 3.14 same-BASE default-effect comparison is **37.3195% wall saved**, 15,024.4 ms median, with 0/6 RSS wins and 0.4568% RSS growth. This isolates the two release mechanisms from the underlying RC2 lint-path improvement. The STOCK default/off placebo is −0.1661% wall and −0.0657% RSS saved, within ordinary run noise.

The 3.10 default-mechanism same-BASE control is +0.1150% wall and −1.0142% RSS saved, consistent with the activation witness that both guards decline.

## Reproduction and receipts

The protected inputs were BASE `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/tree` and pinned STOCK `/opt/zkgolf/corpus/Leagues/fireworks-deepseek/pylint-v5/workspace/upstream`. Disposable `trees/stock` is a direct STOCK copy; `trees/base` is STOCK tests/configuration with BASE `astroid/astroid` and `pylint/pylint` overlaid. `verify_setup.py` records 280 RC2 runtime files with no changed or missing files and all five `uv pip check` results passing. Four published fixture files were copied from `RELEASE-RC2/fixtures/` into the BASE Pylint test checkout; their hashes are retained by the files in `fixtures/`.

Suites use the reused pinned environments, `python -m pytest`, one process per arm, `--ignore=tests/testutils/_primer --ignore=tests/primer` for Pylint, and `PYTHONHASHSEED=0 PYTHONNOUSERSITE=1 PYTHONUTF8=1`. `suites/<version>/{base,stock}-{astroid,pylint}/` contains command, imports, collection, outcomes, JUnit, logs, and summaries; `compare_suite.py` emits the normalized differential receipt. Raw nonzero suite exits are shared: Astroid’s common failures are the namespace-package protocol and no-user-warning manager tests (only the first remains on 3.12–3.14); Pylint’s six common failures are the parallel-plugin setup, two recursion-error functional cases, unbalanced tuple unpacking, and two local-directory import cases. Exact nodeids and details are in each comparison JSON.

Timing uses the judge corpus `/opt/zkgolf/corpus/pylint-stock-comparison-20260909/project/workloads/corpus/packages`, rcfile `league.pylintrc`, phases `startup, werkzeug, jinja2, click, web, rich, click-ext`, and `--jobs=1 --persistent=no --score=n --reports=n --output-format=json2`. The four arms are STOCK/BASE defaults and STOCK/BASE with `PYLINT_FAST_EXIT=0 PYLINT_GC_MULTIPLE=1`. Each version has an unscored four-arm parity pass followed by six rotated/reversed rounds, fresh condition/round caches, parent `perf_counter` wall, exact-child `/proc/PID/status` VmHWM sampled every 5 ms, and `wait4.ru_maxrss` cross-check. Only quoted R0801 source lines are dropped; all other output fields and exit codes are exact.

Primary receipts: `matrix.json`, `activation.json`, `setup-validation.json`, `tree-identities.json`, `suite-matrix.json`, `suites/<version>/*-comparison.json`, `benchmarks/<version>/{config,parity,round-01..06,runs,summary}.json`, `fixtures/*`, `requirements-pinned.txt`, `run_suite.py`, `compare_suite.py`, `benchmark_matrix.py`, and `STATUS.md`.

## What remains untested

This is six rounds, not the release plan’s later 42-round confirmation. It covers only `python -m pylint`, this Linux host/corpus, `--jobs=1`, nonpersistent mode, the supplied dependency pins, and the five listed interpreters. It does not cover the console-script entry point, plugins/custom transforms, parallel/persistent modes, alternate configurations, other operating systems, PyPy, or broader corpora. The focused RC2 Pylint regression file still has stale default assertions: 18/22 at defaults and 21/22 with both switches off; the focused Astroid file passes 7/7. These receipts are separate from the clean upstream BASE/STOCK differential.

**Release action:** accept this gate’s differential and six-round timing result, publish the measured 3.10 RSS growth and 3.14 mechanism split, and update the stale RC-default regression assertions before publication.
