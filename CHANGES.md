# Changes relative to upstream, by release stage

This file is the behaviour-change record. Part 1 is the safe repair (RC) applied to the league incumbent S025; Part 2 is the sound recovery (RC2) applied on top of it; Part 3 is V3 on top of RC2, which is the released tree (`+league.3`). Mechanism-level history for everything before the repair is in `series/README.md` and `reviews/`.

---

# Part 1 — RC: the safe repair

# Release-candidate changes

This is a repaired S025 tree. Its default is deliberately conservative:
ordinary interpreter finalization and the normal young-generation collector
threshold. The former fast-exit and 50x collector pacing remain available only
as explicit command or environment opt-ins.

## Runtime switches and lifecycle

`--fast-exit=yes` or `PYLINT_FAST_EXIT=1` requests the guarded CPython 3.14
terminal shortcut. `--fast-exit=no` or `PYLINT_FAST_EXIT=0` forces ordinary
finalization; this is the default. The private installed-console target is
activated only by the separately delivered
`packaging-metadata/console-entry-point.patch`, never by this runtime tree.

`--gc-multiple=N` or `PYLINT_GC_MULTIPLE=N` requests temporary young-generation
pacing. `N=1` is the default and makes no collector change; `N=50` retains the
historical experiment. The old raw-thread visibility issue is a documented
opt-in contract: a caller selecting `N>1` must ensure no untracked `_thread` or
C-created thread observes process-global GC state. The normal `threading`
preflight remains a conservative decline, and every admitted call restores the
exact prior threshold in `finally`.

Fast exit is also opt-in. It arms only on the guarded owned-module or
RECORD-owned installed-console route, and declines for wrappers, callbacks,
threads, unsupported runtimes, and unsafe stream/output completion. Public
`pylint.run_pylint` and `pylint.lint.Run` remain embedding APIs.

## Disposition of the ten UNSOUND review mechanisms

| Review mechanism | RC decision | Effect / speed relinquished |
|---|---|---|
| S023-H16--H17 exception-subclass memo | Removed. `instantiate_class()` takes the live path. | The interacting web observation was +0.043%; it is not additive and is no longer claimed. |
| S023-H19--H22 context-free MRO memo / chain guard | Removed. | Gives up the quoted +1.41% web toggle (10/12) and 164 KiB retained state. |
| S023-H29--H32 transform rare-summary producer | Repaired conservatively: any predicate or transform callback retires the module absence proof before extension code runs. | Gives up the replacement scan/statement-free shortcut; prior web census was 72,963 of 76,873 scanned nodes and 11,545 of 11,762 lookups, not an isolated time claim. |
| S023-H34--H36 basic-checker rare-node consumers | Retained only behind the repaired native, no-transform summary invariant. | No separate marginal speed was published. |
| S023-H43--H44 VariablesChecker rare-node consumers | Retained only behind the same repaired invariant. | No separate marginal speed was published. |
| S024-H06 / S025-H14--H15 automatic 50x GC pacing | Repaired to safe 1x default; 50x is explicit opt-in. | The former default policy benefit is intentionally not claimed; the measured RSS tradeoff is below. |
| S024-H07 module-only exit hook | Repaired to the hardening guards and made opt-in. | It saved interpreter teardown, not lint work; no default whole-command gain is claimed. |
| S024-H14--H15 Fixme option hoist | Removed. | Gives up 5.30 ms on web / 26.40 ms over seven phases (same-tree in-situ pricing). |
| S025-H01--H10 derived line-position descriptors | Removed; stock `cached_property` behavior is restored. | The 2.8429% S025 confirmation was composite; this family was not isolated. |
| S025-H19--H24 annotation-name memo | Removed, including its unused post-bootstrap callback identity support. | The 2.8429% S025 confirmation was composite; no standalone memo number is claimed. |

The third-corpus protocol-return hunk (patch 0021 / S015) is also reverted.
It caused the pandas property-backed `W0143` false positive by making inference
traversal-history dependent; reversing it also removes the coupled correct
`C0117` that STOCK misses. Its historical +1.2403% (41/42) is relinquished.

The release additionally restores `InferenceContext.inferred` to a property.
A class-held cache was serialized by `dill` during failed parallel-worker setup
and could leak stale answers into the parent. This repair has no isolated speed
claim. `_TransformBucket` now tolerates list-subclass unpickling before its
version attribute is restored.

## Retained sound-under-contract mechanisms

Each retained boundary is documented at its source point and has a fallback to
the stock path when its admission is not exact.

| Mechanism | Stated contract |
|---|---|
| S023-H07 structural generation | Only a derived cache whose structural writes transit the counted invalidation routes may use it; direct public node writes are not covered. RC no longer uses it for MRO or exception answers. |
| S023-H13 module rare fields | An absence is usable only after a complete native rebuild. Raw/hand-built modules and every transform-touched module decline it. |
| S023-H23/H25--H28 rebuilder recording | Native `Global`, `Nonlocal`, and `With` rebuild visits are the only producers of a completed summary. |
| S023-H37--H42 bidi line plans | Marker lists are snapshotted for each line/module scan; a mutation during one exact scan is outside the exact-checker path. |
| S024-H01--H03 directory rejection cache | `AstroidManager.clear_cache()` advances the shared filesystem epoch. Direct `cached_os_path_isfile.cache_clear()` is not an advertised companion-cache invalidation API. |
| S024-H04--H05 sibling `__init__.py` memo | Reuse is tied to the module path and manager filesystem epoch; manager clear retires it. |
| S024-H08--H10 FormatChecker wrapper reuse | Only `type(self) is FormatChecker` reuses a wrapper; subclasses receive stock-distinct wrappers. |
| S024-H11--H13 EncodingChecker early-out | Only the exact builtin checker, native Module/bytes/stream shape, and admitted codec use it; custom observers take stock. |
| S024-H17--H18 whole-buffer Unicode admission | Exact checker/stream/codecs and immutable per-module marker snapshots are required; all other shapes take stock. |
| S024-H19 pragma hoists | One synchronous pass consumes a concrete tokenizer list while token constants and `OPTION_PO` remain process constants. |
| S024-H20--H22 output closers | With `exit=True`, linter-owned streams close after reports; `exit=False` retains caller ownership. Caught `SystemExit` observes the documented close. |

## Collector sweep and default selection

Each cell is one fresh `python -m pylint --fast-exit=no` process, shown as
`seconds / peak KiB`; all normalized JSON2 outputs and exits matched STOCK.

| phase | STOCK | 1x | 5x | 10x | 25x | 50x |
|---|---:|---:|---:|---:|---:|---:|
| startup | 2.730 / 130580 | 3.021 / 129160 | 2.889 / 129868 | 2.863 / 129432 | 2.879 / 129688 | 2.885 / 129840 |
| werkzeug | 8.730 / 224528 | 7.946 / 208224 | 7.581 / 219056 | 7.557 / 218600 | 7.730 / 213896 | 7.487 / 210548 |
| jinja2 | 6.179 / 164176 | 5.517 / 161720 | 5.408 / 161992 | 5.389 / 161904 | 5.299 / 161936 | 5.308 / 161980 |
| click | 4.946 / 157964 | 4.498 / 147972 | 4.398 / 147928 | 4.340 / 148572 | 4.234 / 148352 | 4.236 / 148056 |
| web | 11.004 / 275640 | 9.782 / 253256 | 9.420 / 264072 | 9.203 / 260812 | 9.281 / 247040 | 8.965 / 243248 |
| rich | 9.158 / 209624 | 8.001 / 195880 | 7.605 / 199600 | 7.580 / 198748 | 7.735 / 197528 | 7.545 / 194936 |
| click-ext | 5.120 / 160056 | 4.683 / 150244 | 4.582 / 151164 | 4.539 / 150440 | 4.440 / 150696 | 4.464 / 150632 |
| SciPy slice | 189.140 / 1146092 | 139.577 / 829996 | 112.212 / 1000328 | 109.262 / 1132780 | 109.189 / 1426980 | 108.251 / 1799552 |

1x, 5x, and 10x are within +10% of STOCK SciPy RSS in this sweep; 25x and
50x are not. RC selects 1x because it is the least-surprising stock-equivalent
default and is 27.6% below STOCK's measured SciPy HWM. The earlier third-corpus
50x witness reached 1.64 GiB versus 1.07 GiB STOCK (+52.8%), while declining
that pacing cost 36.6% time. No dynamic RSS governor was added: a static 1x
default has a simpler, directly witnessed safety boundary, while 50x remains
reachable for callers that knowingly accept the process-global tradeoff.

## Compatibility and fixtures

The CPython 3.10 traceback repair uses `BaseException.with_traceback` at both
native path-restore assignments. The four reviewed pyreverse expectations are
under `fixtures/` because this package-only tree has no upstream test-data
directory. `packaging-metadata/console-entry-point.patch` is preserved
unchanged (SHA-256 `26dc9907860bd296a5f523361b08bf018133128df53733e9cc5c7e7068db33ab`).

## Release timing cost

The completed six-round paired seven-phase `python -m pylint` measurement
prices this release rather than extrapolating the historical S025 percentage.
At their defaults, RC (ordinary finalization, 1x GC) takes a median 38.142 s
versus S025's fast-exit/50x 22.648 s: a **15,491.238 ms** median paired cost
(68.4340% slower, 0/6 wins). With the exit hook and pacing disabled on both,
RC takes 38.106 s versus 35.397 s: a **2,738.661 ms** median paired repair
cost (7.7436% slower, 0/6 wins). The hook-disabled/native-pacing comparison is
38.069 versus 32.805 s (+5,289.919 ms), because S025 still has 50x pacing
there. The identical-RC-tree control is −0.775 ms median paired (3/6 wins;
−36.414 to +35.281 ms), so it does not explain the measured cost. All 294
timed outputs passed the normalized pinned-STOCK oracle. See
`measurements/timing/timing-results.json` for raw rounds and source identities.


---

# Part 2 — RC2: the sound recovery (released tree)

# Release candidate 2 — changes on top of the safe repair (RC)

RC (`scouts/RELEASE-RC/repair`, `CHANGES-RC.md`) removed or bounded every mechanism the maintainer-style
review marked unsound and made both behaviour changes opt-in. RC2 keeps all of RC's repairs, contracts,
switches and tests, and adds the following. Every recovered mechanism passes the review's own witness on
every semantic field; where an introspection-only field differs it is stated here and at the point of use.

## Release defaults (operator decision 2026-09-22)

- **Fast exit is ON** for `python -m pylint` and, when the wheel's console entry point targets
  `pylint._console:_run_pylint_console` (packaging metadata, `packaging-metadata/console-entry-point.patch`),
  for the `pylint` command. `--fast-exit=no` or `PYLINT_FAST_EXIT=0` restores ordinary interpreter
  finalization. The boundary declines automatically when: another atexit callback was registered before it
  (the `coverage run` shape) or, on the console route, at any time after it; a non-daemon thread is alive; an
  output-file closer ran on the console route; a stream flush fails on the console route; the process's
  `__main__` is not the namespace it was registered from; and — new in RC2 — **when any Python frame owns the
  stack beneath the module** (`_launched_by_interpreter`): a raw `exec` of the module source, a
  `runpy.run_module` wrapper, a test harness or an embedder keeps stock finalization and its own exit status.
  Public `pylint.run_pylint` and `pylint.lint.Run` never register the boundary.
  **Stated contract:** when the fast path is taken, cyclic garbage with `__del__` methods created by plugins is
  not finalized at exit (the interpreter is left without the teardown walk). A plugin that needs finalization
  registers an `atexit` handler, which makes the boundary decline. No lint operation runs faster because of
  this switch; it removes only process teardown.
- **Collector pacing default is 10×** (`_MEASURED_MULTIPLE = 10`): the largest multiple in RC's SciPy sweep that
  keeps peak RSS inside +10% of stock (10×: 1,132,780 KiB vs stock 1,146,092 KiB; 25× and 50× exceed it).
  `--gc-multiple=1` / `PYLINT_GC_MULTIPLE=1` restores the interpreter default; 50× remains an explicit opt-in.
  The thread preflight declines the change when another `threading.Thread` is already live.
  **Stated contract:** a raw `_thread` started during the command observes the raised threshold (the review's
  `collector_threads` witness reads 20000 where stock reads 2000); collector state is process-global.

## Recovered mechanisms

### Rare-node module summaries (review S023-H29..H32, H34..H36, H43..H44) — recovered

RC retired a module's "no `Global`/`Nonlocal`/`With` here" summary before every transform predicate and
callback, which made the five checker early-outs dead code (0 of 183 modules kept a summary in a real lint)
and added a parent-chain walk per callback. RC2 keeps the summary live on 179 of 183 modules under this rule,
written at `transforms.TransformVisitor._invalidate_rare_node_summary`:

- Provenance is **exact object identity**: `mark_builtin_transform_callbacks()` records the transform and
  predicate objects astroid's bundled brains installed (208 objects) at the end of `register_all_brains`, and
  any predicate or callback that is not one of them retires the summary before it runs. `__module__` is never
  consulted (it is writable).
- Any `None`-returning callback retires the summary, bundled or not (in-place mutation of unknown extent).
- A bundled callback returning a **new** node is recorded, not feared: `_record_grafted_rare_nodes` ORs the
  replacement's rare classes into the module using `isinstance` (a `Global` subclass counts as `Global`; S025's
  exact-type chain filed it under `With`). A bundled callback returning the node it was handed skips the scan.
- **Stated contract:** a bundled brain callback that returns its own argument has not grafted a rare node in
  place. The eight bundled callbacks of that shape were enumerated: each writes `locals`, `instance_attrs` or
  argument lists, never `_astroid_fields`. `TransformVisitor.__getstate__` drops the provenance set so parallel
  workers rebuild it.
- Witnesses `rare_inplace` and `rare_subclass_replacement` equal stock.

### Context-free MRO memo and chain guard (S023-H19..H22) and the exception-subclass answer (S023-H16..H17) — recovered

RC removed both. RC2's memo (`ClassDef._compute_mro`, `_mro_context_free`) **validates on every hit instead of
trusting the structural generation**: an entry stores, for every class in the served list, the inputs the
linearisation read — the `bases` list object and its elements by identity, `name`, `lineno`, `parent`, the
enclosing frame's qualified-name prefix, `_explicit_inference`, and the inferred direct bases pinned by the
exact tuple object held in astroid's inference cache (a pointer test; any tip, uncached or raised inference,
proxy, `hide` expansion or circular base refuses to pin and falls back to re-inference). Validation is
memoised for one top-level `mro()` call and the generation is re-checked after it. `MroError` is never
memoised; every served list is a fresh copy; entries are stored only when chain-free or from an empty chain.
The exception-subclass boolean is derived from the validated list; `instantiate_class` keeps no state.

- Witnesses `mro_mutation`, `exception_instance_memo`, `mro_chain` equal stock on every semantic field; eight
  further attacks (in-place `bases` mutation, grandparent rewrite, hand-cleared inference cache, late tip on a
  base expression, foreign graft, rename, `hide`) agree with a fresh context 8/8 (S025 diverged 5/8); a real-lint
  audit of 3,634 serves recomputed from fresh contexts found 0 divergences.
- **Stated contract (introspection only):** `_mro_context_free` appears in the class's instance `__dict__`
  (`cache_present: true` in the witness) and the private module global `_MRO_CHAIN_CUTS` moves when a cyclic
  hierarchy is linearised; neither changes any answer. Sub-call granularity: a mutation performed *during* one
  `mro()` call by a tip that rewrites an already-validated class can be read at a slightly different instant
  than stock; between any two calls every input is re-read.

### Fixme option hoist (S024-H14..H15) — recovered under an exact-type guard

`EncodingChecker.process_tokens` reads `check_fixme_in_docstring` once before the loop only when the checker
is exactly `EncodingChecker` and `add_message` is not overridden on the instance; otherwise it reads per token
in stock's order and count. Witness `fixme_reentrant` equals stock (two messages).
**Stated contract:** a reporter (anything `PyLinter.add_message` dispatches to) that mutates that option
mid-pass is outside the route; `add_message` on the checker is the supported extension point and is covered.

## Recovered, sound, but parked (kept in the record, not in the tree)

- **String-annotation-name memo** (S025-H19..H24): rebuilt with exact post-bootstrap callback provenance and a
  registry-wide bucket-mutation generation; passes `annotation_spoof` (plugin callbacks make it decline). On
  the judge's corpus its gain is inside the noise floor: the memo is entered 0 times on werkzeug, click and
  click-ext, 5 times on web with no hits, and only jinja2/rich exercise it (642 avoidable parses against ~33 s).
  Patch `rc2/work-C.patch`.
- **Line-number descriptors** (S025-H01..H10): rebuilt as slot-backed data descriptors that match stock on
  every value field (only `cached_after_read` differs, the value being cached in a slot). Census on the judged
  workloads: 1.8% (startup) and 3.9% (web) of live nodes ever have a line number read, so the family caps at
  about 0.2% of a command and the sound form costs +4.5 MB peak. Stock `cached_property` is kept. Patch
  `rc2/work-B.patch`.
- **Inference-cache attribute vs property** (RC's dill repair): a class-attribute form that pickles as a
  reference to the live cache was built and timed at +0.04% against a +0.21% null; RC's property is kept.

## Left out, with the reason

- **Patch 0021 (S015 protocol-return inference)** stays reverted. The pandas W0143 false positive is caused by
  the *act* of inferring every method warming astroid's process-global inference cache; with the inference
  skipped, `safe_infer(self.dtype)` later answers `BoundMethod` instead of `Uninferable`. There is no cheap way
  to reproduce that side effect, and the narrowed variant ("still infer decorated methods") has the same
  epistemic status the hunk had before pandas exposed it. The +1.24% is relinquished. A regression shape
  (a `@property` compared with `==` in a class with protocol methods) is documented in
  `rc2/work-D/RECOVERY.md`.

## Measured cost and gain

See `rc2/RC2-REPORT.md` for the six-round paired timing of RC2 against RC (same defaults), the identical-tree
null, and S025, whole-command, on the judge's seven phases.

## Regression tests aligned with the release defaults (2026-09-22, after the suites gate)

Four tests in `pylint/tests/release_rc/test_release_rc_regressions.py` asserted the RC opt-in defaults and failed on
RC2. They now assert the RC2 contract: `_runtime_options([])` is `(True, 10)`; an ordinary command runs with the young
threshold at `10 * _MEASURED_DEFAULT_YOUNG` and restores the default before returning, and a raw `_thread` started
before the command observes the paced value for the command's duration; `python -m pylint` does not run cyclic plugin
finalizers under fast exit while the console function does, and `PYLINT_FAST_EXIT=0` restores them; invalid switch or
environment values take the stock path `(False, 1)`. `probe.lifecycle()` gained an `extra_env` argument for the opt-out
arm. Receipts: `scouts/RELEASE-RC2/regressions-pylint-fulltree.log` (22 passed), `regressions-astroid.log` (7 passed).

## Fast exit armed on CPython 3.11–3.14 (2026-09-22, after the version-matrix gate)

The safe repair had limited fast exit to CPython 3.14 ("measured only on 3.14"). The version-matrix gate showed the
cost: on the 3.14-only bytes the release saved 12.8% on 3.10 and 11.7% / 12.2% / 15.4% on 3.11 / 3.12 / 3.13 (three
paired rounds), against 31.4% / 33.0% / 37.4% with the range widened to `(3, 11) <= sys.version_info[:2] <= (3, 14)`.
Witnesses on the widened bytes, per version 3.11/3.12/3.13: seven-phase normalized JSON2 parity vs stock 21/21
EQUAL (`rc2/parity-v311.txt`); the finalizer witness reads no cyclic-finalizer event at the default, `finalized`
with `PYLINT_FAST_EXIT=0`, and `finalized` on stock; the raw-exec wrapper keeps exit status 7; output files equal
stdout at both entries; the regression test `test_fast_exit_default_on_module_entry_and_opt_out_restores_finalizers`
passes on 3.11, 3.12, 3.13 and 3.14. The guard logic is version-independent: `runpy` is a frozen module from 3.11
(`<frozen runpy>`) and `atexit._ncallbacks` exists on every supported version. 3.10 keeps stock finalization (its
memory result on the unrepaired tree was a growth and the traceback repair there is recent). Collector pacing is
unchanged: it arms on CPython 3.14 only (explicit version test in `_whole_program_gc_threshold`, plus the
measured-default-threshold test); 3.13 declines although its default young threshold is also 2000.

The regression probe's finalizer plugin now binds `os.open`/`os.write`/`os.close` as default arguments, because
module globals are cleared before late finalizers run on CPython < 3.14 and the witness must not depend on that.
Tests only; package bytes unchanged apart from the one version test in `pylint/_fast_exit.py`.

## Compare-inference skip reverted (2026-09-23, after the third-corpus gate)

My diff of the third-corpus gate's pandas receipts found five `W0143 comparison-with-callable` messages the release
emitted that stock does not (`pandas/core/indexes/base.py` 5563/7183/7197, `pandas/core/internals/blocks.py`
439/1030), inherited from S025. A bisect over the 58-patch series on `indexes/base.py` (`tmp/pandas_bisect.py`,
`/tmp/pbisect/RESULT.json`: clean through 0041, dirty from 0042) names series patch 0042, S023's "skip Compare
inference whose value has no consumer" in `basic_checker._check_using_constant_test`. The skip was locally sound (the
inferred value has no reader there) but inferring the Compare populates inference state that the comparison checker
later observes through `safe_infer`; without it one operand infers to a single `FunctionDef` and W0143 fires. Stock's
output is the oracle, so the skip is reverted to stock's `if not isinstance(test, except_nodes)` branch (cost about
22 ms on werkzeug per its own ledger). After the revert the pandas focused slice plus `blocks.py` is identical to stock
(599 messages, no differences either way), seven-phase parity is 7/7 EQUAL, and the regression files pass
(22/22, 7/7). The 42-round confirmation and the wheel build were re-run on these bytes.

Lesson for the series: a mechanism that skips an inference is not "unused" just because its value is unread; the
inference's side effects on shared state are part of what stock's later checkers see. Same class as patch 0021's
pandas false positive (inference-cache side effect).

## Exit boundary made logging-aware on both routes (2026-09-23, after the installed console-script timing)

Timing the installed `pylint` console script in fresh venvs against stock's showed 30.6% saved where the module
route saved 43.8% on the same wheels. Per phase the console route lost its fast exit exactly on jinja2, web and
rich. Cause: the linted project makes astroid import `logging`, whose first import registers `logging.shutdown`
with `atexit`; the strict console boundary declined on any callback registered after it. The module route did
not check later registrations at all, which was faster but not what its contract said ("registering an atexit
handler makes the boundary decline") and skipped `logging.shutdown` outright.

Change (`pylint/_fast_exit.py`): the boundary declines if any callback exists before it (both routes, unchanged
in effect); it then imports `logging` while the count is known to be zero, so the single callback that can appear
between the two reads is logging's own, and remembers whether it did; it registers; at exit, when it owns logging's
callback, it runs `logging.shutdown()` itself before `os._exit`. Because `atexit` runs last-in-first-out, every
callback registered after the boundary has already run by the time the boundary fires; what such a callback can
still lose to `os._exit` is output it left in an unflushed buffered file. The two routes treat that residual
differently, and both say so:

- **module route (`python -m pylint`)**: accepts it — its measured contract since S024. A plugin's exit callback
  runs; anything it leaves unflushed in a buffered file is lost (stdout/stderr are flushed by the boundary).
  An interim build that declined here measured 37.97% on the judge instead of 43.5% because the web phase makes
  astroid import `rlcompleter`, which registers a readline reset; declining on stdlib registrations of that kind
  would cost most real projects the fast exit for nothing.
- **installed console script**: strict — any callback registered after the boundary other than logging's own
  makes it decline, as the hardening review specified for the new route.

Regression test `test_fast_exit_declines_on_plugin_atexit_registration_but_not_on_logging` (probe
`lifecycle_atexit`): on the module route a plugin's own atexit handler runs and the fast path is then taken
(no cyclic finalizer); a plugin that imports `logging` during the lint and logs through a buffered `FileHandler`
gets the fast path with the complete line on disk; the public console function finalizes normally in both cases.
Passes on 3.11, 3.12, 3.13 and 3.14; the wheels gate's 21-case console witness covers the strict route.

---

# Part 3 — V3: dependency-build diet (the released tree, `+league.3`)

Three mechanisms, all in astroid plus one pylint hook; RC2's switches, contracts and defaults are unchanged
(fast exit on 3.11–3.14 with its guards, pacing 10x on 3.14). Measured on the pinned lane (CPU 42, six paired
rounds, seven phases): RC2 final 23.96 s, V3 22.44 s, stock 43.04 s → **47.87% vs stock** (RC2: 44.1% on the
same run), peak RSS −14% vs RC2. Parity 7/7, 20 witnesses same pattern as RC2, upstream suites same failure sets.

## 1. Lazy bodies for dependency modules (`astroid/_lazy_body.py`, builder/rebuilder/scoped_nodes/transforms, pylinter)

During pylint's sequential `check()`, modules built from files that are NOT lint targets (stdlib, site-packages)
park function bodies whose rebuild has no effect outside the function (no `global`/`nonlocal`, no attribute
stores, no `from` imports, no PEP 695 type params — decided from the raw ast; checked against a full walk on
78,702 stdlib functions, 0 mismatches). A parked body is rebuilt and transformed on its first ordinary read
(`.body`, `.locals`, `get_children`, lookups, inference...) with the transform set snapshotted at build time.
Deferral is allowed only while the registered transforms are exactly astroid's stock set; any plugin
registration before a build makes that build eager. Targets, the astroid API outside `check()`, and `--jobs`
workers stay eager. `extra_decorators` no longer builds method bodies it discards.

Stated contract (introspection only): a parked FunctionDef's instance `__dict__` lacks `body`/`locals` until the
first ordinary read; stock callbacks on a deferred body run at first access, so their non-node side effects move
(modules a stock predicate's inference would import, inference-cache clears, `Module.rare_nodes_recorded`
retirement); RecursionError headroom at materialisation depends on the access depth. Acceptance: the seven S024
lazy witnesses equal stock (they closed the earlier lookup-only form), 636 stdlib modules identical when fully
materialised.

## 2. Generated-source templates (`astroid/_source_templates.py`, builder `_data_build`)

When a brain builds the same generated text (namedtuple, enum, typing...) a third time, the freshly rebuilt tree
(before any caller, transform or inference sees it) is recorded as a flat plan holding no node or mutable
object; later builds of that text get brand-new node graphs from the plan, then the normal `_post_build`
(transforms with the live registry, tips, from-import locals, delayed assattr) runs on them. Nothing after the
rebuild is shared. Falls back to a fresh parse+rebuild for builder subclasses, a patched `ast.parse` /
`_parse_string` / rebuilder / `astroid.nodes`, texts that can warn while parsing, unknown value types, Python
>= 3.15. Ground truth: 548/548 planned texts from all seven phases identical to fresh builds before and after
transforms on 3.11–3.14. Contract (introspection only): fewer `compile` audit events; immutable atoms shared with
the plan; node `__init__`/`postinit` not re-run for re-issued trees.

## 3. Index scan respelling (`_lazy_body.py`)

`\bfor\b` respelled `f(?<!\wf)or\b` (identical matches and offsets by construction; 0 mismatches over 1,427
files). Scan cost 0.54 s → 0.04 s over the seven phases.
