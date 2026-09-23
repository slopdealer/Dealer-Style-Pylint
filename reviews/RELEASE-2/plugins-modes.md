# RELEASE-2 plugins and modes qualification

## Outcome

**Parity and practical lifecycle behavior pass; BASE S025 is not yet publishable as the exact release tree.** Django, Celery, the custom transform/inference-tip plugin, persistent state, single-file use, and version output match pinned STOCK. `--jobs=4` retains the already-known within-tree output nondeterminism, with no S025-only pattern. All 13 externally observable boundary cells pass: coverage data is written, wrappers and embedders resume with the right status, the live thread completes, pytest-pylint and pre-commit complete, and both entries write complete equal JSON2 files.

The release-plan's stronger automatic-decline condition is **not met by the un-hardened S025 bytes**. The collector remains temporarily paced in coverage, returning-runpy, public `run_pylint`, pre-commit, and file-output shapes. More importantly, direct `python -m pylint` with a live non-daemon thread waits for the thread but then still takes the fast exit: the liveness result is safe, but interpreter finalization is skipped rather than the exit hook declining. S025 also has no opt-out switches and its ordinary console script still uses public `run_pylint`, so the exact hardened wheel must be tested again.

All timing percentages below are medians of paired per-round percentages; positive means BASE saved time or memory versus STOCK. Displayed seconds are medians of raw arm values and therefore need not algebraically reproduce the paired percentage. Long timings use **`python -m pylint`**. “Hook-off saved” is the same BASE bytes forced to normal interpreter finalization; it is the non-exit component comparator, not a direct in-linter clock. “Hook subtraction” is hook-off minus hook-on on the same bytes.

### Plugins

All three supported plugin cases have byte-identical JSON2 and identical exits for STOCK versus BASE in both the `pylint:run_pylint` console shape and `python -m pylint` preflight, then in all eight timed module-entry rounds.

| plugin case | exact JSON2 / exit | messages / exit | STOCK s | BASE s | whole saved | hook-off saved | hook subtraction | wins | RSS saved |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| pylint-django 2.8.0 / Django 6.1.1 | PASS 8/8 + both-entry preflight | 106 / 24 | 5.2994 | 2.2185 | **58.202%** | **22.332%** | 1.9062 s | 8/8 | 6.029% |
| pylint-celery 0.3 / Celery 5.6.3 | PASS 8/8 + both-entry preflight | 16 / 16 | 1.8964 | 0.9094 | **51.977%** | **14.187%** | 0.7175 s | 8/8 | 3.432% |
| custom transform + inference tip | PASS 8/8 + both-entry preflight | 8 / 28 | 0.2430 | 0.1817 | **25.161%** | +1.937% | 0.0566 s | 8/8 | **−0.531%** |
| pylint-pytest 2.0.0a1 | same crash on both entries and trees | no JSON / 1 | — | — | — | — | — | — | — |

The custom output contains exactly one `W9901` inference-tip witness and one `W9902` class-mutation witness. Its +1.94% hook-off timing is unresolved from noise: the identical-BASE wall control spans −2.33% to +0.58% (median −0.55%). Django and Celery remain materially faster under normal finalization. The separate `pylint-pytest` Pylint plugin still fails on both arms and entries while serializing JSON2 with `AttributeError: 'NoneType' object has no attribute 'name'`; this is shared breakage, not parity success.

### Parallel jobs

| `--jobs=4` target | rounds | STOCK s | BASE s | whole saved | hook-off saved | hook subtraction | wins | peak RSS saved | parity verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| seven-phase sum | 8 | 18.9691 | 15.8512 | **16.742%** | **15.293%** | 0.2658 s (8/8) | 8/8 | **8.013%** | exits pass; five canonical sets stable, web/Werkzeug vary |
| full Django 6.1.1 | 6 | 15.7976 | 13.1825 | **16.442%** | **16.812%** | 0.0460 s (4/6) | 6/6 | **10.460%** | canonical 6/6; raw R0801 excerpts vary |

Multiprocessing leaves little exit-hook benefit because worker teardown remains. The seven-phase subtraction is 0.266 s, 1.65% of hook-off BASE. The full-Django subtraction is unresolved: its identical-BASE wall control spans −2.93% to +1.11%, wider than the observed difference.

Every parallel run preserved its exit code. After the established normalization that removes only quoted source excerpts from `R0801`, startup, click, click-ext, jinja2, and rich each had one canonical set in every arm. Web had STOCK/BASE/hook-off/null canonical-set counts **3/4/4/3** and ten variable messages; Werkzeug had **1/2/2/2** and the known four variable `no-member` messages. STOCK happened to remain on one Werkzeug variant in this block, while RELEASE-1 observed both variants on STOCK. Full Django had one canonical set per arm. The raw `R0801` text also changed ordering/content on otherwise stable cases. This is output nondeterminism in both trees, not evidence that the diagnostics are byte-deterministic or that all paired web/Werkzeug runs match.

### Persistent mode

Six direct-module rounds per state sum separate fresh startup and web commands.

| `--persistent=yes` state | STOCK s | BASE s | whole saved | hook-off saved | hook subtraction | wins | peak RSS saved | parity |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| cold stats | 13.0770 | 6.3931 | **51.156%** | **25.265%** | 3.3759 s | 6/6 | **16.828%** | canonical 6/6 |
| dedicated-seed warm stats | 13.0899 | 6.3973 | **51.169%** | **25.390%** | 3.3656 s | 6/6 | **16.896%** | canonical 6/6 |

All 48 scored cold commands began empty and ended populated. All 48 scored warm commands began populated, and each input manifest exactly equals its dedicated seed command's output manifest. Startup is byte-identical across arms. Web messages, statistics, and exits match after the R0801-only normalization; raw quoted duplicate-code excerpts vary. Cold was run before warm, so their near-equal medians are descriptive and not a randomized claim about cache benefit.

### Single-file editor use and version

Each entry/case has 15 paired rounds—30 alternating STOCK/BASE executions as requested. The scratch console executable reproduces the pinned distribution's `pylint = pylint:run_pylint` entry and therefore has no S025 exit hook.

| command / entry | STOCK s | BASE s | whole saved | hook-off saved | wins | RSS saved | output |
|---|---:|---:|---:|---:|---:|---:|---|
| `pylint click/formatting.py` | 1.0038 | 0.8542 | **14.840%** | n/a | 15/15 | 4.494% | byte-identical 15/15 |
| `python -m pylint click/formatting.py` | 0.9993 | 0.5369 | **46.358%** | **15.037%** | 15/15 | 4.603% | byte-identical 15/15 |
| `pylint --version` | 0.08850 | 0.09013 | **−1.955%** | n/a | 1/15 | −0.768% | byte-identical 15/15 |
| `python -m pylint --version` | 0.08757 | 0.07703 | **11.977%** | **−2.019%** | 15/15 whole; 1/15 off | −0.502% | byte-identical 15/15 |

The module single-file hook subtraction is 0.3148 s; its +15.04% normal-finalization gain agrees with the +14.84% console result. For `--version`, the hook subtracts only 12.63 ms. Both normal-finalization shapes point slightly adverse, but the magnitude is inside their identity-null envelopes: console −2.45% to +2.93%, module −2.88% to +2.30%. Treat −1.955% as a directional tiny-command counter-result, not a stable component price.

### Lifecycle witness matrix

The table distinguishes externally correct behavior from whether S025 literally declined its behavior-changing mechanism. `active` means the young-generation threshold was observed at 100000 rather than the pinned 2000; all returning calls restored the exact `(2000, 10, 0)` tuple.

| witness | console entry | `python -m pylint` | observed pacing / exit path |
|---|---|---|---|
| Coverage 7.16.1 | **PASS** | **PASS** | active in both; normal finalization in both, so module hook declined; data files 126,976 / 131,072 bytes and JSON reports with 9,898 / 9,922 covered lines |
| returning `runpy` wrapper | **PASS** | **PASS** | active during both calls, restored afterward; both caught lint exit 0, continued, and preserved wrapper process exit 7 |
| embedder: `Run(exit=False)` | **PASS (API)** | n/a | pacing not armed; returned with `msg_status=16`; caller continued |
| embedder: public `run_pylint` | **PASS (API/console shape)** | n/a | active during call, restored afterward; `SystemExit(16)` caught; caller continued |
| live non-daemon thread | **PASS** | **PASS externally; literal exit decline FAIL** | pacing declined/default in both; thread completion present in both; module then fast-exited and skipped finalization |
| pytest-pylint 0.21.0 | **PASS (API)** | n/a | uses `Run(exit=False)`; default pacing, normal finalization, 3 tests passed under pytest 8.4.2 |
| pre-commit 4.6.2 local `language: system` hook | **PASS** | **PASS** | active in both; console finalized normally, process-owning module route fast-exited |
| `--output-format=json2:FILE` | **PASS** | **PASS** | active in both; console finalized, module fast-exited; both files are 835-byte, one-message JSON with identical SHA-256 `3e44659e…` |

**External behavior: PASS, 13/13 cells. Automatic-decline requirement on BASE: NOT MET.** Only four matrix cells observed default/not-armed collector behavior. Ten cells observed normal finalization or an unarmed hook; the important exception is the live-thread module cell. Process-owned pre-commit and output-file module invocations are expected candidates for the fast path, but coverage, returning wrappers, embedders, and live-thread shapes are the release-plan guard cases. Full raw argv, source origins, threshold observations, and receipt paths are in `witness-matrix.json`; the readable matrix is `WITNESS-MATRIX.md`.

The invocation shapes follow their primary documentation: Coverage defines `coverage run -m` as the Python-module form and writes a data file ([Coverage docs](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html)); `runpy.run_module` executes in the current process and returns module globals ([Python docs](https://docs.python.org/3/library/runpy.html)); pre-commit documents repository-local system executables and the current rename of `language: system` to `unsupported` ([pre-commit docs](https://pre-commit.com/#repository-local-hooks)); and Pylint documents `json2` plus `format:filename` routing ([Pylint docs](https://pylint.readthedocs.io/en/stable/user_guide/usage/output.html)). These links establish invocation semantics only; every verdict above comes from local receipts.

## Method

BASE is S025 and STOCK is pinned upstream. Initial and final runtime-package fingerprints are identical: STOCK `72b9923db0fd4061ff419f2ad61d3ce4c3207d55ed5cf6c5573abc65ed921e8b`; BASE `526bbd4f9249da07cd8307de74e029f730e65b3ddbb479a2ab4846d98dc74760`. No protected-tree file changed.

The runtime was pinned CPython 3.14.0 with the judge dependency directory, corpus, rcfile, deterministic environment, and one child command at a time on `taskset -c 54-59`. Parent `perf_counter_ns` supplied wall time. A 2 ms `/proc` sampler recorded root `VmHWM`, live process-tree `VmRSS`, and affinities; single-process results use the maximum of root HWM/tree RSS, while multiprocessing reports peak live tree RSS. The audit observed target affinity 54–59 in all 718 commands.

Long treatments had four balanced arms in rotated/reversed order: STOCK; BASE hook-on; the same BASE bytes with a pre-existing no-op atexit callback, making the hook decline; and a second hook-on BASE identity control. Every arm imported the same `sitecustomize`; only callback registration differed. Short console treatments used STOCK, BASE, and identical-BASE null because the console entry has no hook. Percentages were calculated within rounds and then medianed; wins are strict per-round wins.

Plugin venvs, projects, and target lists came from RELEASE-1. Persistent state used a distinct directory for every round/phase/arm. The jobs analysis compares exits, exact message multisets, and canonical sets; canonicalization changes only the unstable quoted lines of R0801. Boundary events were emitted by an executable Pylint plugin recording loaded BASE paths, affinity, GC threshold, and thread state. A global finalizer marker distinguishes normal finalization from `os._exit`; a separate thread marker proves the non-daemon thread completed.

Commands executed from this directory were:

```bash
PY=/opt/zkgolf/corpus/pylint-stock-comparison-20260909/python/cpython-3.14.0-linux-x86_64-gnu/bin/python3.14
taskset -c 54-59 "$PY" benchmark.py setup
taskset -c 54-59 "$PY" benchmark.py plugins
taskset -c 54-59 "$PY" benchmark.py jobs4
taskset -c 54-59 "$PY" benchmark.py persistent
taskset -c 54-59 "$PY" benchmark.py short
taskset -c 54-59 "$PY" benchmark.py consolidate
taskset -c 54-59 "$PY" analyze.py
taskset -c 54-59 "$PY" jobs4_variability.py
WITNESS_RUN_LABEL=final3 taskset -c 54-59 witness-venv/bin/python witness_runner.py
taskset -c 54-59 "$PY" evaluate_witnesses.py
taskset -c 54-59 "$PY" validate.py
taskset -c 54-59 "$PY" benchmark.py verify-sources
```

The witness runner's command shapes are `coverage run [script|-m pylint]`; `python runpy_wrapper.py [console|module] 7`; `python embedder.py`; both Pylint entries with `thread_site` imported before Pylint; `python -m pytest --pylint`; `pre-commit run pylint-[console|module] --all-files`; and both entries with `--output-format=json2:FILE`. `witness-matrix.json` records the exact absolute argv and stdout/stderr receipt for every cell.

The final validator independently reread all 718 indexed command records (650 timed), decompressed and rehashed every stdout, compared every consolidated row with its per-run JSON, verified all command/environment/source/affinity fields and arm balance, and checked the persistent and witness matrices. It passed with zero errors over 2,154 measurement receipt files; receipt-manifest SHA-256 is `04303400d1292de9b237b2372f82d2d35e0bc055d2a1bcf25a5d403b7cb47f30`.

## Receipts

- `analysis.json` — all paired values, raw medians, wins, null ranges, parity, and persistent-state checks.
- `runs.json` and `receipts/` — consolidated metadata plus gzip stdout, stderr, wall/RSS, environment, and per-command JSON for 718 commands.
- `jobs4-variability.json` — per-arm canonical-set counts and all variable messages/frequencies.
- `WITNESS-MATRIX.md`, `witness-matrix.json`, `witness-results.json`, and `witness-runs/final3/` — readable verdict, exact commands, evaluator inputs, output/data files, and raw streams.
- `benchmark.py`, `analyze.py`, `jobs4_variability.py`, `witness_runner.py`, `evaluate_witnesses.py`, `validate.py`, `boundary_plugin.py`, `toggle_site/`, `thread_site/`, and `witnesses/` — executable harness and witnesses.
- `validation.json` — zero-error receipt/run-count/arm/affinity/state/witness audit.
- `environment.json` and `source-identity-final.json` — dependency versions, entry definitions, source manifests, and unchanged final hashes.
- `STATUS.md` — timestamped run ledger. RELEASE-1 inputs reused without retiming old results: `../../RELEASE-1/plugins/` and `../../RELEASE-1/parallel-and-modes/`.

## What remains untested

The eventual hardened/wheel bytes, its process-owning installed console entry, its env/CLI opt-outs, and its repaired automatic-decline guards do not exist in BASE and therefore remain untested; acceptance requires rerunning this matrix on those exact bytes. Persistent timing covers startup+web rather than all seven phases; parallel timing covers `jobs=4`, not every job count. Plugin versions beyond the recorded environment were not swept. `pytest-pylint` 0.21.0 failed to register under the initially installed pytest 9.1.1, so its successful lifecycle witness uses scratch-only pytest 8.4.2; compatibility with pytest 9 remains untested. Cross-version runtime coverage belongs to the version-matrix area.

## Release action

Do not publish S025 unchanged: carry its parity and measured gains forward, add the two explicit opt-outs plus true coverage/embedder/wrapper/live-thread declines and the process-owning wheel console route, then rerun this exact matrix on the built release artifacts.
