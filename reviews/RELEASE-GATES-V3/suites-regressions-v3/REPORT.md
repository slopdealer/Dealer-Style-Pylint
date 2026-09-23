# Suites and regressions release gate — V3

## Outcome

**PASS — the V3 mechanical gate passes with the two documented pyreverse fixture drifts.** Astroid is identical to STOCK; pylint has no undocumented BASE-only upstream failure; all 30 focused regressions pass on corrected scratch BASE bytes; all 20 semantic witnesses complete with only stated-contract or receipt-path differences.

| Acceptance item | Result | Receipt |
|---|---|---|
| Full upstream astroid suite: BASE vs STOCK on CPython 3.14 | **PASS** — identical normalized collections/outcomes; one common `pkg_resources` failure | [`results/suites/astroid-comparison.json`](results/suites/astroid-comparison.json), [`results/suites/astroid-failures.diff`](results/suites/astroid-failures.diff) |
| Full upstream pylint suite: BASE vs STOCK on CPython 3.14 | **PASS with documented fixture drift** — only the two planned pyreverse fixture failures are BASE-only; seven common upstream failures; three focused-test controls are not upstream verdicts | [`results/suites/pylint-comparison.json`](results/suites/pylint-comparison.json), [`results/suites/pylint-failures.diff`](results/suites/pylint-failures.diff) |
| Failure-list differential has no undocumented BASE-only failures | **PASS** — upstream-only list is exactly `colorized` and `custom_colors` pyreverse fixtures named in RELEASE-2 and the plan | [`results/suites/pylint-upstream-comparison.json`](results/suites/pylint-upstream-comparison.json), [`results/suites/pylint-upstream-failures.diff`](results/suites/pylint-upstream-failures.diff) |
| RC regression tests (29) plus all added BASE tests | **PASS** — 7 astroid + 23 pylint = 30 focused tests; all pass on corrected scratch BASE bytes | [`results/regressions/base-scratch-astroid.log`](results/regressions/base-scratch-astroid.log), [`results/regressions/base-scratch-pylint.log`](results/regressions/base-scratch-pylint.log), [`results/regressions/COMMANDS.txt`](results/regressions/COMMANDS.txt) |
| 20 semantic witnesses: BASE vs STOCK, every field reported | **PASS** — 40/40 subprocesses rc=0/ok; 13 documented contract differences, 2 temporary-path receipt artifacts, 0 unclassified | [`results/semantic/comparison.json`](results/semantic/comparison.json), [`results/semantic/field-differences.txt`](results/semantic/field-differences.txt), [`results/semantic/summary.json`](results/semantic/summary.json) |

### Receipts and counts

- BASE and STOCK astroid each collected 2,250: `2,145 passed, 1 failed, 89 skipped, 15 xfailed, 35 subtests passed`. The one common failure is `tests/test_manager.py::AstroidManagerTest::test_identify_old_namespace_package_protocol` (`pkg_resources` is absent from the isolated dependency layer).
- BASE pylint collected 2,229: `2,124 passed, 9 failed, 91 skipped, 5 xfailed`; STOCK collected 2,229: `2,123 passed, 10 failed, 91 skipped, 5 xfailed`. The full-arm receipts are under [`results/suites/base-v3-pylint-full/`](results/suites/base-v3-pylint-full/) and [`results/suites/stock-v3-pylint-full/`](results/suites/stock-v3-pylint-full/). The three STOCK-only failures are the release-default control tests; filtering those controls leaves seven common STOCK failures and the two documented BASE-only pyreverse fixture failures.

The exact BASE-only upstream failures are:

- `tests/pyreverse/test_pyreverse_functional.py::test_class_diagrams[colorized]`
- `tests/pyreverse/test_pyreverse_functional.py::test_class_diagrams[custom_colors]`

They reproduce with the full-suite command recorded in each `results/suites/*/command.json`; the literal normalized lists and diff are in `results/suites/pylint-upstream-failures.diff`.

Focused regression execution: corrected scratch BASE bytes passed 7/7 astroid and 23/23 pylint. The direct package-only BASE attempt passed 22/23 only because the package-only tree omits the upstream functional fixture; that transparent diagnostic remains at [`results/regressions/pylint.log`](results/regressions/pylint.log). The accepted run uses the prior recipe's restored test resources with byte-identical BASE package files. Exact commands are in [`results/regressions/COMMANDS.txt`](results/regressions/COMMANDS.txt).

Semantic result detail: all fields match except the following, listed with every differing field:

| Witness field | STOCK → BASE | Classification |
|---|---|---|
| `mro_mutation.result.cache_present` | `false → true` | RC2 MRO memo introspection contract |
| `mro_chain.result.chain_cut_counter_before`, `.after`, `.chain_guard_exercised` | `null → 0`, `null → 4`, `null → true` | RC2 private chain-cut counter introspection |
| `pathrestore_headroom.result.60/80/100.exact` | `50/70/90 → 51/71/91` | RC one-way path-restore headroom widening |
| `modutils_listing.result.after_create`, `.after_direct_cache_clear` | `true/true → false/false` | RC manager filesystem-epoch contract |
| `sibling_init.result.after_create` | `true → false` | RC manager filesystem-epoch contract |
| `collector_threads.result.single_seen[0]`, `.raw_thread_seen[0]` | `2000/2000 → 20000/20000` | RC2 10x process-global pacing contract |
| `lifecycle.result.python_m_pylint.finalizer_events` | `["finalized"] → []` | RC2 owned-module fast-exit contract |
| `lifecycle.result.outputs.module_output.file_bytes`, `.console_function_output.file_bytes` | `963/963 → 961/961` | receipt-only temporary-root path-length difference; both `file_matches_stdout=true` |

No other field differs. The complete field-by-field values and contract text are in [`results/semantic/field-differences.txt`](results/semantic/field-differences.txt) and [`results/semantic/comparison.json`](results/semantic/comparison.json).

### Reproduction

The suite runner and comparator are copied under `suite-work/`; their `command.json` receipts record CPython 3.14, imports, environment, and affinity `[56,57,58,59]`. Re-run the four arms with `taskset -c 56-59 .../python3.14 run_suite.py {base,stock} {astroid,pylint}` and compare with `compare_suites.py`. Re-run semantic witnesses with `taskset -c 56-59 .../python3.14 -B semantic/run_witnesses.py`, then `semantic/compare_witnesses.py`.

## Scope and contracts read

- Release acceptance: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/RELEASE-PLAN.md`
- V3 mechanisms: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/CHANGES-V3.md`
- RC2 contracts/defaults: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/CHANGES.md`
- RC contracts: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC/repair/CHANGES.md`
- Prior suite/witness recipe and baseline: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/upstream-suites-semantic/REPORT.md`

The release bytes and all source trees remain read-only. This report and later receipts are written only in this gate directory.

## Method setup

The reusable RELEASE-2 suite harness and RELEASE-2 semantic probe are being run from scratch copies under this directory. The copied suite runner is unchanged except for its inner affinity from `50-51` to the assigned `56-59`; child processes inherit that affinity. The disposable suite trees start from the prior harness's upstream tests/resources, then receive BASE's package source and BASE's 29 focused regression-test files in both arms so collection and outcome comparison include the same focused tests. The focused BASE-only execution is recorded separately.

Setup receipt: [`results/setup-validation.txt`](results/setup-validation.txt). The scratch BASE package has 289 files including seven harness-restored package resources; all 282 BASE source files compare byte-for-byte. The scratch STOCK package has 284 files and all compare byte-for-byte to STOCK after excluding source-tree bytecode. No source tree was written.

This gate covers the requested CPython 3.14 lane only. It does not claim the separate packaging, multi-version, seven-phase timing, or wheel gates.

Deliverable checksums: [`results/SHA256SUMS.txt`](results/SHA256SUMS.txt).
