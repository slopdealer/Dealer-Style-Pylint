# Python 3.10–3.14 V3 release matrix

## Outcome

All acceptance items PASS.

| Acceptance item | Verdict | Receipts |
|---|---|---|
| Full Astroid suite, BASE vs STOCK, Python 3.10–3.14 | **PASS**; no BASE-only failure, skip, or normalized collection difference | [suite-matrix.json](suite-matrix.json), [suites/](suites/) |
| Full Pylint suite, BASE vs STOCK, Python 3.10–3.14 | **PASS**; no BASE-only failure, skip, or normalized collection difference; refreshed pyreverse fixtures produce no differential | [suite-matrix.json](suite-matrix.json), [suites/](suites/) |
| Six paired seven-phase default timing rounds per version | **PASS**; all 30 BASE-vs-STOCK time comparisons win 6/6 | [benchmarks/](benchmarks/) |
| Six paired seven-phase timing rounds with both switches off | **PASS**; all 30 BASE-vs-STOCK time comparisons win 6/6 | [benchmarks/](benchmarks/) |
| JSON2 parity, peak RSS collection, and CPU pinning | **PASS**; independent audit has zero errors | [validation.json](validation.json), [matrix.json](matrix.json) |
| Release-default mechanism activation | **PASS**; fast exit is active on 3.11–3.14, pacing on 3.14 only | [activation.json](activation.json) |

The assembled result is [matrix.json](matrix.json) (`status: PASS`). BASE was the V3 release tree overlaid onto a scratch copy of the pinned STOCK test/configuration tree; source trees were not modified.

## Timing and memory

Percentages are medians of six paired per-round percentages. `STOCK → BASE` shows the corresponding median total wall time or peak RSS; `6/6` is the paired win count. RSS is peak exact-child `VmHWM` cross-checked with `wait4.ru_maxrss`.

| CPython | Active defaults | Whole wall, saved | Whole peak RSS, saved | Switches-off wall, saved | Switches-off peak RSS, saved |
|---|---|---:|---:|---:|---:|
| 3.10.21 | none | 52.337 → 41.626 s; **20.5450% (6/6)** | 297.12 → 246.97 MiB; **17.3135% (6/6)** | 52.392 → 41.639 s; **20.4748% (6/6)** | 297.62 → 246.79 MiB; **17.1446% (6/6)** |
| 3.11.16 | fast exit | 55.889 → 34.399 s; **38.4754% (6/6)** | 238.40 → 189.94 MiB; **20.4569% (6/6)** | 55.734 → 40.685 s; **26.9825% (6/6)** | 238.30 → 189.52 MiB; **20.5519% (6/6)** |
| 3.12.14 | fast exit | 51.920 → 30.475 s; **41.2833% (6/6)** | 233.95 → 183.08 MiB; **21.7420% (6/6)** | 51.962 → 36.912 s; **29.0591% (6/6)** | 233.78 → 183.75 MiB; **21.4483% (6/6)** |
| 3.13.15 | fast exit | 48.862 → 26.817 s; **45.1261% (6/6)** | 240.77 → 191.06 MiB; **20.5436% (6/6)** | 48.882 → 33.893 s; **30.6620% (6/6)** | 240.76 → 191.30 MiB; **20.4851% (6/6)** |
| 3.14.0 | fast exit + 10× pacing | 44.799 → 23.314 s; **47.9687% (6/6)** | 265.36 → 215.23 MiB; **18.7070% (6/6)** | 44.795 → 32.400 s; **27.6450% (6/6)** | 264.85 → 214.74 MiB; **18.8694% (6/6)** |

The switches-off arm sets exactly `PYLINT_FAST_EXIT=0 PYLINT_GC_MULTIPLE=1` for both trees. On 3.14, the default-versus-switches-off difference includes both fast exit and collector pacing; the requested BASE-vs-STOCK switches-off comparison remains isolated from release defaults.

## Suite receipts

| CPython | Astroid | Pylint | Per-version receipts |
|---|---|---|---|
| 3.10.21 | PASS; 2 shared failures | PASS; 6 shared failures | [suites/3.10](suites/3.10) |
| 3.11.16 | PASS; 2 shared failures | PASS; 6 shared failures | [suites/3.11](suites/3.11) |
| 3.12.14 | PASS; 1 shared failure | PASS; 6 shared failures | [suites/3.12](suites/3.12) |
| 3.13.15 | PASS; 1 shared failure | PASS; 6 shared failures | [suites/3.13](suites/3.13) |
| 3.14.0 | PASS; 1 shared failure | PASS; 6 shared failures | [suites/3.14](suites/3.14) |

The pytest failures below are present in both BASE and STOCK and therefore do not fail the differential gate. The comparison receipts preserve their full traceback details.

Astroid shared failures:

- `tests/test_manager.py::AstroidManagerTest::test_identify_old_namespace_package_protocol` — all five versions.
- `tests/test_manager.py::IsolatedAstroidManagerTest::test_no_user_warning` — 3.10 and 3.11; skipped by the upstream version guard from 3.12 onward.

Pylint shared failures on all five versions:

- `tests/test_check_parallel.py::TestCheckParallelFramework::test_worker_initialize_reregisters_custom_plugins`
- `tests/test_functional.py::test_functional[recursion_error_3152]`
- `tests/test_functional.py::test_functional[recursion_error_3159]`
- `tests/test_functional.py::test_functional[unbalanced_tuple_unpacking]`
- `tests/test_self.py::TestRunTC::test_do_not_import_files_from_local_directory[args0]`
- `tests/test_self.py::TestRunTC::test_do_not_import_files_from_local_directory[args1]`

Every comparison has `new_failures: []`, empty BASE-only collected/skipped sets, and `collection_identical_after_root_normalization: true`. Raw Pylint collection paths differ only in scratch-root prefixes. The refreshed RC2 pyreverse fixtures are included in the BASE scratch tree and introduce no differential failure.

## Method and receipts

- Trees: BASE `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/tree-v3`; STOCK `/opt/zkgolf/corpus/Leagues/fireworks-deepseek/pylint-v5/workspace/upstream`.
- Command: `python -m pylint`, with the judge corpus, rcfile, flags, environment, and R0801-only quoted-source-line normalization from the brief.
- Each version: 6 paired rounds × 7 phases, four conditions (`stock-whole`, `base-whole`, `stock-switches-off`, `base-switches-off`), 168 scored phase runs plus 28 unscored four-condition parity operations.
- CPU affinity: 44–47 only. The [validation.json](validation.json) audit confirms every scored and parity operation used that affinity, matched its normalized JSON2 oracle digest, completed without timeout, and recorded process samples.
- Construction and interpreter identity: [setup-validation.json](setup-validation.json), [tree-identities.json](tree-identities.json), [environment.json](environment.json).
- Full per-operation commands, stdout/stderr hashes, phase receipts, medians, and raw comparison pairs are under [benchmarks/](benchmarks/) and [suites/](suites/).

