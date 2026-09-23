# RC2 — the release-candidate recovery (Opus subagents + operator, 2026-09-22)

## Outcome

The release-candidate tree (`scouts/RELEASE-RC2/tree`, local `rc2/tree`) keeps every soundness repair of the
safe pass (RC) and recovers about half of the speed RC gave up. On the judge's seven phases, six paired
rounds, `python -m pylint`, one CPU (42), identical release defaults on both trees (fast exit on, 10× pacing):

| arm | summed median | vs RC | wins |
|---|---:|---:|---:|
| RC (safe tree) | 25.458 s | — | — |
| **RC2** | **24.056 s** | **+5.50%** | 6/6 |
| RC2 again (null) | 24.015 s | +5.55% | 6/6 |
| S025 (unrepaired incumbent) | 22.597 s | +11.21% | 6/6 |

RC2 is 5.5% faster than RC (the null agrees to 0.05 pp) and 6.1% slower than S025. Against pinned stock on
the same lane (44.4 s) that is roughly 46% whole-command saved for `-m pylint`; the judge's 42-round
confirmation (promotion mode, S025 as the incumbent arm) is the official figure — see the table at the end.

Per phase vs RC: startup +9.3, werkzeug +5.7, jinja2 +5.8, click +5.5, web +5.7, rich +4.1, click-ext +5.1.

## What was recovered, and how (details and contracts in `CHANGES-RC2.md`)

| mechanism | agent | verdict | measured |
|---|---|---|---|
| Rare-node module summaries (exact-identity provenance, `None`-return retire, `isinstance` recorder) + Fixme hoist under exact type | D | **shipped** | +4.66% vs RC (6 rounds, null +4.66%) |
| Context-free MRO memo, validating its inputs on every hit; exception-subclass answer derived from it | A | **shipped** | +0.55% vs RC (6 rounds; null-consistent) |
| Fast-exit ownership guard: decline unless the interpreter itself launched the module (`_launched_by_interpreter`) | operator | **shipped** | raw-exec wrapper keeps exit 7 like stock; `-m` still fast |
| Annotation-name memo (exact post-bootstrap provenance + bucket generation) | C | parked | +0.26% vs null +0.20%; corpus barely exercises it |
| Line-number descriptors (slot-backed, stock-equal on value fields) | B | parked (re-timed below) | +0.66% vs null +0.44% on 6 rounds |
| Inference-cache class attribute (dill-safe) | operator | parked | +0.04% vs null +0.21% |
| Patch 0021 (S015 protocol-return inference) | D | left out | false positive on pandas comes from an inference-cache side effect; no cheap sound form |

## Soundness

- All 20 reviewer witnesses run on stock and RC2: every semantic field equal. Introspection or stated-contract
  differences only: `cache_present` (mro memo present in `__dict__`), the private chain-cut counter, one extra
  frame of path-restore headroom (a one-way widening), the filesystem-epoch caches (RC's contract), a raw
  `_thread` observing the 10× threshold (pacing contract), and `-m pylint` not running cyclic plugin finalizers
  (fast-exit contract; an atexit registration makes it decline).
- Seven-phase normalized JSON2 parity against a fresh stock oracle: 7/7 EQUAL (`rc2/parity-integrated.txt`).
- Upstream suites, plugin matrix, version matrix, third corpus and the regression tests are re-run by the
  gate agents on these exact bytes (`scouts/RELEASE-GATES/`).
- Suites gate (Luna, 2026-09-22): upstream astroid and pylint suites identical to stock after normalisation apart
  from the two documented pyreverse fixture drifts; 40/40 witness subprocesses under contract. It failed four of
  the 29 release regression tests because they still asserted RC's opt-in defaults (`(False, 1)`, unpaced raw
  thread, `-m pylint` finalizers). Those four tests were rewritten to the RC2 contract (defaults `(True, 10)`,
  pacing scoped to the command and visible to a raw thread for its duration, `-m pylint` finalizers not run under
  fast exit and restored by `PYLINT_FAST_EXIT=0`, invalid values fall to stock) and re-run: pylint 22/22, astroid
  7/7 (`scouts/RELEASE-RC2/regressions-*.log`). Tests only; package bytes unchanged (tree digest incl. tests
  `709c85242ed8dc20`).

## Where the remaining 6.1% to S025 sits (bisect on werkzeug/web/rich, 3 rounds; single S025 files restored, measurement only)

| restored file | gain vs RC2 | meaning |
|---|---:|---|
| `special_methods_checker.py` (patch 0021) | +2.05% | the largest known remainder; unsound as it stood (pandas false positive) |
| node descriptors (`node_ng.py`, `_base_nodes.py`, `node_classes.py`) | +0.90% | B's sound slot form is re-timed on these phases below |
| `scoped_nodes.py` (unvalidated memo + sibling-init memo) | +0.55% | the validation cost of the sound memo |
| `variables.py` (annotation memo, M001 form) | +0.19% | noise-level |
| `context.py`, unicode/misc/format | ≤0.1% | noise |
| unexplained after the above | ≈2.4% | second bisect: transforms provenance cost, 10× vs 50× pacing |

Second bisect (same phases, 3 rounds, vs RC2):

| variant | gain vs RC2 | meaning |
|---|---:|---|
| B's sound slot-backed descriptors | −0.13% | no gain; the +0.90% above is the S025 form's dict-free aliasing, which the witness forbids; parked stands |
| S025's `transforms.py` (no provenance test) | +0.56% | the cost of D's per-callback identity test; addressed by a per-bucket cached verdict (`_bucket_all_bundled`), measured below |
| RC2 with `PYLINT_GC_MULTIPLE=50` | +0.44% (peak HWM 230 MB vs 249 MB on these phases) | 50× is faster and lighter on these three phases but triples SciPy's peak; the 10× default stands under the memory policy |

Per-bucket cached provenance verdict (`_bucket_all_bundled`): witnesses equal stock, timing −0.03% vs a +0.07% null — the per-callback identity test is not where the 0.56% sits; reverted, the tree keeps D's form. The remainder is attributed to interactions and noise; no further sound lever above the noise floor was found on this corpus.


## Confirmation (judge, promotion mode, 42 rounds, RC2 vs S025 as incumbent, vs stock)

Fourth confirmation, the published one (final bytes: fast exit 3.11–3.14, series patch 0042 reverted, logging-aware exit
boundary with the module route's later-registration behaviour restored): judge run `b404ec9d293a4eab87685f0b954dd419`, 2026-09-22T18:03–19:11 UTC, seven phases, `python -m pylint`, promotion
mode (S025 as the incumbent arm, fresh stock arm), 42 paired rounds, 890/890 units oracle-verified on every
arm, candidate compatibility tests passed. Medians: stock 44.382 s /
261.5 MB, S025 23.565 s / 212.8 MB, release 25.003 s / 243.1 MB.

| comparison | time saved | runtime wins | peak RSS | judge eligibility |
|---|---:|---:|---:|---|
| release vs stock | **+43.67%** | 42/42 | +7.06% (positive = smaller than stock) | would pass every rule |
| release vs S025 (incumbent) | -6.10% | 0/42 | -14.19% | not a promotion (S025 is the unrepaired 50× tree) |

Earlier runs on earlier bytes: run 1 (job `6b48d6ca…`, 3.14-only fast exit, with 0042) +43.79% / 42/42 / RSS +6.89%;
run 2 (job `8e566d66…`, widened, 0042 reverted) +43.54% / 42/42 / RSS +7.09%; run 3 (job `c3d07b58…`, interim build declining on
any later atexit registration on both routes) +37.97% / 42/42 / RSS +7.02% — the web phase's `rlcompleter` registration cost it the fast exit.

## Gates on these bytes (2026-09-22/23) and the pandas W0143 divergence

All six gate runs are harvested (`reviews/RELEASE-GATES/`): wheels (twice; the second on the widened tree), suites and
regressions, version matrix (3.10–3.14 suites identical; 3.10 peak RSS +6.8%), plugins and modes (39/39 lifecycle cells;
`--jobs=4` web/Werkzeug run-to-run variability shared with stock), third corpus (+48.15% / +39.80% vs stock, SciPy RSS
−2.5%). Fast exit was widened to CPython 3.11–3.14 after per-version parity and finalizer witnesses (see CHANGES-RC2).

Resolved: on `pandas/core` the release emitted five W0143 `comparison-with-callable` messages stock does not
(`indexes/base.py` 5563/7183/7197, `internals/blocks.py` 439/1030), inherited from S025. Bisect over the 58-patch
series: series patch 0042 (S023's skip of the unread Compare inference in `_check_using_constant_test`). Reverted to
stock; pandas slice identical to stock afterwards, seven-phase parity 7/7, regression files 22/22 + 7/7. Confirmation
and wheels re-run on the corrected bytes (see the confirmation section for the final figure). Details and the lesson in
`CHANGES-RC2.md`.

## Installed console script vs stock (fresh venvs, 2026-09-23)

Installed wheels in fresh venvs (stock installed from the pinned upstream trees), six paired seven-phase rounds, CPU 42, output identical across all four arms and every round: yes

| entry point (installed) | stock median | league median | saved | wins | peak RSS vs stock |
|---|---:|---:|---:|---:|---:|
| `pylint` console script | 42.656 s | 29.603 s | **30.62%** | 6/6 | +6.8% smaller |
| `python -m pylint` | 42.678 s | 23.986 s | **43.82%** | 6/6 | +7.0% smaller |

## Console-script gap closed: logging-aware exit boundary (2026-09-23)

The first installed-wheel timing gave the console script 30.6% vs the module route's 43.8% (`console-timing.json`,
first run). Bisected per phase and by witness to `logging`'s atexit registration during the lint (jinja2, web,
rich): the strict console boundary declined on any later registration. Fixed on both routes as described in
`CHANGES-RC2.md` (eager, accounted `logging` import; explicit `logging.shutdown()` before the fast exit; later
registrations decline everywhere). Re-verified: regression files 23/23 + 7/7 on 3.14, fast-exit tests on
3.11–3.13; witnesses, parity, installed-console timing, wheels and the 42-round confirmation re-run on these bytes
(results below when in).

## Installed console script vs stock, final wheels (fresh venvs, 2026-09-23)

Installed wheels in fresh venvs (stock installed from the pinned upstream trees), six paired seven-phase rounds, CPU 42, output identical across all four arms and every round: yes

| entry point (installed) | stock median | league median | saved | wins | peak RSS vs stock |
|---|---:|---:|---:|---:|---:|
| `pylint` console script | 42.639 s | 26.588 s | **37.64%** | 6/6 | +6.8% smaller |
| `python -m pylint` | 42.735 s | 23.971 s | **43.89%** | 6/6 | +6.8% smaller |

First wheel set (before the logging-aware boundary): console +30.62%, module +43.82%.
