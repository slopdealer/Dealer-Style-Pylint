# Third-corpus release gate — final result

## Outcome

| Acceptance item | Result | Receipt |
|---|---|---|
| Parity first: Django, SciPy, pydantic, Ansible, STOCK/S025/BASE | **PASS** — 24 preflight and 288 scored processes matched normalized JSON2 and exit status | [`runs.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/runs.json), [`analysis.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/analysis.json) |
| Twelve paired rounds, BASE defaults and fast-exit off, with saved %, wins, and RSS | **PASS** — 12/12 rounds, 288 timed processes, all timed parity checks passed | [`runs.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/runs.json), [`analysis.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/analysis.json) |
| SciPy BASE-default peak RSS within +10% of STOCK | **PASS** — BASE median round peak **1,043,634 KiB** vs STOCK **1,070,362 KiB**, **2.5004% less** | [`analysis.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/analysis.json) → `results.scipy-stats-optimize` |
| Pandas `W0143` at `indexes/base.py:5727` absent on fixed BASE; C0117 status reported | **PASS** — RC2 BASE has neither target; `C0117` is also absent because patch 0021 remains reverted | [`pandas/audit.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/pandas/audit.json), [`pandas/correctness.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/pandas/correctness.json) |

The gate passes its requested acceptance items. RC2 is materially slower than S025 because the unsound S025
mechanisms were repaired: **−10.8392%** whole-command and **−6.9104%** with fast exit off on the summed
four-package comparison, with 0/12 BASE wins versus S025 in both modes. This is a measured repair cost,
not a parity failure. Against STOCK, BASE wins all 12 rounds in both modes.

## Final paired result

Percentages are medians of the 12 paired round values; positive means BASE saved time. `wins` is BASE wins
out of 12. `RSS` is the median of each package’s per-round maximum `/proc` `VmHWM`, in KiB, shown as
`STOCK / S025 / BASE` for the default treatment and hook-off treatment.

| Package | BASE default vs STOCK | BASE default vs S025 | BASE hook-off vs STOCK | BASE hook-off vs S025 | RSS default: STOCK / S025 / BASE | RSS hook-off: STOCK / S025 / BASE |
|---|---:|---:|---:|---:|---:|---:|
| Django | +44.3535% (12/12) | −6.7861% (0/12) | +18.6511% (12/12) | −6.5255% (0/12) | 258,644 / 240,300 / 250,018 | 258,638 / 239,308 / 250,194 |
| SciPy | +49.9585% (12/12) | −12.0545% (0/12) | +44.3624% (12/12) | −6.7229% (0/12) | 1,070,362 / 1,635,632 / 1,043,634 | 1,070,388 / 1,635,414 / 1,040,594 |
| pydantic | +39.6461% (12/12) | −6.6144% (0/12) | +22.4421% (12/12) | −6.9588% (0/12) | 248,854 / 210,702 / 224,700 | 248,282 / 210,256 / 224,806 |
| Ansible | +37.9801% (12/12) | −6.7756% (0/12) | +19.0706% (12/12) | −8.4399% (0/12) | 338,748 / 282,194 / 304,294 | 338,218 / 281,022 / 304,488 |
| **Summed four-package round** | **+48.1465% (12/12)** | **−10.8392% (0/12)** | **+39.7998% (12/12)** | **−6.9104% (0/12)** | **1,070,362 / 1,635,632 / 1,043,634** | **1,070,388 / 1,635,414 / 1,040,594** |

BASE default’s summed median is 114.4674 s versus 220.6448 s for STOCK; hook-off BASE is 133.2006 s.
The default fast-exit treatment therefore removes a median 18.7421 s from BASE’s whole command in this
corpus. The identical STOCK toggle is a control: STOCK whole vs hook-off is +0.3011% (9/12 wins).

## Pandas decision

The fresh hook-off slice used the existing pandas 3.0.6 preselection environment and the same source bytes
for all three arms:

| Scope | STOCK | S025 | RC2 BASE | Target messages on RC2 BASE |
|---|---:|---:|---:|---|
| Focused dtypes/indexes files | 500 | 505 | 503 | none |
| Full `pandas/core` | 6,994 | 7,001 | 6,999 | none |

S025 emits both historical targets: `C0117` at `pandas/core/dtypes/dtypes.py:1886` and `W0143` at
`pandas/core/indexes/base.py:5727`. RC2 emits neither. The requested W0143 false positive is therefore
absent on BASE. C0117 is also absent—not a claimed recovery—because RC2 keeps patch 0021 reverted.

The correctness receipt still establishes the semantic status of the two historical messages: all exercised
`SparseDtype` values make `not subtype == object` and `subtype != object` agree, while both runtime dtype
operands at the W0143 source line are non-callable. Per-tree inference receipts cover STOCK, S025, and RC2.
The independent pandas audit is [`pandas/audit.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/pandas/audit.json).

## Method and receipts

- Trees were read-only: STOCK `/opt/zkgolf/corpus/Leagues/fireworks-deepseek/pylint-v5/workspace/upstream`,
  S025 `/opt/zkgolf/corpus/Leagues/fireworks-deepseek/pylint-v5/workspace/incumbents/S025`, and BASE
  `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/tree`.
- Entry point was literal `python -m pylint` on the pinned CPython 3.14 runtime. The corpus cwd, rcfile,
  flags, and environment were the requested judge values; they are retained in [`environment.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/environment.json),
  [`runs.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/runs.json), and
  [`corpus-validation.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/corpus-validation.json).
- Parity normalization dropped only quoted source lines in R0801; all other JSON2 fields and multiplicity
  were exact. Preflight counts were Django 2,061, SciPy 19,517, pydantic 4,602, and Ansible 6,572.
- Each arm was a fresh process. Twelve balanced arm orders rotated package order; parent monotonic wall time
  and `/proc` VmHWM were retained in [`receipts/`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/receipts/).
  The hook-off arms prepended the scratch `sitecustomize.py` atexit witness; Pylint/Astroid bytes were unchanged.
- The requested `taskset -c 52-55` was retained in payload commands, but this process’s user.slice allows only
  `6-47,54-95`; the kernel made it effective on 54–55. Every receipt records observed affinity `[54,55]`.
  No prohibited lane was used. The initial exact-affinity preflight failed before any payload and is recorded
  in [`STATUS.md`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/STATUS.md).
- [`analysis.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/analysis.json) independently
  re-read raw outputs and hashes, verified sequentiality, balance, parity, empty stderr, source/corpus identity,
  and re-derived all paired values. `profiles_required` is empty for BASE-versus-STOCK comparisons.

## Artifacts and remaining scope

Primary deliverables are [`runs.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/runs.json),
[`analysis.json`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/analysis.json), this report,
[`POST.txt`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/POST.txt), and the pandas receipts,
summaries, audit, correctness, and inference files under `pandas/`. The chronological checkpoint log is
[`STATUS.md`](/opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/third-corpus/STATUS.md).

This gate did not retime the console-script entry point, other Python versions, plugins, persistent mode, or
the other release gates’ phases. No uploads or external writes were performed.

**Release action: ship RC2’s repaired defaults only with the measured two-part numbers, SciPy RSS receipt,
and the explicit pandas status that patch 0021’s C0117 and W0143 outputs are both absent.**
