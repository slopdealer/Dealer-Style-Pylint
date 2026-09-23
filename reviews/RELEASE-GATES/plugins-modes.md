# Release-gate plugins/modes report

## Outcome

**FAIL under the strict exact-parity acceptance: the installed-wheel release passes every plugin,
persistent, single-file/version, switch, lifecycle, receipt-integrity, and stable jobs=4 check, but the
jobs=4 web/Werkzeug phases remain scheduler-nondeterministic and do not match stock canonically on every
paired process.** This is the same shared within-tree behavior seen in RELEASE-2, not a wheel-only crash;
it is retained as a failure rather than normalized away. All raw receipts and the reproducer are present.

Acceptance items:

- **PASS — exact wheel install/version/console route.** Fresh `release-venv`; hashes and `+league.2`
  metadata recorded in `environment.json`; `pylint` targets `pylint._console:_run_pylint_console`.
- **PASS — plugins.** Django, Celery, and custom transform+tip parity at both entries and 8/8 timed
  rounds; the known `pylint-pytest` failure is identical on both arms.
- **FAIL — strict `--jobs=4` seven-phase exact parity.** Startup, click, click-ext, jinja2, rich, and
  full Django pass; web/Werkzeug have shared variable canonical sets, detailed below.
- **PASS — persistent mode.** Cold/warm state manifests and normalized parity pass.
- **PASS — single-file and version.** 15 alternating rounds per case/entry; all outputs exact; version
  output carries the local label.
- **PASS — lifecycle and switches.** 39/39 cells across defaults, CLI-off, and env-off.
- **PASS — receipts/scope.** Validator: 714 rows, 650 timed, zero errors; all observed workload
  affinity is `[48,49,50,51]`; source and wheel hashes are unchanged.

## Scope and acceptance items

This gate must run on the wheels in `../wheels/dist/`, installed in a fresh venv, and cover:

- pylint-django, pylint-celery, and the custom transform+tip plugin at both entry points;
- `--jobs=4` over seven phases (8 rounds) and Django;
- `--persistent=yes`;
- single-file use (30 alternating executions);
- `pylint --version`;
- the full lifecycle witness matrix at release defaults and with both switches off;
- parity normalization that drops only quoted source lines of `R0801`.

Required artifacts: `WITNESS-MATRIX.md`, `runs.json`, this report, and `POST.txt`, plus the harness-named
receipts. Execution is restricted to CPUs 48–51 and writes only in this directory.

## Initial contracts

RC2 documents fast exit ON by default with automatic declines for coverage/previous atexit callbacks,
wrappers and embedders, live non-daemon threads, unsafe output/stream cases, and non-owned module frames;
`--fast-exit=no` and `PYLINT_FAST_EXIT=0` force ordinary finalization. GC pacing is 10× by default;
`--gc-multiple=1` and `PYLINT_GC_MULTIPLE=1` restore the interpreter default, with a conservative
thread preflight. The fast-exit cyclic-finalizer limitation is a stated contract.

## Prior evidence

RELEASE-2 found external behavior pass but the S025 literal automatic-decline gate failed for the live
thread and several wrapper/coverage shapes. Those results are historical only; this gate must replace
them with exact installed RC2 wheel bytes.

## Current gate results

### Lifecycle matrix — PASS

`evaluate_wheels.py` reports **PASS, 39/39 evaluated cells** across the release defaults, CLI switches
off (`--fast-exit=no --gc-multiple=1`), and environment switches off (`PYLINT_FAST_EXIT=0`,
`PYLINT_GC_MULTIPLE=1`). Both installed entries are exercised for coverage, returning `runpy`, live
thread, pre-commit, and `json2:FILE`; the API cells cover `Run(exit=False)`, public `run_pylint`, and
pytest-pylint. Raw receipts are under `witness-runs/{defaults,cli-off,env-off}/`; the readable matrix is
`WITNESS-MATRIX.md` and the machine matrix is `witness-matrix.json`.

Default event observations are the expected RC2 contract: GC threshold 20,000 (10×) for coverage/runpy,
public `run_pylint`, pre-commit, and output-file process shapes; threshold 2,000 for `Run(exit=False)`,
pytest-pylint, and live-thread entries. Coverage/runpy/API/thread/output guard cases preserve normal
finalization where the caller owns the process. Both off modes observe `(2000, 10, 0)` everywhere and
preserve finalization. All events report installed `+league.2` package paths and affinity `[48,49,50,51]`.

### Plugins — PASS

The installed wheel and pinned stock tree were compared at both entry points in 16 preflights, then in
eight rotated paired module rounds for each supported plugin. Canonical JSON2 and exits match stock in all
8/8 rounds for Django, Celery, and the custom transform+inference-tip plugin. The prior known
`pylint-pytest` 2.0.0a1 serialization failure remains shared: both entries return 1 with no JSON.

| plugin | stock median s | release median s | whole saved | switch-off median s | switch-off saved | wins | parity |
|---|---:|---:|---:|---:|---:|---:|---|
| pylint-django / Django 6.1.1 | 5.2953 | 2.3647 | **55.444%** | 4.4957 | **15.043%** | 8/8 | 8/8 |
| pylint-celery / Celery 5.6.3 | 1.8928 | 0.9022 | **52.217%** | 1.6978 | **10.152%** | 8/8 | 8/8 |
| custom transform + inference tip | 0.2430 | 0.1787 | **26.493%** | 0.2453 | **−0.777%** | 8/8 | 8/8 |

Timing and parity receipts are in `runs.jsonl`/`runs.json` and `analysis.json`; the exact wheel hashes and
source identities are in `environment.json`.

### `--jobs=4` — FAIL for strict exact parity; practical execution PASS

The required seven phases completed **8 paired rounds** (224 commands), and full Django completed **6
paired rounds** (24 commands). Seven-phase medians are computed over per-round sums; RSS uses the peak
phase value per round.

| target | stock median s | release median s | whole saved | switch-off saved | wins | RSS saved | parity |
|---|---:|---:|---:|---:|---:|---:|---|
| seven-phase sum | 19.6359 | 17.0539 | **13.349%** | **11.263%** | 8/8 | **5.047%** | stable five phases exact; web/Werkzeug variable in all arms |
| full Django | 17.0934 | 14.5037 | **14.184%** | **14.315%** | 6/6 | **4.890%** | exits/canonical Django 6/6; raw R0801/order variation only in normal source excerpts |

For seven phases, startup, click, click-ext, jinja2, and rich have one canonical set in every arm and
match stock exactly after the mandated R0801 normalization. Web has stock/base/base-off/base-null
canonical-set counts 5/2/3/3 and 10 variable messages; Werkzeug has 2/2/2/2 and 4 variable messages.
The variable set is shared scheduler/corpus behavior (the only stock-only union message observed was the
known `urllib3/contrib/socks.py` R0901 variant); it is retained rather than normalized away. Full-Django
canonical sets are stable and exits match in all 6/6 rounds. See `jobs4-variability.json`, `runs.json`,
and `analysis.json`.

The strict failure reproduces with:

```bash
PY=/opt/zkgolf/corpus/pylint-stock-comparison-20260909/python/cpython-3.14.0-linux-x86_64-gnu/bin/python3.14
systemd-run --scope --quiet --slice=-.slice --property=AllowedCPUs=48-51 \
  /usr/bin/taskset -c 48-51 "$PY" benchmark.py jobs4
systemd-run --scope --quiet --slice=-.slice --property=AllowedCPUs=48-51 \
  /usr/bin/taskset -c 48-51 "$PY" jobs4_variability.py
```

`jobs4-variability.json` shows web canonical-set counts stock/base/base-off/base-null `5/2/3/3` and
Werkzeug `2/2/2/2`; the stable five phases are one set in every arm. This area cannot claim the plan's
literal “everything else exact” criterion for those two jobs=4 targets, although no release-only
diagnostic pattern or exit mismatch was observed.

### Persistent mode — PASS

Cold and dedicated-seed warm each have 6 rounds over startup+web, 48 timed rows plus 48 warm seed rows.
Cold state checks are 48/48 empty-before and populated-after; warm checks are 48/48 populated-before and
seed-manifest-equal. Normalized parity is 6/6 for both phases and all three release arms in each state.

| state | stock median s | release median s | whole saved | switch-off saved | wins | RSS saved |
|---|---:|---:|---:|---:|---:|---:|
| cold | 13.1107 | 6.7946 | **48.328%** | **14.420%** | 6/6 | **6.552%** |
| warm | 13.0883 | 6.7977 | **48.066%** | **14.618%** | 6/6 | **6.600%** |

### Single-file and version — PASS

Each case/entry has 15 paired rounds (30 alternating executions). JSON2 output and exits are exact 15/15
for stock versus release, including the console script.

| case / entry | stock median s | release median s | whole saved | switch-off saved | wins |
|---|---:|---:|---:|---:|---:|
| single-file / console | 0.9994 | 0.5662 | **43.233%** | n/a | 15/15 |
| single-file / module | 1.0039 | 0.5369 | **46.521%** | **12.163%** | 15/15 |
| `--version` / console | 0.08828 | 0.10677 | **−20.671%** | n/a | 0/15 |
| `--version` / module | 0.08742 | 0.07610 | **13.371%** | **−1.437%** | 15/15 |

The console version counter-result is a tiny-command launcher cost; all 30 version outputs are byte-identical
within stock/release pairs and report `pylint 4.1.0.dev0+league.2` / `astroid 4.4.0.dev0+league.2`.

## Exact installed artifacts and method

Wheel SHA-256: astroid `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75`, pylint
`d765b5f9026520ce80f80b374412997134f248be3827481d197d739895effd49`. The fresh venv installed both with
`pip --no-index --no-deps`; runtime dependencies came from the pinned `linux-deps` directory and the
reused plugin/witness environments. No protected tree or `evidence/` file was modified.

All commands used pinned CPython 3.14, the league rcfile/corpus, `PYTHONHASHSEED=0`, `PYTHONNOUSERSITE=1`,
`PYTHONUTF8=1`, and one child at a time. Because the session user slice excludes 48–53, each workload was
launched in a transient root slice explicitly constrained to `AllowedCPUs=48-51`, then through
`taskset -c 48-51`; every receipt records that exact affinity. Only quoted source lines in R0801 were
dropped for canonical comparisons.

## Receipts

- `environment.json`, `source-identity-final.json`, `runs.json`, `runs.jsonl`, `analysis.json` — hashes,
  commands, timings, parity fields, and source identities.
- `receipts/` and `run-state/` — compressed stdout, stderr, process/resource receipts, and persistent
  state manifests for all 714 benchmark rows.
- `jobs4-variability.json` — the retained web/Werkzeug nondeterminism evidence.
- `witness-runs/{defaults,cli-off,env-off}/`, `witness-matrix.json`, `WITNESS-MATRIX.md` — 39 lifecycle
  cells, raw events, coverage files/reports, wrapper/API/thread/pre-commit/output-file receipts.
- `validation.json` — independent zero-error audit with two explicit variability warnings.
- `benchmark.py`, `witness_runner.py`, `evaluate_wheels.py`, `validate_wheels.py` — executable harness and
  validators used for this exact wheel run.

## What remains untested

This gate does not provide the plan's 42-round whole-corpus confirmation, Python 3.10–3.13 suites, full
upstream suites, or third-corpus evidence. It also does not remove the known `pylint-pytest` shared
serialization failure. The one open item for this area is strict jobs=4 web/Werkzeug parity; reproduce it
with the commands above and decide whether the established shared nondeterminism is acceptable for release.

## Release action

Do not call the installed wheel gate clean until the web/Werkzeug `--jobs=4` nondeterminism is either
resolved or explicitly accepted as a shared stock/release contract; every other item in this area passed.

## Steps

1. Read release contracts and prior report. **DONE.**
2. Inspect/reuse RELEASE-2 harness and wait for the wheels. **DONE — exact wheels appeared at `../wheels/dist/`: astroid `4.4.0.dev0+league.2` (318538 bytes) and pylint `4.1.0.dev0+league.2` (603056 bytes).**
3. Install exact wheels in fresh venvs and fingerprint sources/entry points. **DONE — fresh `release-venv` contains only the exact `+league.2` wheels; both version entry points report the local labels, and the installed console script targets `pylint._console:_run_pylint_console`. The pinned dependency directory is supplied at runtime.**
4. Run plugin, jobs, persistent, single-file, and version qualification. **DONE — 714 consolidated rows; strict jobs=4 web/Werkzeug parity is the sole FAIL.**
5. Run/evaluate the lifecycle witness matrix at defaults and switch-off settings. **PASS — `evaluate_wheels.py` reports 39/39 cells across defaults, `--fast-exit=no --gc-multiple=1`, and `PYLINT_FAST_EXIT=0`/`PYLINT_GC_MULTIPLE=1`; see `witness-matrix.json`, `WITNESS-MATRIX.md`, and `witness-runs/`.**
6. Validate receipts, parity, affinities, artifacts, and write final report/post. **DONE — `validation.json` has zero errors; `POST.txt` is 1,461 bytes.**
