# Plugins, modes, and lifecycle release gate — V3 wheels

## Outcome

**FAIL — one acceptance item failed: the installed `+league.3` wheel is not parity-identical on the required full-Django `--jobs=4` treatment.** All other tested plugin, mode, entry-point, lifecycle, switch, installation, and receipt-integrity items pass. Nothing was uploaded and the protected trees were unchanged.

The failing reproduction is recorded in `harness/runs.json` and the per-command receipts. In a fresh copy of this scratch harness, run from this directory:

```bash
taskset -c 60-63 wheel-venv/bin/python harness/benchmark.py jobs4
```

On all six full-Django rounds, STOCK emits `E0401 Unable to import 'yaml'` for `django/core/serializers/pyyaml.py`, while the wheel emits `R0901 Too many ancestors (8/7)`; this is not an R0801 quoted-source difference. The paired normalized parity count is `jobs4-django: 0/6 equal, 6/6 different`.

## Acceptance status

| acceptance item | verdict | receipt |
|---|---|---|
| Fresh install, local labels, both entries | **PASS** | `harness/environment.json`; wheel hashes; `harness/runs.json` short/version rows; independent `.../wheels-v3/receipts/install-3.14.json` |
| Django/Celery/custom plugin parity | **PASS** | `harness/runs.json`; 24 preflights + 96 timed runs; 32/32 supported-plugin groups equal to STOCK |
| `--jobs=4` seven phases and Django | **FAIL (Django)** | `harness/runs.json`; 224 phase runs, 24 Django runs; phase scheduling variability is retained in `harness/jobs4-variability.json` |
| `--persistent=yes` | **PASS** | `harness/analysis.json`; 48 cold + 48 warm timed runs, 48/48 seed-manifest matches, 12/12 normalized parity groups |
| Single-file, 30 alternating executions | **PASS** | `harness/runs.json`; 15 rounds per case/entry, 30 stock/release executions per case/entry, normalized parity equal |
| `pylint --version` | **PASS** | `harness/runs.json` short/version receipts; both entries report `pylint 4.1.0-dev0+league.3` and `astroid 4.4.0-dev0+league.3` in all 15 rounds |
| Lifecycle matrix, defaults and CLI opt-outs | **PASS** | `harness/WITNESS-MATRIX.md`, `harness/witness-matrix.json`, `harness/witness-results.json`; 39/39 cells pass |
| Environment-variable opt-outs | **PASS** | `harness/witness-runs/release-env-off2/results.json`; all cases carry `PYLINT_FAST_EXIT=0`, `PYLINT_GC_MULTIPLE=1`, with no CLI switch tokens |
| Receipt/source integrity | **PASS** | `harness/validation.json`; 722 indexed runs, 650 timed, 2,166 receipt files, all 722 affinity-observed; `harness/source-identity-final.json` |

## Measured summaries

All figures are medians of paired rounds; positive means release faster than STOCK. The wheel default used 10× pacing (young threshold `20000`), not the former 50×/`100000` expectation. The `release_off` arm used `--fast-exit=no --gc-multiple=1`.

| treatment | STOCK s | release s | saved | parity |
|---|---:|---:|---:|---|
| pylint-django | 5.3090 | 2.2813 | 56.984% | 8/8 |
| pylint-celery | 1.8861 | 0.8717 | 53.800% | 8/8 |
| custom transform + inference tip | 0.2404 | 0.1776 | 25.952% | 8/8 |
| jobs=4 seven-phase sum | 19.3627 | 16.6923 | 13.744% | 48/56 paired equal; web/Werkzeug scheduling variability retained |
| jobs=4 full Django | 16.7723 | 14.4148 | 14.270% | **0/6 paired equal** |
| persistent cold | 13.0206 | 5.9906 | 53.947% | 12/12 |
| persistent warm | 13.0253 | 6.0111 | 53.872% | 12/12 |
| single-file console | 0.9939 | 0.5250 | 47.130% | 15/15 |
| single-file module | 0.9963 | 0.4893 | 50.898% | 15/15 |

The console version output is byte-stable and local-labelled; its tiny-command timing is not used as a speed claim.

## Lifecycle result

`harness/WITNESS-MATRIX.md` compares STOCK, release defaults, and CLI opt-out for coverage, runpy wrappers, both embedding APIs, live threads, pytest-pylint, pre-commit, and `json2:FILE` at both entries. External behavior is exact across all 39 cells. Default fast exit declined for coverage/wrappers/embedders/live threads/pytest and the console output-file closer; it was taken for the process-owned pre-commit and module output-file cases. Active default pacing observed `20000`; thread/API/pytest guards and both opt-out forms observed `[2000, 10, 0]`.

## Method and receipts

Pinned CPython 3.14, corpus, rcfile, dependencies, deterministic environment, and taskset `60-63` were used. R0801 quoted source lines were normalized only for parity analysis. The exact wheels were:

```text
astroid-4.4.0.dev0+league.3-py3-none-any.whl  334092 bytes  sha256 13c1050e907523251204af121ed2ed14ae1142b251024bd6fc74e6c07ae5bdd3
pylint-4.1.0.dev0+league.3-py3-none-any.whl   603672 bytes  sha256 55d6c0090e594c50fcfe5c869327e21cc9a5f7aea5fdda3892f83987b900fe0f
```

The complete index is `harness/runs.json`; compressed stdout, stderr, wall/RSS, environment, and per-run JSON are in `harness/receipts/`. Reproduction stages are `setup`, `plugins`, `jobs4`, `persistent`, `short`, `consolidate`, `analyze.py`, `jobs4_variability.py`, the three witness-arm invocations, `evaluate_wheel_witnesses.py`, `validate.py`, and `verify-sources`.

## Release action

Do not publish these exact wheel bytes until the full-Django jobs=4 divergence is explained and repaired or explicitly accepted by the release owner. The lifecycle and switch contracts otherwise pass on the installed artifacts.
