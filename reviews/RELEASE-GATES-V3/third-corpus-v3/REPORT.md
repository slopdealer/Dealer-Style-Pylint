# Third-corpus V3 release gate

## Outcome

The requested V3 third-corpus gate is **PASS** on every acceptance item.

- **Parity: PASS.** 24 parity plus 288 timed processes across Django, SciPy, pydantic, and Ansible matched
  STOCK’s normalized JSON2 multiset and exit status per package. R0801 quoted source lines were normalized away.
- **Timing: PASS.** BASE defaults beat STOCK in every package and every round (12/12); the summed four-package
  median saves **57.1754%** whole-command time. BASE hook-off saves **50.8251%** versus STOCK, also 12/12.
- **SciPy default RSS: PASS.** BASE median peak is **943,746 KiB** versus STOCK **1,070,516 KiB**, **11.8488%
  lower**, comfortably within the +10% ceiling. Hook-off BASE is 939,164 KiB versus hook-off STOCK 1,070,604 KiB
  (12.2598% lower).
- **Pandas regression: PASS.** On the focused two-file slice, STOCK and V3 BASE are normalized-identical at 500
  messages. BASE has no W0143 at `pandas/core/indexes/base.py:5727` and no C0117 at `pandas/core/dtypes/dtypes.py:1886`.
  S025 has 505 messages and reports both; V3 therefore removes the historical false-positive W0143 and the coupled
  C0117 from the release output.

## Timings

“Prev” in the machine receipts is S025. Percentages are paired-round median saved time; wins are out of 12.

| package | BASE whole vs STOCK | BASE whole vs S025 | BASE hook-off vs STOCK | BASE hook-off vs S025 |
|---|---:|---:|---:|---:|
| Django | 46.1026% (12/12) | -3.6243% (0/12) | 28.8652% (12/12) | 6.8635% (12/12) |
| SciPy | 60.7723% (12/12) | 12.1451% (12/12) | 56.3807% (12/12) | 16.4363% (12/12) |
| pydantic | 40.9111% (12/12) | -4.9969% (0/12) | 27.0858% (12/12) | -0.3142% (3/12) |
| Ansible | 38.9542% (12/12) | -5.5197% (0/12) | 25.0152% (12/12) | 0.0309% (7/12) |
| **summed round** | **57.1754% (12/12)** | **8.4092% (12/12)** | **50.8251% (12/12)** | **12.8133% (12/12)** |

Negative S025 cells are reported regressions, not hidden: V3’s added mechanisms still beat STOCK decisively, while
the V3 whole default is slower than S025 on those three individual smaller packages.

## Peak RSS medians

These are `/proc` VmHWM medians over the 12 rounds, whole/default arms.

| package | STOCK KiB | S025 KiB | BASE KiB | BASE saved vs STOCK |
|---|---:|---:|---:|---:|
| Django | 258,630 | 239,294 | 208,042 | 19.5985% |
| SciPy | 1,070,516 | 1,635,040 | 943,746 | **11.8488%** |
| pydantic | 248,848 | 210,532 | 200,892 | 19.3016% |
| Ansible | 338,034 | 280,052 | 265,166 | 21.5533% |

## Pandas receipt

`pandas/focused-summary.json` and `pandas/receipts/focused-{stock,prev,base}.{stdout.json,run.json}` are the direct
slice receipts. STOCK and BASE have the same normalized digest
`64e676fd6bdf139a4b8a1e182ae8b8ac1a4326d11253f71e23424fb8302598c8`; S025’s digest differs by five added messages,
including the two requested diagnostics.

## Method and receipts

The reused RELEASE-2 runner was copied into this scratch directory and pointed at STOCK, S025, and
`/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/tree-v3`. It used the pinned CPython 3.14 runtime, the existing
corpus manifest/venv, `python -m pylint`, the league rcfile and flags, 12 balanced sequential rounds, and BASE’s
default fast-exit/pacing settings. The BASE hook-off arm inserted only the scratch pre-existing-atexit callback;
source bytes were unchanged. Launches used `taskset -c 52-55`; this container’s effective child mask was `[54,55]`
and is recorded in the environment/run rows.

Primary receipts:

- `runs.json`, `summary.json`, `analysis.json`
- `receipts/parity-00-*.run.json` and `receipts/timed-*.run.json`
- `source-identities.json`, `corpus-validation.json`, `environment.json`
- `pandas/focused-summary.json` and `pandas/receipts/`
- `benchmark.py`, `analyze.py`, `pandas_lint.py`, `hook_off/sitecustomize.py`

`analysis.json` is the independent re-reader: it verified all 312 receipt hashes, sequentiality, parity, empty
stderr, source/corpus identity, paired values, and fixed-seed 50,000-resample descriptive intervals.

## What remains untested

This gate did not retime the console script, run the full pandas tree, or replace the separate suite/plugin gates.

**Release action: ship the V3 bytes for this area; publish the measured STOCK comparison and disclose the smaller-package
S025 regressions shown above.**
