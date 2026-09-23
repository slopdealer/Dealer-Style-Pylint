# Python 3.10–3.14 release matrix

## Outcome

S025 BASE is substantially faster than pinned STOCK on every requested CPython, but its unmodified Python 3.10 Astroid result is not releasable. The selected disposition is to retain Python 3.10 and take the supplied two-line traceback repair: it removes the sole BASE-only Astroid failure, and the repaired Astroid suite is collection-, skip-, failure-, and count-identical to STOCK on all five interpreters. Pylint differs only by two already-documented pyreverse publication fixtures on every version.

All timing below uses the **`python -m pylint` entry point**. “Whole” is the ordinary command with BASE's fast-exit hook active. “Exit off” runs the same BASE package bytes after a no-op pre-existing `atexit` callback makes the shipped guard decline; the identical toggle is applied to STOCK as a placebo. Percentages are medians of six paired per-round percentages over the summed seven phases; wins count paired rounds. Positive RSS means memory saved.

| CPython | Suite verdict | whole wall saved (`-m`) | exit-off wall saved | whole peak RSS saved | exit active | pacing active |
|---|---|---:|---:|---:|---|---|
| 3.10.21 | **BASE fails; two-line repair is STOCK-identical** | **23.9190% (6/6)** | **15.6610% (6/6)** | **-2.3937% growth (0/6)** | yes | no |
| 3.11.16 | Astroid clean; known Pylint fixtures only | **34.5298% (6/6)** | **17.6613% (6/6)** | **7.8792% (6/6)** | yes | no |
| 3.12.14 | Astroid clean; known Pylint fixtures only | **36.9627% (6/6)** | **18.4926% (6/6)** | **10.2570% (6/6)** | yes | no |
| 3.13.15 | Astroid clean; known Pylint fixtures only | **40.0502% (6/6)** | **19.7857% (6/6)** | **8.3829% (6/6)** | yes | no |
| 3.14.0 | Astroid clean; known Pylint fixtures only | **47.5979% (6/6)** | **23.2994% (6/6)** | **15.9840% (6/6)** | yes | yes |

The timing row for 3.10 is unmodified BASE, not the repaired copy. Thus it prices the named incumbent honestly but does not claim a measured release-branch number for the repair.

## Two-part wall result

These are the same `python -m pylint` measurements in absolute terms. Seconds are medians of the six seven-phase totals; the hook contribution and placebo are medians of paired differences/percentages.

| CPython | whole STOCK → BASE | exit-off STOCK → BASE | BASE fast-exit contribution | identical-STOCK toggle placebo |
|---|---:|---:|---:|---:|
| 3.10.21 | 52.6094 → 39.9699 s; **23.9190%** | 52.5512 → 44.3719 s; **15.6610%** | 4,318.5 ms; 9.7695% | +0.0766%; 3/6 |
| 3.11.16 | 55.7803 → 36.5133 s; **34.5298%** | 56.0727 → 45.9055 s; **17.6613%** | 9,392.8 ms; 20.4612% | -0.2667%; 2/6 |
| 3.12.14 | 51.7713 → 32.6986 s; **36.9627%** | 51.8443 → 42.2833 s; **18.4926%** | 9,591.5 ms; 22.7226% | -0.0336%; 3/6 |
| 3.13.15 | 48.9989 → 29.3721 s; **40.0502%** | 48.9191 → 39.2285 s; **19.7857%** | 9,856.0 ms; 25.1157% | +0.1418%; 6/6 |
| 3.14.0 | 44.7538 → 23.4794 s; **47.5979%** | 44.8103 → 34.3095 s; **23.2994%** | 10,842.4 ms; 31.6149% | -0.0973%; 1/6 |

Every whole and exit-off BASE comparison wins 6/6. The largest placebo magnitude is 0.2667% (149.2 ms), versus 4.3–10.8 seconds attributed to fast exit on the same BASE bytes. Exit-off isolates the hook, not collector pacing: the 3.14 exit-off number still includes pacing.

## Memory curve

Raw values are median workload peak MiB; percentages remain medians of paired per-round percentages and therefore need not equal a ratio of the displayed raw medians.

| CPython | whole STOCK → BASE MiB | whole paired RSS saved | exit-off STOCK → BASE MiB | exit-off paired RSS saved |
|---|---:|---:|---:|---:|
| 3.10.21 | 297.01 → 304.17 | **-2.3937% (0/6)** | 297.77 → 304.34 | **-2.2218% (0/6)** |
| 3.11.16 | 238.16 → 219.71 | **7.8792% (6/6)** | 238.31 → 219.49 | **7.9907% (6/6)** |
| 3.12.14 | 234.06 → 210.57 | **10.2570% (6/6)** | 233.76 → 210.94 | **9.7238% (6/6)** |
| 3.13.15 | 240.88 → 220.51 | **8.3829% (6/6)** | 240.85 → 220.87 | **8.3076% (6/6)** |
| 3.14.0 | 265.02 → 222.62 | **15.9840% (6/6)** | 264.78 → 221.37 | **16.4944% (6/6)** |

Python 3.10 still reverses the memory result in all six pairs (1.3788–2.5415% whole-command growth), although that is smaller than RELEASE-1's 4.6629% S022 growth. The fast-exit toggle itself changes paired RSS by only +0.0443%, -0.0862%, +0.1194%, +0.1634%, and -0.2898% from 3.10 through 3.14; it does not explain the cross-version memory curve. Per-phase raw values and all six pairs are retained in [memory-curve.json](memory-curve.json).

## Upstream suite verdicts

Each cell is passed / failed; skip and xfail counts follow in parentheses. Astroid also has 35 passed subtests in every arm. Collections, skip lists, and xfail dispositions match arm-for-arm.

| CPython | Astroid STOCK → BASE | Pylint STOCK → BASE |
|---|---|---|
| 3.10.21 | 2,097/2 → 2,096/3 (121 skip, 15 xfail) | 2,086/6 → 2,084/8 (109 skip, 5 xfail) |
| 3.11.16 | 2,104/2 = BASE (114 skip, 15 xfail) | 2,091/6 → 2,089/8 (104 skip, 5 xfail) |
| 3.12.14 | 2,132/1 = BASE (95 skip, 15 xfail) | 2,102/6 → 2,100/8 (93 skip, 5 xfail) |
| 3.13.15 | 2,137/1 = BASE (90 skip, 15 xfail) | 2,103/6 → 2,101/8 (92 skip, 5 xfail) |
| 3.14.0 | 2,138/1 = BASE (89 skip, 15 xfail) | 2,104/6 → 2,102/8 (91 skip, 5 xfail) |

Verdict for every new failure:

- `tests/test_object_model.py::ExceptionModelTest::test_valueerror_py3`, 3.10 Astroid only: **release regression**. Under full-suite import state, BASE infers `err.__traceback__` as `Uninferable`; STOCK produces an `Instance`. The minimized ordered witness is `ImportNodeTest::test_from_self_resolve` followed by this test.
- `tests/pyreverse/test_pyreverse_functional.py::test_class_diagrams[colorized]`, every Pylint version: **known publication fixture drift**, not a runtime-version regression. The established refresh is `colorized.puml` plus `colorized.mmd`.
- `tests/pyreverse/test_pyreverse_functional.py::test_class_diagrams[custom_colors]`, every Pylint version: **known publication fixture drift**, not a runtime-version regression. The established refresh is `custom_colors.puml` plus `custom_colors.dot`.

Raw suites are not globally green: the remaining failures are shared with STOCK under the required dependency set. This is a differential verdict, not a claim of zero upstream-suite failures.

## Python 3.10 decision and exact hunk

Cumulative replay of the 17 public S022 Astroid patches passes through `0010-astroid-tuple-traversal.patch`; `0011-astroid-native-path-restore.patch` is the first failing stage, and every later cumulative stage remains failing. The final cumulative copy is byte-identical to S022, binding the isolation to the carried series.

The exact hunk is [py310-native-path-restore-repair.patch](py310-native-path-restore-repair.patch) (SHA-256 `66f861e6…`) in `astroid/astroid/context.py`: replace both direct `exc/error.__traceback__ = traceback` assignments with `BaseException.with_traceback(exc/error, traceback)`. It applies to S025 BASE with zero fuzz. The ordered witness passes; repaired 3.10 Astroid becomes failure-identical to STOCK (2,097 passed / 2 shared failures), and repaired 3.10 Pylint is unchanged from BASE. Full repaired Astroid suites on 3.11–3.14 are also collection-, skip-, failure-, and count-identical to STOCK. This evidence selects repair over a `>=3.11` declaration.

## Activation

A dynamic `python -m pylint --version` finalization witness observes fast exit on BASE and normal finalization on STOCK for 3.10–3.14. A wrapped `gc.set_threshold` sees no pacing calls on 3.10–3.13. On 3.14 it sees `(100000, 10, 0)` followed by restoration to `(2000, 10, 0)`. These are observed executions of unmodified package bytes, not conclusions drawn only from guards.

## Method

The protected sources are S025 BASE and pinned STOCK. Disposable complete test trees under `trees/` overlay S025 runtime packages onto STOCK tests/configuration; post-measurement identity checking finds all 278 BASE and 277 STOCK runtime Python files unchanged. Seven named STOCK package resources supplement the disposable BASE suite tree. All generated files remain in this scratch directory.

The exact uv environments are CPython 3.10.21, 3.11.16, 3.12.14, 3.13.15, and the judge's CPython 3.14.0, with the recorded runtime/test dependency pins. `uv pip check` and observed CPU affinity pass on all five. Full Astroid and Pylint suites use `python -m pytest`; only Pylint's two primer directories are excluded, as in the upstream gate.

Timing imports the judge's seven `PHASES` and uses its corpus, rcfile, `--jobs=1 --persistent=no --score=n --reports=n --output-format=json2`, and environment. For each interpreter, a 28-process unscored four-arm parity pass precedes six scored rounds × seven phases × four arms. Phase and arm order are rotated and reversed. Runs are one process at a time on CPUs 42–47 with fresh per-condition/round caches. Every exit code and normalized JSON2 output matches that version's STOCK oracle.

The parent measures `perf_counter` wall time. Peak RSS is the maximum of exact-child `/proc/<pid>/status` `VmHWM` sampled every 5 ms and `wait4.ru_maxrss`. Per round, phase walls are summed and the maximum phase RSS is retained. An independent rebuild recomputed all total and per-phase comparisons from 840 raw scored operations, verified 140 parity operations, raw output hashes, affinities, order, non-overlap, imports, source identity, suites, activation, repair isolation, and zero-fuzz applicability; [validation.json](validation.json) is valid with no errors.

## Receipts

- Compact result: [matrix.json](matrix.json), SHA-256 `6f8fea98…`.
- Memory curve, including phase rows and every aggregate input: [memory-curve.json](memory-curve.json), SHA-256 `93857f72…`.
- Independent audit: [validation.json](validation.json), SHA-256 `16361eb9…`.
- Per-version benchmark inputs and results: `benchmarks/<version>/{config,parity,runs,round-01..06,summary}.json`, plus raw stdout/stderr beneath each run directory.
- Full-suite comparisons: `suites/<version>/{astroid,pylint}-comparison.json`; each arm directory contains command, imports, collection, per-test outcomes, JUnit, log, and summary.
- Repair proof: [repair-astroid-matrix.json](repair-astroid-matrix.json), [suites/3.10/repair-comparison.json](suites/3.10/repair-comparison.json), [regression-isolation.json](regression-isolation.json), and `regression-isolation/receipts/`.
- Activation: [activation.json](activation.json) and `activation/<version>/<arm>/`.
- Environment and byte identity: [setup-validation.json](setup-validation.json), [tree-identities.json](tree-identities.json), [environment.json](environment.json), and [requirements-pinned.txt](requirements-pinned.txt).
- Reproduction sources: [benchmark_matrix.py](benchmark_matrix.py), [run_suite.py](run_suite.py), [compare_suite.py](compare_suite.py), and [build_release_artifacts.py](build_release_artifacts.py).
- Operator summary: [POST.txt](POST.txt) (1,981 bytes, below the 2,200-character limit).
- Chronology: [STATUS.md](STATUS.md).

## What remains untested

The repair was not performance-priced, so no release-byte timing or 3.10 repaired-RSS claim is made. Repaired Pylint ran fully only on 3.10, although repaired Astroid ran fully on all five versions. Collector pacing was not independently disabled on 3.14; the 3.14 exit-off result includes it. This area timed only `python -m pylint`, not the console-script entry point where the exit hook is inactive. Six rounds satisfy this assignment but are not the plan's later 42-round confirmation treatment. Other patch releases, operating systems, PyPy, plugins/custom transforms, parallel and persistent modes, alternate configurations, and broader corpora are outside this matrix.

**Release action:** Apply the two-line `astroid/context.py` traceback repair and the four pyreverse fixture refreshes, retain Python 3.10 support, then performance-price the exact repaired release bytes before publishing.
