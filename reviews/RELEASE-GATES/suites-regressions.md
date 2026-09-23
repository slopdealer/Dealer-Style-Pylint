# Suites and regressions release gate

## Outcome

**FAIL.** The pure upstream suite differential passes its planned shape, and all 20 semantic witness subprocesses complete under the documented RC2 contracts. The release regression gate fails: 25/29 added tests pass on BASE, while 4 Pylint tests still assert RC’s old opt-in defaults and fail against RC2’s documented fast-exit ON / GC 10× defaults.

## Acceptance results

| Acceptance item | Result | Receipt |
|---|---|---|
| Full upstream Astroid suite BASE vs STOCK, CPython 3.14 | PASS — identical normalized outcomes; one common environmental failure | `results/upstream-suites/astroid-upstream-comparison.json` |
| Full upstream Pylint suite BASE vs STOCK, CPython 3.14 | PASS — only the two documented pyreverse fixture drifts are BASE-only | `results/upstream-suites/pylint-upstream-comparison.json` |
| Failure-list / per-test differential | PASS — collection identical after root normalization; only R0801 normalization policy applies to lint parity | `results/upstream-suites/astroid-upstream-failures.diff`, `results/upstream-suites/pylint-upstream-failures.diff` |
| RC regression suite, 29 tests on BASE | FAIL — 25 passed, 4 failed (7 Astroid pass; 18/22 Pylint pass) | `results/upstream-suites/base-astroid-regressions/`, `results/upstream-suites/base-pylint-regressions/` |
| 20 semantic witnesses BASE vs STOCK | PASS UNDER DOCUMENTED CONTRACT — 40/40 subprocesses `ok=true`; 12 cases exact and 8 differences enumerated | `results/semantic/summary.json`, `results/semantic-differences.json` |

## Read-in contract

The release plan, BASE `CHANGES.md`, and the RELEASE-2 upstream-suites-semantic report were read before execution. The required runtime is CPython 3.14 with the supplied dependency layer, CPU set 56-59, and the judge flags/environment from the task brief. R0801 quoted source lines are the only parity-normalized field.

The RC regression inventory is 29 tests: 7 under Astroid and 22 under Pylint. BASE contains the same files. The staged full-suite arms will share those added test files so collection/outcome comparisons remain like-for-like; the regression paths will also be run independently on BASE.

Staging attempt note: an initial copy command used a wrong source path and stopped before copying anything; it created only empty scratch directories. The corrected command is the one whose receipts follow.

Staging proof: representative RC2 source/test SHA-256 values match the source tree after overlay; CPython 3.14 imports both packages from the scratch arms (`astroid 4.4.0-dev0`, `pylint 4.1.0-dev0`). The runner command records `taskset -c 56-59`. The staged regression count is 7 Astroid + 22 Pylint.

### Staging receipts

- `suite-work/run_suite.py` — copied upstream recipe with only CPU affinity changed to 56–59.
- `suite-work/trees/base/`, `suite-work/trees/stock/` — staged suite arms.
- `suite-work/test-tools/` — copied receipt plugin and helper.

## Full upstream suites

Execution used the copied RELEASE-2 recipe and `taskset -c 56-59`.

BASE Astroid completed: 2,145 passed, 1 failed, 89 skipped, 15 xfailed, 35 subtests passed / 2,250 collected; process exit 1. Receipt: `suite-work/results/base-astroid-full/`.

The matching STOCK Astroid arm is now running.

STOCK Astroid completed: 2,145 passed, 1 failed, 89 skipped, 15 xfailed, 35 subtests passed / 2,250 collected; process exit 1. Receipt: `suite-work/results/stock-astroid-full/`.

The supplied Astroid comparator is now producing the normalized differential.

Astroid differential: collection identical after normalization (2,250); outcome differences none; BASE-only failures none; one common failure, `tests/test_manager.py::AstroidManagerTest::test_identify_old_namespace_package_protocol`. Receipt: `suite-work/results/astroid-comparison.json`; literal lists/diff are adjacent.

The full Pylint BASE arm is now running with the recipe's `_primer` and `primer` exclusions.

BASE Pylint completed: 2,119 passed, 13 failed, 91 skipped, 5 xfailed / 2,228 collected; process exit 1. Receipt: `suite-work/results/base-pylint-full/`.

The matching STOCK Pylint arm is now running.

STOCK Pylint completed: 2,125 passed, 7 failed, 91 skipped, 5 xfailed / 2,228 collected; process exit 1. Receipt: `suite-work/results/stock-pylint-full/`.

The supplied Pylint comparator is now producing the normalized differential.

Augmented Pylint differential: normalized collection identical (2,228); six BASE-only failures, no fixed failures, and seven common failures. The six are `test_class_diagrams[colorized]`, `test_class_diagrams[custom_colors]`, and four RC regression tests whose assertions still require RC defaults (`fast_exit_preserves_plugin_finalizers_or_is_opt_in`, `gc_pacing_declines_all_concurrency_shapes`, `gc_pacing_finalizer_timing`, `tuning_switches_default_and_precedence`). The seven common failures are the known functional/self environmental controls. Receipt: `suite-work/results/pylint-comparison.json`; literal lists/diff are adjacent.

The copied runner now has an explicit `--upstream-only` mode that ignores only the added regression-test paths; this produces the pure upstream acceptance receipts separately from the augmented run.

Upstream-only BASE Astroid completed: 2,138 passed, 1 failed, 89 skipped, 15 xfailed, 35 subtests passed / 2,243 collected; exit 1. Receipt: `suite-work/results/base-astroid-upstream/`.

The matching upstream-only STOCK Astroid arm is now running.

Upstream-only STOCK Astroid completed: 2,138 passed, 1 failed, 89 skipped, 15 xfailed, 35 subtests passed / 2,243 collected; exit 1. Receipt: `suite-work/results/stock-astroid-upstream/`.

The upstream-only Astroid comparator is now running.

Upstream-only Astroid differential: collection identical (2,243), outcome differences none, BASE-only failures none; one common `pkg_resources` failure. Receipt: `suite-work/results/astroid-comparison.json` (the augmented comparison remains in the arm receipts and the overwritten literal comparator filenames are identical in result).

The upstream-only Pylint BASE arm is now running.

Upstream-only BASE Pylint completed: 2,100 passed, 10 failed, 91 skipped, 5 xfailed / 2,206 collected; exit 1. Receipt: `suite-work/results/base-pylint-upstream/`.

The matching upstream-only Pylint STOCK arm is now running.

Upstream-only STOCK Pylint completed: 2,102 passed, 8 failed, 91 skipped, 5 xfailed / 2,206 collected; exit 1. Receipt: `suite-work/results/stock-pylint-upstream/`.

The upstream-only Pylint comparator is now running.

Upstream-only Pylint differential: normalized collection identical (2,206); exactly two BASE-only failures, both documented pyreverse fixture drifts (`test_class_diagrams[colorized]`, `test_class_diagrams[custom_colors]`); no fixed failures; eight common environmental/harness failures. Receipt: `suite-work/results/pylint-comparison.json`; current comparator output is the upstream-only run.

The independent BASE regression gate is now running, starting with the 7 Astroid tests.

BASE Astroid regressions: 7 passed / 7 collected, exit 0. Receipt: `suite-work/results/base-astroid-regressions/`.

The 22-test BASE Pylint regression arm is now running.

BASE Pylint regressions: 18 passed, 4 failed / 22 collected, exit 1. The failures are exact RC-default assumptions: `test_gc_pacing_declines_all_concurrency_shapes` observed `(20000, 10, 0)` vs expected `(2000, 10, 0)`; `test_gc_pacing_finalizer_timing` and `test_tuning_switches_default_and_precedence` expected `_runtime_options([]) == (False, 1)` but observed `(True, 10)`; `test_fast_exit_preserves_plugin_finalizers_or_is_opt_in` observed no finalizer event under default fast exit. Receipts: `suite-work/results/base-pylint-regressions/`, including `outcomes.jsonl`, `pytest.log`, and `junit.xml`.

The 20 semantic witnesses are now running from the copied RELEASE-2 `probe.py`/`run_witnesses.py` pattern.

Semantic execution completed: 40/40 subprocesses returned 0 with `ok=true`. Eight cases contain field differences; all are enumerated below and in `semantic/differences.json`. The other 12 cases are field-identical.

### Semantic witness differential

The following are every differing result field (STOCK → BASE), with the contract interpretation from BASE `CHANGES.md` and its inherited RC contract table:

| Case / fields | STOCK → BASE | Contract interpretation |
|---|---|---|
| `mro_mutation.cache_present` | `false → true` | Allowed introspection-only difference: BASE documents `_mro_context_free` in the instance dictionary; all MRO answer fields agree. |
| `mro_chain.chain_cut_counter_before`, `chain_cut_counter_after`, `chain_guard_exercised` | `null, null, null → 0, 4, true` | Allowed introspection-only difference: BASE documents private `_MRO_CHAIN_CUTS` movement; returned MRO rows agree. |
| `pathrestore_headroom[60].exact`, `[80].exact`, `[100].exact` | `50, 70, 90 → 51, 71, 91` | Expected sound fast-path implementation difference: the prior review explicitly records one extra exact-context recursion frame; subclass fallback is identical. |
| `modutils_listing.after_create`, `after_direct_cache_clear` | `true, true → false, false` | Stated filesystem-epoch contract: direct `cache_clear()` does not invalidate the companion rejection cache; manager clear restores `true`. |
| `sibling_init.after_create` | `true → false` | Stated module-path/manager-filesystem-epoch contract; `actual_after` is `true` after manager clear. |
| `collector_threads.single_seen`, `raw_thread_seen` | `[2000,10,0] → [20000,10,0]` | Release default is documented collector pacing 10×; raw `_thread` visibility and process-global state are explicitly documented. `default`, restoration, and after-state agree. |
| `lifecycle.python_m_pylint.finalizer_events` | `["finalized"] → []` | Explicit fast-exit contract: cyclic plugin garbage with `__del__` is not finalized when the fast path is taken; public `run_pylint` still finalizes. |
| `lifecycle.outputs.module_output.file_bytes`, `console_function_output.file_bytes` | `960 → 958` for each | Harness path-length artifact: output JSON fields are identical after replacing `stock`/`base` temp roots; `rc` and `file_matches_stdout` agree. |

All other semantic fields—including MRO answers, exception-instance answer, rare-node diagnostics, bidi/unicode results, annotation memo results, wrapper counts, fixme messages, output status, raw-exec status, and console-function finalizer—match exactly. The machine receipts retain the unnormalized path-valued output files.

Machine-readable field/value table: `semantic/differences.json`.

Both augmented (full suite plus the 29 staged regression files) and pure upstream comparator artifacts are preserved under `suite-work/results/` with `*-augmented-*` and `*-upstream-*` names; standard `astroid-comparison.json` and `pylint-comparison.json` are restored to the pure upstream comparison.

## Receipts

- `results/upstream-suites/` — pure and augmented suite arms, commands, collections, outcomes, JUnit, logs, failure lists, and comparisons.
- `results/semantic/` — 40 individual witness receipts and the machine summary.
- `results/semantic-differences.json` — every differing semantic result field and contract classification.
- `summary.json` — gate-level machine summary.

Final integrity checks passed: all required JSON artifacts parse; `summary.json` asserts the four regression failures and 40/40 semantic subprocesses; `POST.txt` is 1,440 characters (under the 2,200-character limit); all key receipt paths exist.
