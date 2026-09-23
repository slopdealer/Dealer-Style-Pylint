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
