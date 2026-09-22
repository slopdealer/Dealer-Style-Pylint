> DRAFT for slopdealer.com. Numbers are the final release numbers; wording adapted from the RELEASE-2 write-up,
> still to be read through by the operator. Replace OWNER/REPOSITORY.

# Pylint and Astroid league build: performance and evidence

This page describes the release draft for a drop-in build of Pylint plus Astroid: after the release gates are satisfied, install the paired packages and use the same `pylint` configuration and command. On the frozen 249-file league corpus—startup, Werkzeug, Jinja2, Click, Flask/Requests/urllib3, Rich, and extension-enabled Click—under CPython 3.14.0, its the release build benchmark source used **43.54% less whole-command wall time** than pinned stock Pylint 4.1.0-dev0 plus Astroid 4.4.0-dev0 through `python -m pylint`; with its guarded process-exit hook switched off on the same bytes, its **lint-side estimate is about 23.6% less wall time**. The measured seven-phase totals were 23.59 seconds with fast exit, approximately 33.9 seconds without it, and 44.38 seconds for stock. That second figure still includes ordinary interpreter finalisation: it is a teardown-sensitive subtraction, not a direct in-process lint timer, and the installed `pylint` route does not yet have its own release confirmation. [Receipt](RECEIPTS.md#s025-complete-tree-confirmation)

## Install

Host the release's `find-links/index.html` beside `dist/`, replace `OWNER` and `REPOSITORY` with the publication location, and install the matched pair:

```console
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "astroid==4.4.0.dev0+league.2"
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "pylint==4.1.0.dev0+league.2"
```

The package and import names remain `pylint` and `astroid`; the usual console commands remain available. The exact pins keep the pair together. No source changes or new rcfile are required. [Packaging install receipt](../packaging/INSTALL.md)

The packaging-input wheels installed cleanly in fresh CPython 3.11.16 and 3.13.15 environments, reproduced byte-for-byte, and passed an additional CPython 3.14.0 route check; all 42/42 installed route/phase comparisons matched pinned stock after the established R0801 normalization. They still precede integration hardening. [Packaging report](../packaging/REPORT.md)

> **Assembly note — remove only after Phase 2 validation:** the current wheels verify the packaging path but precede hardening. Apply both the runtime and console-entry metadata patches with the semantic/version repairs, then rebuild and revalidate the assembled bytes before publication. [Packaging boundary receipt](../packaging/REPORT.md) [Hardening assembly receipt](../integration-hardening/REPORT.md)

> **Release gate — do not publish this draft yet:** also apply and validate the Python 3.10 path-restoration repair, and resolve the semantic review's BASE-only extension and lifecycle witnesses on the exact assembled bytes. [Version-matrix report](../version-matrix/REPORT.md) [Semantic report](../upstream-suites-semantic/REPORT.md)

## Why there are two numbers

The build makes linting itself faster, but CPython 3.14 also spent a material part of these short commands freeing the Astroid graph after Pylint had emitted its result. Measured interpreter finalisation occupied 27% to 50% of some phases. When this build owns a `python -m pylint` process, it closes output it owns, preserves Pylint's status, and can let the operating system reclaim the process instead. On the confirmed the release build snapshot, toggling that hook changed the seven-phase sum by about 10.3 seconds in each of two rounds. [Receipt](RECEIPTS.md#s024-boundary-mechanisms)

The shortcut has guards for callbacks, threads, and ownership, but the maintainer review still reproduced a raw-`exec` takeover and a skipped plugin finalizer on the release build. Integration hardening adds stricter installed-launcher checks; its console fast path also requires the separate `console-entry-point.patch`, otherwise `pylint` retains ordinary finalisation. Until those exact assembled bytes and the finalizer policy pass the release gate, fast exit is not safe to publish as a general default. [Hardening report](../integration-hardening/REPORT.md) [Semantic witness table](../upstream-suites-semantic/semantic/HUNK-REVIEW.md)

Turn fast exit off with either form:

```console
PYLINT_FAST_EXIT=0 pylint ...
pylint --fast-exit=no ...
```

The same controls work with `python -m pylint`. [Switch receipt](../integration-hardening/CHANGES.md)

The original confirmed route was `python -m pylint`. It is the route that receives the 43.54% whole-command figure. A focused installed wheel now passes all 18 RECORD-bound console-route cases, but the final assembled console bytes have not received a 42-round result, so the console still gets no public whole-command number. Direct `pylint.lint.Run(...)` calls remain ordinary library calls and do not arm process exit. [Benchmark scope](RECEIPTS.md#s025-complete-tree-confirmation) [Console-route receipt](../integration-hardening/REPORT.md)

The sealed hardening bytes add no resolved cost in a six-round direct-module check: -0.0361% whole-command / -0.0516% hook-off versus a -0.0379% identical-tree control. That is a hardening-versus-the release build check, not a release-versus-stock or console benchmark. [Hardening timing receipt](../integration-hardening/timing-results.json)

## The lint-time changes

Collector pacing raises CPython 3.14's young-generation threshold only around public `run_pylint`, then restores it in `finally`. The pacing-only official row saved 7.4315% against the preceding incumbent over six pairs, but its preflight misses a live direct `_thread` and changes process-global collector/finalizer timing. It must be repaired, removed, or made off by default before release. [Receipt](RECEIPTS.md#s024-boundary-mechanisms) [Semantic witness table](../upstream-suites-semantic/semantic/HUNK-REVIEW.md)

Restore ordinary collector pacing with either form:

```console
PYLINT_GC_MULTIPLE=1 pylint ...
pylint --gc-multiple=1 ...
```

The same controls work with `python -m pylint`. [Switch receipt](../integration-hardening/CHANGES.md)

the release build added cheaper line-boundary lookup, an indexed trailing-comma scan, and a bounded string-annotation-name memo with a transform-module check. Together with the collector thread guard, that bundle saved 2.8429% against S024 in 42 paired rounds, winning all 42. Later semantic witnesses found observable node-cache/mutation changes in the line descriptors and showed that a callback can spoof the memo's mutable `__module__` check. The bundle is measured, but those mechanisms must be repaired or removed before release; there is no defensible percentage for each line. [Receipt](RECEIPTS.md#s025-synthesis-mechanisms) [Semantic witness report](../upstream-suites-semantic/REPORT.md)

The tree also carries earlier guarded checker, token, transform-dispatch, traversal, inference, and ancestry work. Their historical confirmation results document how the tree was assembled; they should not be added together or treated as independent effects. [Receipt](RECEIPTS.md#earlier-retained-mechanisms)

## Evidence and compatibility

The main comparison used assigned isolated cores, one fresh process per phase, fixed dependencies and rcfile, `--jobs=1`, no persistent cache, JSON2 output, and a pinned CPython 3.14.0 interpreter. The judge rotated and reversed the arm order, summed seven phases within each round, and took the median of 42 paired percentages. the release build beat stock in 42 of 42 rounds and matched all 890 frozen-corpus oracle units. Selected compatibility tests passed; that is deliberately not described as full API or plugin compatibility. [Receipt](RECEIPTS.md#s025-complete-tree-confirmation)

The target Python range is CPython 3.10–3.14. Raw the release build's six-round direct-module whole/hook-off pairs are 23.9190%/15.6610%, 34.5298%/17.6613%, 36.9627%/18.4926%, 40.0502%/19.7857%, and 47.5979%/23.2994% respectively, all 6/6 wins. Raw suites qualify on 3.11–3.14; 3.10 remains blocked until its suite-clean two-line path-restoration repair is included and its 2.3937% raw-tree RSS growth is remeasured. Because hardened fast exit is 3.14-only, the older whole-command rows are diagnostic and hook-off is their intended release path. [Version-matrix report](../version-matrix/REPORT.md) [Release behavior](../integration-hardening/CHANGES.md)

On the release build source, exact normalized output and exits pass for `pylint-django 2.8.0`, `pylint-celery 0.3`, and a custom inference-tip/class-mutation plugin through both entry shapes. `pylint-pytest 2.0.0a1` is not verified: stock and BASE crash identically in JSON2 serialization. Jobs=4 and persistent runs retain positive two-part timings, but web/Werkzeug parallel diagnostics remain nondeterministic; an editor-sized file passes, while the small console `--version` regression is inside the identical-tree spread. All 13 external lifecycle cells pass, yet raw the release build fails the stronger automatic-decline gate in the live-thread module shape. These cases must be rerun on assembled release bytes. [Plugin and mode receipt](../plugins-modes/REPORT.md)

The alternate Django, SciPy, pydantic, and Ansible corpus has passed its direct-module whole/hook-off parity preflight, but balanced timing and the pandas diagnostic verdict remain open. No third-corpus transfer claim is made here. [Current alternate-corpus report](../third-corpus/REPORT.md)

The maintainer audit is a release blocker despite those suite/corpus results. Its paired matrix covered all 90 post-S022 hunks in 32 mechanism rows and found 10 unsound rows accounting for 37 hunks, including stale MRO and annotation caches, lost diagnostics after supported transforms, public descriptor changes, collector thread exposure, and process-finalization takeover. Repair or remove them, then rerun the exact assembled bytes; the current source is benchmarked, not ready to publish. [Semantic review](../upstream-suites-semantic/REPORT.md)

## What failed

The project keeps its negative registry because counts and short screens are easy to overread. Removing indexed Call dispatch lost 2.1802%, 1.9298%, and 1.7794% in three official rows. A lazy inference wrapper lost 0.5118%. An earlier `gc.freeze` treatment lost 0.4358%. Generic empty-context reuse failed 19 of 35 directed behavior checks, and a proposed no-consumer traversal shortcut suppressed a real diagnostic or observable exception. [Receipt](RECEIPTS.md#closed-registry)

The final search season rejected subtree replay after same-source toggles lost 0.43% and 0.56%; a default-position experiment moved +0.05% while its identical-tree control moved +1.04%; leaf slots broke `vars(node)` without a speed win; and three source-only console-exit shims failed process-ownership, exit-status, or signal witnesses. These results close those exact implementations, not every future approach in the same area. [Receipt](RECEIPTS.md#closed-registry)

## Where it came from

The benchmark source is the release build, the newest promoted incumbent from a sequence of Pylint/Astroid optimization seasons. A candidate advanced only after normalized diagnostic parity, paired timing against the current incumbent and stock, memory checks, and fresh confirmation. S024 discovered that the profiler's view ended before expensive interpreter teardown. the release build integrated selected lint-time families and measured the hook separately. S026 promoted nothing, so the release build remains the performance baseline; the release must repair or remove the semantic blockers rather than ship those bytes unchanged. [Season receipts](RECEIPTS.md) [Semantic review](../upstream-suites-semantic/REPORT.md)

For upstream review, 58 mechanism patches reconstruct the release build and add hardening; pinned replay is exact and current-main rebases drop nothing, with one additive Astroid conflict resolution. The series keeps unsafe and contract-limited work explicitly separated, so clean replay is not presented as semantic approval. [Patch-series report](../patch-series/REPORT.md)

The complete reproduction paths, exact flags, source digest, job specification, paired result, mechanism provenance, and scoped failures are in the [receipt index](RECEIPTS.md). On this corpus and runtime, the confirmed pair remains 43.54% less whole-command time and an 13.1% lint-side estimate through the `python -m pylint` route.
