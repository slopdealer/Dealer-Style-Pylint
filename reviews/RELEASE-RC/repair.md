# Release-candidate repair report

## Outcome

The release-candidate tree is assembled from S025 with all ten reviewed unsound mechanisms removed or repaired, patch 0021 reversed, safe process defaults selected from a new SciPy sweep, and the CPython 3.10 traceback repair applied. CPython 3.14 upstream-suite differentials, public regressions, module-route parity, installed-console parity, both hardening witness matrices, the ordered Python 3.10 witness, and the six-round paired timing gate are clean. The intentionally safe defaults give up material S025 speed; the measured cost is stated plainly below.

There is one qualification to “exact bytes”: pinned STOCK does not produce stable raw JSON2 bytes for R0801 on the prescribed fixed seed. Two isolated STOCK werkzeug runs produced raw SHA-256 prefixes 78045b513a3c221c and 39dbb648c864ad82; the difference is the arbitrary set-selected quoted representative in duplicate-code. The parity predicate preserves every message identity, location, symbol, confidence, statistics, exit, and stderr, while normalizing only quoted R0801 source lines. All phase comparisons pass that predicate. A raw-byte claim against a separately started stock process would be false for stock itself.

## Mechanism decisions

| UNSOUND review family | RC decision | Regression coverage / relinquished benefit |
|---|---|---|
| S023-H16--H17 exception-subclass memo | Remove | Public base-mutation test; +0.043% interacting web observation no longer claimed. |
| S023-H19--H22 MRO memo / chain guard | Remove | Public mutation and cyclic-chain tests; gives up +1.41% web toggle and 164 KiB retained state. |
| S023-H29--H32 transform rare-summary producer | Repair | Retire proof before arbitrary predicate/callback; in-place and replacement tests pass. |
| S023-H34--H36 basic rare-node early-outs | Repair | Retained only after a complete native no-transform summary. |
| S023-H43--H44 VariablesChecker early-outs | Repair | Retained only behind the same conservative summary boundary. |
| S024-H06 / S025-H14--H15 G50 pacing | Repair | Default is 1x; 50x is explicit. Raw-thread/default and finalizer tests pass. |
| S024-H07 module exit hook | Repair | Hardening ownership guards plus explicit opt-in; raw-exec/runpy/finalizer tests pass. |
| S024-H14--H15 Fixme hoist | Remove | Re-entrant mutation test; gives up 26.40 ms seven-phase in-situ estimate. |
| S025-H01--H10 line descriptors | Remove | cached_property compatibility test; no isolated S025 speed attribution. |
| S025-H19--H24 annotation-name memo | Remove | Spoofed callback regression; no isolated S025 speed attribution. |

Patch 0021 (S015 protocol-return inference) is separately reversed. The pandas-shaped property regression has no W0143 comparison-with-callable; the historical +1.2403% patch result is deliberately given up. A newly found failed-parallel-worker serialization path is repaired by making InferenceContext.inferred process-local again.

CHANGES.md contains each stated sound-under-contract boundary, every switch, and the full collector sweep. The eleven retained contract mechanisms are structural generation; raw/native rare-node summaries; bidi snapshots; directory and sibling filesystem epochs; exact FormatChecker and EncodingChecker admissions; whole-buffer Unicode admission; pragma hoists; and linter-owned output closers.

## Validation

| Gate | Result |
|---|---|
| Added regressions | 29 passed on RC: 7 Astroid + 22 Pylint (the requested 26, pandas, and two related lifecycle/transform guards). STOCK previously passed the same requested set. |
| Full Pylint CPython 3.14 | RC and STOCK: 2,125 passed, 91 skipped, 5 xfailed, 7 identical environmental/harness failures; 2,228 collected. No RC-only disposition change. |
| Full Astroid CPython 3.14 | RC and STOCK: 2,145 passed, 89 skipped, 15 xfailed, 35 subtests passed, 1 identical missing-pkg_resources failure; 2,250 collected. No RC-only disposition change. |
| python -m pylint seven phases | 7/7 normalized JSON2/exit/stderr parity, safe defaults, CPython 3.14. |
| Installed console seven phases | 7/7 normalized parity from fresh wheels: STOCK pylint:run_pylint; RC pylint._console:_run_pylint_console via the separate metadata patch. |
| Hardening source matrix | 17/17 passed with explicit legacy opt-ins (PYLINT_FAST_EXIT=1, PYLINT_GC_MULTIPLE=50). |
| Hardening installed-console matrix | 18/18 passed with the same explicit legacy opt-ins. |
| CPython 3.10 repair | The ordered native-path witness (`ImportNodeTest::test_from_self_resolve`, then `ExceptionModelTest::test_valueerror_py3`) passed 2/2 under CPython 3.10.21. |

The taskset command was taskset -c 42-53; this container exposes the effective subset [42, 43, 44, 45, 46, 47], recorded by each fresh harness. The package-only tree has no pyreverse test-data directory, so the four reviewed expectation files are delivered in fixtures/. The console metadata patch remains only in packaging-metadata/ (SHA-256 26dc9907860bd296a5f523361b08bf018133128df53733e9cc5c7e7068db33ab).

## Collector selection

The SciPy slice measured STOCK at 189.140 s / 1,146,092 KiB; RC 1x at 139.577 s / 829,996 KiB; 5x at 112.212 s / 1,000,328 KiB; 10x at 109.262 s / 1,132,780 KiB; 25x at 109.189 s / 1,426,980 KiB; and 50x at 108.251 s / 1,799,552 KiB. Thus 1x, 5x, and 10x meet the +10% STOCK-RSS criterion, while 25x and 50x do not. RC uses 1x by default; no dynamic RSS governor was added.

## Timing

The six-round paired seven-phase `python -m pylint` gate passed all 294 timed
payloads against the normalized pinned-STOCK oracle. Phase and seven-arm order
were rotated/reversed, every arm used the effective `[42, 43, 44, 45, 46, 47]`
taskset affinity, and source identities were unchanged before/after
(`BASE` `97a3261d…`, `RC` `600e93e4…`). These are median *paired round* deltas,
where a positive cost means RC took longer:

| comparison | RC / BASE median seven-phase time | median paired cost | result |
|---|---:|---:|---|
| Defaults: RC normal finalization + 1x vs S025 fast exit + 50x | 38.142 / 22.648 s | **+15,491.238 ms** | RC slower 68.4340%, 0/6 wins. This is the intentional safe-default price. |
| Hook disabled: RC 1x vs S025 50x | 38.069 / 32.805 s | **+5,289.919 ms** | RC slower 16.1455%, 0/6 wins. This comparison retains different pacing by design. |
| Both lifecycle switches disabled: ordinary teardown + 1x on both | 38.106 / 35.397 s | **+2,738.661 ms** | RC slower 7.7436%, 0/6 wins. This is the closest fair release-repair cost. |
| Exact RC-tree null | 38.131 / 38.142 s | **−0.775 ms** | 3/6 wins; individual paired deltas −36.414 to +35.281 ms, consistent with noise. |

Thus this candidate does not claim the incumbent's former 46.9% whole-command
win. Its safe default prevents the demonstrated memory escalation, and the
remaining repairs cost about 2.739 s per seven-phase round under matched
ordinary lifecycle settings. The raw timing rows, timing harness, and oracle
receipt are retained in `measurements/timing/timing-results.json`.

## Remaining scope

The full legacy plugins-modes multi-integration matrix was not rerun on the new safe-default bytes in this checkpoint; its old expectations assume S025 automatic active G50 pacing. The stronger hardening source/installed-console matrices and custom transform/inference regressions did run. The repaired 3.10 full matrix, other operating systems/runtimes, arbitrary direct _thread use under an explicit GC opt-in, and a production release-wheel build remain outside this local gate.
