# Full upstream suites and post-S022 semantic review

## Outcome

**Release gate: BASE S025 is not safe to publish unchanged as a drop-in default.** The CPython 3.14 upstream-suite differential meets the planned acceptance shape, but the maintainer review found ten unsound post-S022 mechanisms. Paired STOCK/BASE probes reproduce stale inference, lost diagnostics, public node-behaviour changes, global-GC exposure, and process-lifecycle takeover.

| CPython 3.14 full suite | STOCK | BASE | Differential verdict |
|---|---:|---:|---|
| astroid | 2,138 passed, 1 failed, 89 skipped, 15 xfailed, 35 subtests passed / 2,243 collected | identical | No BASE-only outcome. The shared failure lacks `pkg_resources` in the isolated dependency layer. |
| pylint | 2,102 passed, 8 failed, 91 skipped, 5 xfailed / 2,206 collected | 2,100 passed, 10 failed, 91 skipped, 5 xfailed / 2,206 collected | Exactly two BASE-only failures, both inherited pyreverse expectation drift; no BASE-only skip or fixed failure. |

The exact post-S022 inventory contains **90/90 hunks assigned once** across 32 mechanism rows: 11 sound, 11 sound only under a stated contract, and 10 unsound. Counted by source hunk, the split is 23/30/37. S023 contributes 44 hunks, S024 22, S025 24, and S026 no promoted byte. The full table—necessary condition, all identified divergence inputs, verdict, and paired test—is `semantic/HUNK-REVIEW.md`; its machine-checked form is `semantic/hunk-review.json`.

All **20 focused cases × two trees = 40 subprocesses** completed successfully as probes on CPUs 50–51. Twelve mechanism families produced a BASE-only observable difference under an identified extension or embedding input:

| Family | Paired observation | Maintainer verdict |
|---|---|---|
| Context-free MRO and exception-instance memos | After a public `bases` write, STOCK and a fresh context use the new base; BASE serves the old MRO. With the MRO memo separately removed, STOCK changes `Instance` to `ExceptionInstance` while BASE retains `Instance`. | unsound |
| Rare-node summaries and early-outs | A documented None-returning in-place transform and a replacement `Global` subclass both retain STOCK's `used-prior-global-declaration`; BASE loses it. | unsound |
| Bidi plan | STOCK sees a marker appended between lines and treats an empty marker list as a no-op; BASE misses the append and raises `IndexError` on the empty list. | sound only if marker lists are stable and nonempty during a scan |
| Directory-listing rejection cache | A newly created, previously unqueried file is visible to STOCK; BASE remains false even after the direct `cached_os_path_isfile.cache_clear()`, then recovers after manager clear. | sound only for a static filesystem/manager epoch |
| Sibling `__init__.py` memo | After creating `__init__.py`, STOCK reads true and BASE retains false. | sound only for stable module paths/filesystem state |
| Collector pacing | A direct `_thread` observes STOCK's generation-0 threshold 2,000 and BASE's process-global 100,000; BASE restores 2,000 afterward. | unsound as a default public-API behaviour |
| Module exit hook | `python -m pylint` runs a cyclic plugin finalizer on STOCK but skips it on BASE. A raw-`exec` owner exits 7 on STOCK and is taken over as 32 by BASE. Direct public `run_pylint()` finalizes on both. | unsound without explicit process ownership and opt-in |
| Format wrapper reuse | A checker subclass retaining wrappers sees three distinct STOCK objects and one reused BASE object. | sound only for the exact non-observing checker contract |
| Encoding early-out | A module stream observer is opened once by STOCK and zero times by BASE. | sound only for an exact checker and ordinary immutable stream |
| Fixme option hoist | A subclass whose virtual `add_message` changes config receives two STOCK messages and one BASE message. | unsound |
| Line/block-start descriptors | STOCK materializes cached-property keys, permits deletion, and retains a value after backing mutation; BASE does none of those. Explicit assignment still agrees. | unsound for drop-in public node behaviour |
| Annotation-name memo | A plugin callback spoofing `__module__='astroid.brain.*'` changes closure output from `First` to `Second`; STOCK reparses, while BASE serves stale `First`. | unsound; retained S025 does not have exact-callback provenance |

Important positive results also held on both trees: the MRO chain guard was exercised on a cycle and preserved results; `_PathRestore` gained one recursion frame only on its exact fast path; delayed `AssignAttr` order remained columns `[2, 21]` with inferred values `[2, 1]`; the Compare guard honored an explicit inference tip; standard Unicode/CRLF/lone-CR/64-KiB-boundary cases matched; and the indexed trailing-comma scan had zero differences across 109 focused tokens.

These plugin cases are not dismissible as unsupported monkeypatches. Astroid's own extension documentation says transforms may modify and return the same node or return a completely new node, and documents manager-registered inference tips ([Astroid extension contract](https://pylint.readthedocs.io/projects/astroid/en/v2.11.7/extending.html)). Pylint documents loadable transform plugins and custom checkers ([transform plugins](https://pylint.readthedocs.io/en/stable/development_guide/how_tos/transform_plugins.html), [custom checkers](https://pylint.readthedocs.io/en/stable/development_guide/how_tos/custom_checkers.html)). Python documents that `cached_property` writes an ordinary instance attribute and can be cleared by deletion, making the descriptor differences observable API behaviour ([`functools.cached_property`](https://docs.python.org/3/library/functools.html#functools.cached_property)). Python also distinguishes interceptable `sys.exit`, which honors `finally`, from `os._exit`, which skips cleanup handlers and buffered-stream flushing and is normally reserved for a post-`fork` child ([`sys.exit`](https://docs.python.org/3/library/sys.html#sys.exit), [`os._exit`](https://docs.python.org/3/library/os.html#os._exit)); that is why the exit result is a semantic blocker, not bookkeeping.

## New-failure verdicts

| BASE-only Pylint failure | Verdict |
|---|---|
| `tests/pyreverse/test_pyreverse_functional.py::test_class_diagrams[colorized]` | Not a runtime regression. The snapshot omits the intended S022 `StdlibChecker.check_deprecated_attribute` and `_DeprecatedAttributeSet` additions. Refresh `colorized.puml` and `colorized.mmd` with the already reviewed RELEASE-1 patch. |
| `tests/pyreverse/test_pyreverse_functional.py::test_class_diagrams[custom_colors]` | The same source/snapshot mismatch under the custom palette. Refresh `custom_colors.puml` and `custom_colors.dot`. |

The common Astroid failure is `tests/test_manager.py::AstroidManagerTest::test_identify_old_namespace_package_protocol`; both traces end in `ModuleNotFoundError: No module named 'pkg_resources'`.

The eight common Pylint failures are controls, not BASE regressions:

- `tests/test_check_parallel.py::TestCheckParallelFramework::test_worker_initialize_reregisters_custom_plugins`
- `tests/test_functional.py::test_functional[missing_timeout]`
- `tests/test_functional.py::test_functional[recursion_error_3152]`
- `tests/test_functional.py::test_functional[recursion_error_3159]`
- `tests/test_functional.py::test_functional[unbalanced_tuple_unpacking]`
- `tests/test_functional.py::test_functional[wrong_import_order]`
- `tests/test_self.py::TestRunTC::test_do_not_import_files_from_local_directory[args0]`
- `tests/test_self.py::TestRunTC::test_do_not_import_files_from_local_directory[args1]`

Collections are identical after replacing the disposable BASE/STOCK root embedded in path-valued parameter IDs. The literal failure lists, normalized outcome comparison, and both traces are retained in `suite-work/results/`.

## Maintainer review and public tests

The review does not repeat the S022 91-row analysis. It inventories only promoted S023–S025 changes, checks their interaction with inherited S022 bytes, and carries forward earlier release obligations. No S026 review or incumbent exists; the S026 team/controller ledgers show experiments but no promoted candidate. In particular, the promising raw-AST replay was not retained.

The exact review table is `semantic/HUNK-REVIEW.md`. Each of its 32 rows states:

1. the exact season/hunk IDs;
2. the necessary-condition proof for the fast path;
3. inputs on which behaviour can diverge, including node writes, transforms and inference tips, registry mutation, recursion limits, embedders, threads, finalizers, and output ownership;
4. one of `sound`, `sound-under-stated-contract`, or `unsound`; and
5. the STOCK/BASE test and observed result.

`semantic/PUBLIC-TESTS.md` is the requested public-series backlog: **26 named tests** covering all proof boundaries and every reproduced divergence. It marks present BASE blockers, includes both entry-point shapes, switch precedence, raw exec/runpy/coverage ownership, finalizers, thread variants, manager/cache invalidation, output-file failure modes, and the full-suite differential gate. The highest-priority additions are the direct MRO/exception invalidation tests, both rare-transform tests, exact callback identity, cached-property compatibility, GC concurrency/finalizer tests, and safe-default exit ownership tests.

## Method

I first read the release plan, S024/S025 reviews, all RELEASE-1 reports, both relevant S022-END reports, MAP-DOCTRINE, and the S023–S026 team/controller ledgers. The newest promoted incumbent is S025; no S026 runtime delta exists.

Suites ran from disposable trees under `suite-work/trees/`. The BASE copy's 278 runtime Python files and STOCK copy's 277 files were hash-checked against the read-only sources. Seven package resources absent from the package-only incumbent (`py.typed`, `testutils/testing_pylintrc`, and five extension `.rst` files) were restored byte-for-byte from STOCK so the upstream tests had their normal resource layout.

Both arms used the judge's CPython 3.14.0, pytest 9.1.1, `linux-deps` plus the existing test-dependency layer, `PYTHONHASHSEED=0`, `PYTHONNOUSERSITE=1`, `PYTHONUTF8=1`, isolated cache/temp roots, and one pytest process pinned to CPUs 50–51. Pylint excluded only `tests/testutils/_primer` and `tests/primer`, as required. An initial launch in `user.slice` stopped at `taskset` before Python because that slice excludes CPUs 50–51; the retained invalid receipt is not counted. Valid work used a transient `boxagents.slice` scope and an inner exact `taskset -c 50-51`.

For source review, deterministic scripts made newline-normalized incremental diffs, assigned stable hunk IDs, and rejected omissions or duplicates. The 20 semantic cases then ran in isolated subprocesses with the selected tree first on `PYTHONPATH`; every receipt records command, return code, stdout, stderr, and structured result.

Lifecycle probes named the invoked shape explicitly: `python -m pylint`, direct `pylint.run_pylint()` (the upstream console-function target), and a raw-`exec` wrapper. Basic output-file checks passed for the module and direct console-function shapes: each file was nonempty and byte-identical to captured stdout within its tree. No performance timing was performed in this area, so there is no exit-hook timing claim to split into whole-command and hook-off parts.

## Receipts

- `STATUS.md` — chronological checkpoints.
- `suite-work/run_suite.py`, `suite-work/compare_suites.py` — deterministic suite runner and comparator.
- `suite-work/results/{base,stock}-{astroid,pylint}-full/` — commands, imported-package proof, collection, JSON outcomes, JUnit, logs, and summaries.
- `suite-work/results/{astroid,pylint}-comparison.json` — machine differential; adjacent `*-failures.txt` and `*-failures.diff` are literal lists/diffs.
- `semantic/{S023,S024,S025}.diff` — normalized reviewed source.
- `semantic/hunk-inventory.{json,tsv}`, `semantic/build_hunk_inventory.py` — hash-stamped 90-hunk scope and deterministic builder.
- `semantic/HUNK-REVIEW.md`, `semantic/hunk-review.json`, `semantic/build_review.py` — complete maintainer table and exact-coverage validator.
- `semantic/probe.py`, `semantic/run_witnesses.py`, `semantic/results/summary.json`, `semantic/results/{stock,base}/*.json` — paired source, runner, 40-arm summary, and individual receipts.
- `semantic/PUBLIC-TESTS.md` — 26-test public-series backlog.
- Prior baselines: `/opt/zkgolf/corpus/Leagues/scouts/S022-END/upstream-tests/REPORT.md`, `/opt/zkgolf/corpus/Leagues/scouts/S022-END/semantic-review/REPORT.md`, and `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-1/semantic-fixes/REPORT.md`.

## What remains untested

- The wheel-generated installed `pylint` console script was not built here; direct `pylint.run_pylint()` tested its current target semantics, not packaging metadata or the proposed process-owning console route.
- Windows/case-insensitive filesystems, a C-created thread, a thread beginning after preflight, true concurrent registry/node mutation, output close failures, broken pipes, and reporter replacement remain for the final release matrix.
- The probes exercise representative public writes and plugin callbacks, not every permutation listed in the 26-test backlog (`name`, `parent`, `locals`, every rare-node subclass, partials, bucket replacement, and cache-cap eviction).
- The common missing-`pkg_resources` Astroid failure was not rerun after changing the dependency layer; the paired differential is already exact.
- No repair/hardening bytes, default-safe switches, multi-version wheels, or final release candidate existed in this area, so they remain to be tested on the assembled release bytes.

## Release action

Do not publish S025 unchanged: repair or remove the unsound memo/rare-summary/Fixme/descriptor/annotation paths, make exit and collector pacing default-safe explicit switches with ownership/concurrency declines, guard or document the contract-limited paths, refresh the four pyreverse snapshots, and require the 26-test plus full-suite gates on the final wheel bytes.
