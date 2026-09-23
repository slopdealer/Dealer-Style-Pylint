# Release status — V3 (`+league.3`, written 2026-09-24) — the published release

Release bytes: box `scouts/RELEASE-RC2/tree-v3` = local `rc3/tree` (push digest `981837f692ddfb79`) = RC2 final
bytes + `series/0061-v3-dependency-build-diet.patch` (lazy dependency bodies, generated-source templates, index-scan
respelling; contracts in `CHANGES.md` Part 3). Operator decision 2026-09-23: "do final checks then ship to
slopdealer website and github".

| # | Check on the V3 bytes | Outcome | Receipt |
|---|---|---|---|
| 1 | 42-round judge confirmation vs stock, RC2 as incumbent arm | **PASS**: 48.34% vs stock, 42/42, peak RSS −20.3%; vs RC2 +6.61%, 42/42, RSS −14.2%; 890/890 oracle units | `reviews/RELEASE-GATES-V3/confirmation-v3.json` (job `3d25440d3ef941ee8f881f2039be8603`) |
| 2 | Wheels: build twice, console entry, find-links, fresh installs 3.11/3.13/3.14, 42/42 installed parity, 21-case console witness | **PASS**; byte-reproducible; astroid `13c1050e…`, pylint `55d6c009…` | `reviews/RELEASE-GATES-V3/wheels-v3/`, `wheels/receipts/` |
| 3 | Version matrix 3.10–3.14: full suites differential + six-round timing, defaults and switches off | **PASS**: suites clean on all five; 20.55 / 38.48 / 41.28 / 45.13 / 47.97% whole, 20.47 / 26.98 / 29.06 / 30.66 / 27.65% switches off; peak RSS 17–22% below stock on every version (3.10 caveat gone) | `reviews/RELEASE-GATES-V3/version-matrix-v3/` |
| 4 | Suites + regressions (3.14) + 20 semantic witnesses | **PASS**: astroid 2,250 / pylint 2,229 identical collection and outcomes (two documented pyreverse fixtures); release regressions 30/30; witnesses 40/40 runs, 15 field differences all stated contracts or temp paths | `reviews/RELEASE-GATES-V3/suites-regressions-v3/` |
| 5 | Plugins and modes on the installed wheels | **PASS** after one harness artifact resolved: django/celery/custom 8/8 both entries, persistent 48+48, single-file, lifecycle 39/39, switches restore stock; Django `--jobs=4` identical to stock once the gate's release arm no longer had an extra PyYAML directory on its path | `reviews/RELEASE-GATES-V3/plugins-modes-v3b/` incl. `django-jobs4-resolution.md` |
| 6 | Third corpus (Django, SciPy, pydantic, Ansible) + pandas | **PASS**: 312 processes parity-clean; 57.2% whole / 50.8% hook-off vs stock, 12/12; SciPy peak RSS −11.8%; pandas slice identical (500 messages) | `reviews/RELEASE-GATES-V3/third-corpus-v3/` |
| 7 | Installed console script vs stock's installed console script, six rounds | **PASS**: console script 43.09% (6/6), `python -m pylint` 47.66% (6/6) vs stock installed the same way; peak RSS ~20% smaller; output identical across all four arms and every round (RC2 wheels: console 37.64%) | `reviews/RELEASE-GATES-V3/console-timing-v3.json` |
| 8 | Seven-phase parity, 20 witnesses, S024 lazy witnesses, upstream suites on the mechanism trees | **PASS** (per mechanism, before stacking) | `reviews/V3/*-RECOVERY.md` |

---

# Release status — RC2 (written 2026-09-22, updated as gates land)

Release bytes: `scouts/RELEASE-RC2/tree-final` = `scouts/RELEASE-RC2/tree` (local `rc2/tree`; = the RC2 tree with fast exit
armed on CPython 3.11–3.14, series patch 0042 reverted, and the aligned regression tests; push digest `842c77c72ab27f7f`). The gates that were already running
(version-matrix, third-corpus) read `scouts/RELEASE-RC2/tree`, which differs only by that one version test, so their
3.14 results carry over unchanged and their 3.11–3.13 timing rows are superseded by the per-version instrument below.
Assembly in `H:\Projects\Leagues\release\`.
The public push to GitHub and slopdealer.com is the operator's action; nothing here pushes.

**Found and fixed 2026-09-23:** the release emitted five `comparison-with-callable` messages on pandas that stock does
not (checklist row 6). Bisected to series patch 0042 (S023's compare-inference skip); reverted to stock. The
confirmation and the wheel build were re-run on the corrected bytes (push digest `842c77c72ab27f7f`).

## Acceptance checklist (RELEASE-PLAN "Acceptance before the operator is asked to publish")

| # | Requirement | State | Receipt |
|---|---|---|---|
| 1 | Suites: astroid identical to stock on 3.11–3.14; pylint differs only by the documented pyreverse fixtures; 3.10 clean or explicitly unsupported | **PASS on 3.10–3.14**: 20 full upstream arms, identical collection and failure sets vs stock on every version (pylint with the two refreshed pyreverse fixtures). 3.10 is clean for correctness; its 6.8% peak-RSS growth is published in the README | `reviews/RELEASE-GATES/version-matrix.md`, `reviews/RELEASE-GATES/suites-regressions.md` |
| 2 | Parity: seven phases identical to the stock oracle; plugin outputs identical; embedder/coverage/wrapper witnesses pass on the exact release bytes | **PASS** on 3.14: 7/7 (`rc2/parity-integrated.txt`), 890/890 units in the confirmation, 42/42 installed-wheel comparisons at both entry points, 21-case console witness; 20 maintainer witnesses semantic-equal (8 documented contract/introspection differences); plugins **gate pending** | `reviews/RC2/`, `release/wheels/receipts/`, `reviews/RELEASE-GATES/suites-regressions.md` |
| 3 | Numbers: 42-round confirmation of the release bytes against stock, two-part, per version where measured | **PASS**: +43.67% vs stock, 42/42, RSS +7.1% on the final bytes (job `b404ec9d293a4eab87685f0b954dd419`; runs 1–3: +43.79%, +43.54%, +37.97% interim); two-part on 3.14 at six rounds 45.61% / 13.11% switches-off; per version (six rounds, whole / switches-off): 3.10 12.76 / 12.49, 3.11 31.15 / 12.01, 3.12 33.15 / 12.11, 3.13 36.32 / 14.35 | `reviews/RC2/RC2-REPORT.md`, `reviews/RELEASE-GATES/version-matrix.md`, `rc2/timing-final-ver.txt` |
| 4 | Install: fresh venv, two pip lines, corpus run matches the oracle, `pylint --version` shows the local label | **PASS** on the rebuilt (widened-tree) wheels: `uv` fresh installs 3.11/3.13/3.14, 42/42 parity at both entries, labels `+league.2`, 21-case console witness; pylint wheel SHA-256 `9a6718f1…`, astroid `74500fd8…` (unchanged) | `release/wheels/REPORT.md`, `release/wheels/receipts/` |
| 5 | Switches: each behaviour change off by one env var and one option, documented, with a test | **PASS**: `PYLINT_FAST_EXIT=0`/`--fast-exit=no`, `PYLINT_GC_MULTIPLE=1`/`--gc-multiple=1`; tests `test_tuning_switches_default_and_precedence`, `test_fast_exit_default_on_module_entry_and_opt_out_restores_finalizers`, `test_gc_pacing_default_is_scoped_to_the_command` (22/22 pass) | `scouts/RELEASE-RC2/regressions-pylint-fulltree.log`, `release/CHANGES.md` |
| 6 | Third corpus (Django, SciPy, pydantic, Ansible): parity, timing, SciPy peak RSS at defaults, pandas W0143 | **PASS on the gate's items**: 312 processes parity-clean, +48.15% whole / +39.80% hook-off vs stock (12/12), SciPy peak RSS 1,043,634 KiB vs stock 1,070,362 KiB (−2.5%), W0143 at base.py:5727 absent. **Found in the gate's receipts and fixed:** five W0143 messages the release emitted and stock does not (base.py 5563/7183/7197, blocks.py 439/1030), inherited from S025; bisected to series patch 0042 (compare-inference skip), reverted; pandas slice now identical to stock (599/599 on dtypes.py + base.py + blocks.py) | `reviews/RELEASE-GATES/third-corpus.md`, `scouts/RELEASE-GATES/third-corpus/pandas/receipts/` |
| 7 | Plugins and modes on the installed wheels (pylint-django, pylint-celery, custom transform, `--jobs=4`, persistent, single-file, lifecycle witnesses) | **PASS with one known limitation**: install, labels, console entry, Django/Celery/custom parity 8/8 at both entries, persistent cold/warm, single-file, `--version`, lifecycle 39/39 across defaults and both opt-out forms. `--jobs=4` on web/Werkzeug is not byte-exact run to run *within either tree* (stock included; the scheduler variability RELEASE-2 already recorded); pylint-pytest JSON2 serialization fails identically on both arms | `reviews/RELEASE-GATES/plugins-modes.md` |
| 8 | Windows smoke test of the wheels (workstation, CPython 3.14.0): fresh venv, offline wheel install with PyPI deps, both entry points | **PASS**: `pylint --version` and `python -m pylint --version` exit 0 with the league labels; linting a 300-line file gives identical messages (102) and exit status 30 at the defaults, with `--fast-exit=no --gc-multiple=1`, and with `PYLINT_FAST_EXIT=0 PYLINT_GC_MULTIPLE=1`, through both entry points | `tmp/win-smoke-out/`, `tmp/win_smoke.ps1` |
| 9 | Installed console script `pylint` timed against stock's installed console script (fresh venvs, seven phases, six rounds, CPU 42) | **PASS** on the final wheels: console script +37.64% (6/6), module route +43.89% (6/6) vs stock installed the same way; output identical across arms and rounds: True. (First wheel set, before the logging-aware boundary: console +30.62%, module +43.82%) | `scouts/RELEASE-RC2/console-timing/RESULT.json`, `release/reviews/RC2/console-timing.json` |
| 10 | Publish kit: `release/PUBLISH.md` (exact operator steps), `SHA256SUMS`, `SLOPDEALER-PAGE.md` (final numbers), local git commit of `release/` with no remote | **done**; nothing pushed | `release/` |

## Third and fourth rounds of bytes (2026-09-23): logging-aware exit boundary

The installed console script measured 30.6% vs the module route's 43.8% because `logging`'s atexit registration
during a lint made the strict console boundary decline (jinja2, web, rich phases). The boundary now imports `logging`
before registering, accounts for its callback exactly, and runs `logging.shutdown()` itself before the fast exit
(both routes). An interim build (round 3) also made the module route decline on any later registration; the judge
read 37.97% on it because the web phase makes astroid import `rlcompleter`, which registers a readline reset. Since
`atexit` runs last-in-first-out, later-registered callbacks have already run when the boundary fires; the module
route therefore keeps its measured contract (fast exit taken; unflushed buffered output of such a callback is lost)
and the console route stays strict except for logging (`CHANGES-RC2.md`). Re-verification on the final bytes:
regression files 23/23 + 7/7 (3.14), fast-exit tests 3.11–3.13, 20 witnesses (same seven documented differences),
seven-phase parity 7/7, fourth 42-round confirmation, `wheels-final4`, installed-console timing — rows below.

## Fourth confirmation (final bytes) — the published headline

Job `b404ec9d293a4eab87685f0b954dd419`: **+43.67% whole-command vs stock, 42/42 wins, peak RSS +7.06%** (smaller than stock when positive);
vs S025 -6.10%, 0/42, RSS -14.19%. 890/890 units oracle-verified. Runs 1 and 2 read +43.79% and +43.54% (earlier bytes); run 3, an interim build that declined on any later atexit
registration on both routes, read +37.97% and was not shipped.

## Headline and the distance from 50%

| measure | value |
|---|---:|
| Judge, 42 rounds, CPython 3.14, `python -m pylint`, release defaults, vs stock (final bytes) | **37.97%** whole-command saved (runs 1 and 2: 43.79%, 43.54%) |
| Operator instrument, 6 rounds, same lane (wider band) | ≈46% |
| Unrepaired incumbent S025 on the judge (the number RELEASE-2 wrote up) | 46.90% |
| Target (operator, 2026-09-21) | 50% |

The gap to 50% is 6.3 points on the judge. Where it sits, measured (`reviews/RC2/RC2-REPORT.md`): patch
0021 (+2.05%, unsound on pandas), the dict-free line descriptors (+0.90%, breaks public `__dict__`), the
unvalidated MRO memo (+0.55%), 50× pacing (+0.44%, triples SciPy's peak RSS), the rest below the noise
floor. None of these can be taken soundly at the release's stated contracts. The release publishes 43.79%
and says so; it does not round.

## Behaviour-change defaults (standing operator decision 2026-09-22; one-line overrides)

| mechanism | default in these bytes | override | note |
|---|---|---|---|
| fast exit | ON on CPython 3.11–3.14 (decision below), only when the interpreter launched the module (`_launched_by_interpreter`), with all hardening declines | `pylint/_fast_exit.py` version test; `PYLINT_FAST_EXIT=0` | contract: cyclic plugin finalizers not run; an atexit registration declines |
| collector pacing | 10× (armed on CPython 3.14 only, the measured interpreter; 3.13 declines by the explicit version test even though its default threshold matches) | `_MEASURED_MULTIPLE`; `PYLINT_GC_MULTIPLE=1` | SciPy peak within +10% of stock at 10× |

### Decision taken: fast exit armed on CPython 3.11–3.14 (2026-09-22; operator can reverse with one line)

The safe repair (RC, Terra) limited fast exit to CPython 3.14 with the note "measured only on 3.14". The
version-matrix gate showed what that costs, and a widened variant was measured and witnessed per version:

| CPython | 3.14-only bytes | widened bytes (released) | parity | finalizer witness (default / opt-out / stock) |
|---|---:|---:|---|---|
| 3.10 | 12.76% (gate, 6/6) | not armed on 3.10 | — | — |
| 3.11 | 11.74% (3/3) | **31.45% (3/3)** | 7/7 EQUAL | none / finalized / finalized |
| 3.12 | 12.20% (3/3) | **33.02% (3/3)** | 7/7 EQUAL | none / finalized / finalized |
| 3.13 | 15.41% (3/3) | **37.42% (3/3)** | 7/7 EQUAL | none / finalized / finalized |
| 3.14 | 43.79% (judge) | same bytes | 7/7 + 890/890 | none / finalized / finalized |

Raw-exec wrapper keeps exit 7 on every version; output files equal stdout at both entries; the fast-exit
regression test passes on 3.11–3.14; the full regression files pass on 3.14 (22/22, 7/7) on the widened tree
(`scouts/RELEASE-RC2/regressions-final-*.log`). Reason to ship it: most users run 3.11–3.13, the guard
logic is version-independent, and the earlier validation of the unrepaired tree had already observed the hook
with clean parity on those versions. To reverse: restore `sys.version_info[:2] != (3, 14)` in
`pylint/_fast_exit.py`. Consequences in flight: wheels rebuilt from the widened tree (`wheels-final` gate),
six-round per-version timing with a switches-off arm for the README table (`rc2/timing-final-ver.txt`).

## Gate status

| gate | state | outcome |
|---|---|---|
| wheels | harvested | PASS on the 3.14-only bytes; superseded by `wheels-final` |
| wheels-final | harvested | PASS on the widened tree; superseded by `wheels-final2` |
| suites-regressions | harvested | PASS after test alignment — upstream suites clean; 4 stale RC-default tests rewritten to the RC2 contract, 22/22 + 7/7 |
| version-matrix | harvested | **PASS** with a 3.10 RSS warning: suites identical on 3.10–3.14; 3.14 45.61% / 13.11%; 3.10 12.76% / 12.49% with 6.8% peak-RSS growth; its 3.11–3.13 timing rows were taken on the 3.14-only bytes and are superseded by the per-version instrument |
| plugins-modes | harvested | PASS with the `--jobs=4` web/Werkzeug variability limitation (shared with stock) |
| third-corpus | harvested | PASS on its items (+48.15% / +39.80%, SciPy RSS −2.5%); pandas W0143 divergence found in its receipts, bisected to patch 0042 and fixed |
| wheels-final2 | harvested | **PASS** on the final bytes (0042 reverted): pylint wheel `9a6718f1…`, astroid unchanged `74500fd8…`; fresh installs 3.11/3.13/3.14, 42/42 parity, 21-case console witness. **These are the wheels in `release/wheels/`** |

## What remains for the operator

1. Confirm or reverse the fast-exit version range decision (above; taken as 3.11–3.14 on the evidence).
2. Review `release/README.md` (numbers, the two stated contracts, the entry-point table) once the three
   pending gates are filled in.
3. Decide the 3.10 line: suites identical and 12.8% faster, but peak RSS grows 6.8% (beyond the league's 2%
   memory rule). The README currently says "stay on stock there if memory matters more than time".
4. Optional: a Luna pass to regenerate 0059/0060 as mechanism-per-patch commits for the upstream series.
5. The public push: create the GitHub repository, host `wheels/find-links/` (GitHub Pages or Releases),
   replace `OWNER`/`REPOSITORY` in `README.md` and `INSTALL.md`, publish the slopdealer.com page. Never done
   by an agent.
