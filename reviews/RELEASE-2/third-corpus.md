# Third corpus on the release tree

## Outcome

The audited timing result is decisive but has a material SciPy memory cost. Across the summed four-package round, BASE saves **53.1812% versus STOCK and 12.9688% versus S024 whole-command**; with the exit hook disabled on the same bytes, it saves **42.6139% and 5.9340%**. Every comparison wins 12/12 rounds. The `python -m pylint` exit hook itself removes a median **26.159 s** (19.9601% of the hook-off BASE command). The identical-STOCK toggle control is +0.2660%, 6/12, with a descriptive 90% paired-bootstrap interval of −6.7165% to +4.2385%.

The parity gate passed before timing and throughout it: all 312 direct `python -m pylint` processes (24 preflight plus 288 scored) across STOCK/S024/S025 and whole/hook-off treatments produced the same normalized full JSON2 multiset and exit status per package. The independent audit re-hashed all raw outputs, source and corpus files, proved sequentiality and full order balance, and found no package with a negative required time median; no time-loss cProfile was triggered.

| Package | Whole vs STOCK | Hook off vs STOCK | Whole vs S024 | Hook off vs S024 | BASE hook seconds |
|---|---:|---:|---:|---:|---:|
| Django | +47.9891% (12/12) | +23.8947% (12/12) | +2.0642% (10/12) | +2.8116% (11/12) | 2.717 |
| SciPy | +55.2701% (12/12) | +46.3782% (12/12) | +15.2339% (12/12) | +6.7204% (11/12) | 18.465 |
| pydantic | +43.1425% (12/12) | +27.4738% (12/12) | +4.5394% (12/12) | +3.9640% (12/12) | 2.038 |
| Ansible | +42.0345% (12/12) | +25.1517% (12/12) | +3.3602% (11/12) | +2.6358% (12/12) | 3.011 |
| **Summed round** | **+53.1812% (12/12)** | **+42.6139% (12/12)** | **+12.9688% (12/12)** | **+5.9340% (12/12)** | **26.159** |

Positive RSS means BASE used less sampled `/proc` VmHWM. Django, pydantic and Ansible improve, but SciPy peaks at 1,635,606 KiB on BASE versus 1,070,242 KiB on STOCK: **52.8263% more**, which also determines the summed-round peak. BASE still uses 5.1311% less than S024 on SciPy. Hook-off reads −52.7188% versus STOCK and +5.1432% versus S024, so teardown is not the memory explanation.

A four-pair same-S025-byte witness identifies the collector-pacing tradeoff. With the exit hook disabled in both arms, making the inherited exact-2,000 gate decline via an explicit threshold of 1,999 reduces median SciPy `/proc` VmHWM from 1,635,540 to 696,482 KiB: **57.4158% saved, 4/4**. It also makes the command **36.6112% slower, 0/4 time wins**, a median 36.928 s loss (97.531 versus 135.741 s arm medians). This is a mechanism witness rather than part of the main STOCK/S024/BASE score, but it shows that the large RSS peak is the cost of the 100,000 young-generation threshold, not teardown.

| Package | Whole RSS vs STOCK | Hook-off RSS vs STOCK | Whole RSS vs S024 | Hook-off RSS vs S024 |
|---|---:|---:|---:|---:|
| Django | +7.5021% | +7.3711% | +3.8603% | +3.7848% |
| SciPy | **−52.8263%** | **−52.7188%** | +5.1311% | +5.1432% |
| pydantic | +15.6053% | +15.5624% | +5.0825% | +5.2744% |
| Ansible | +16.7159% | +16.9377% | +5.7167% | +5.9571% |

S026 made no promotion, so S025 is the release BASE. Relative to S024 it carries the line-number family, indexed trailing-comma scan, bounded annotation-name memo, and a thread preflight on the inherited 50x young-generation collector pacing. The inherited exit mechanism remains specific to `python -m pylint` and removes teardown rather than lint work.

The correctness criteria are pinned: Pylint documents [W0143](https://pylint.readthedocs.io/en/stable/user_guide/messages/warning/comparison-with-callable.html) as warning about a callable compared without its call parentheses, and [C0117](https://pylint.readthedocs.io/en/stable/user_guide/messages/convention/unnecessary-negation.html) as replacing an unneeded negation with the equivalent comparator. Pandas 3.0.6's local `SparseDtype.__init__` rejects a subtype that is not a NumPy `dtype`, bounding the C0117 equivalence domain. Version-matched pinned functional sources serve as the executable oracle; the web pages are explanatory references.

The pandas divergence is reproduced and decided. The historical retained outputs are exactly STOCK 7,002 versus S021/S022 7,004, with only C0117 at `dtypes.py:1886` and W0143 at `indexes/base.py:5727` added. **C0117 is a correct diagnostic that STOCK missed:** pandas normalizes every supported `SparseDtype.subtype` to a NumPy dtype, and `not subtype == object` matched `subtype != object` for every exercised dtype family, agreeing with Pylint's pinned functional oracle. **W0143 is a false positive:** the source is `self.dtype == other.dtype`; both runtime operands are non-callable NumPy dtype objects, while the checker is specified to warn only when exactly one side is a bare callable.

On today's byte-identical pandas source, STOCK has 6,994 and S024/S025 each have 7,001; both requested messages recur and S024 is normalized-identical to BASE. The count shift is dependency-state drift: eight historical E0401s disappear because SciPy is now installed, while richer incumbent inference exposes five additional W0143s. Those five are recorded but do not replace the clean historical 7,002/7,004 comparison.

A two-file historical boundary probe rules out attributing the result merely to the S011 introduction of Astroid's lexical-self-owner path: STOCK, S005, and S011 each produce 500 messages with neither target. S015 through S022 produce 502 with exactly the requested pair; S023/S024/BASE produce 505 after three later dependency-sensitive W0143s appear. The only S011→S015 runtime-file change is patch 0021's protocol-return inference hoist, which skips unused inference for ordinary methods. The causal reverse-hunk control is decisive: a scratch S025 copy differing only by reversal of 0021 produces 503 focused and 6,999 full, removing precisely C0117:1886 and W0143:5727 while retaining all five later W0143s. Thus the historical pair is an output effect of eliminating unused return inference; patch 0021's stated no-observable-side-effects assumption does not hold on pandas.

An isolated per-tree probe shows the comparison-local facts are the same in STOCK, S011, S024, BASE, and reverted BASE. At W0143, Astroid resolves `self.dtype` to a bound `Index.dtype` function and `other.dtype` to Uninferable; at C0117, `node_type` resolves the operands to `StringDtype` and `builtins.object`. Because only full traversal and the 0021 hunk toggle the messages, the effect is traversal-history-dependent inference state, not different AST construction at either line. The W0143 fact also identifies the false-positive mode: a property-backed runtime dtype is modeled asymmetrically as one bare method.

## Method

The RELEASE-1 third-corpus environment, target manifest, and runner were the baseline for reuse. Runs were fresh, sequential processes pinned to CPUs 48-49, with balanced rotated/reversed arm order, parent wall time, `/proc` VmHWM, medians of paired per-round percentages, and win counts. Timings used the `python -m pylint` entry point and are reported both with the BASE exit hook enabled and disabled on identical BASE bytes.

Following search-doctrine rule 7, the hook contribution is stated in absolute seconds as well as the whole-command and hook-off comparisons; lint-time mechanisms are not credited with teardown savings.

The reused RELEASE-1 payload cannot measure the whole-command fast path because it deliberately registers an `atexit` receipt before importing Pylint, which makes the incumbent hook decline. The replacement collector therefore preserves the prior targets, venv, manifest, R0801 normalization, process isolation, and ordering discipline but invokes the literal `python -m pylint` command. Its hook-off arm prepends a scratch `sitecustomize.py` that registers one earlier finalization marker; Pylint/Astroid source bytes remain unchanged. STOCK, which has no fast-exit hook, is measured under both treatments as the identical-tree toggle control.

The launching shell's cpuset excludes 48-49, while `system.slice` exposes exactly CPUs 0-1 and 48-49. A bounded transient `system.slice` scope plus `taskset -c 48-49` gave the pinned CPython process affinity `[48, 49]`; CPUs 0-1 are their SMT siblings and were monitored. A clean pinned interpreter began with zero registered `atexit` callbacks, satisfying the BASE hook's source-level admission condition.

The 12 six-arm orders pass a static balance audit: every arm occupies every position twice, and every pair precedes the other member in 6/12 rounds.

Pre-timing message counts are Django 2,061, SciPy 19,517, pydantic 4,602, and Ansible 6,572 in every arm. All 12 hook-off processes reached their scratch finalization marker. The parity observations are retained but excluded from scored timing.

An independent pre-timing read verified 24 unique rows, empty stderr, the expected 12/12 markers, exact affinity/import probes, and close agreement between sampled `/proc` VmHWM and diagnostic `wait4.ru_maxrss`. Raw message digests varied in all four packages; normalized full-object parity holds under only the inherited R0801 quoted-excerpt rule. The first full audit failed closed because six pydantic whole-command samples missed a brief `wait4` peak by 508–2,212 KiB; `/proc` remains the specified scored source, and the corrected auditor retains—rather than rejects—that diagnostic delta.

## Receipts

- `STATUS.md`: chronological checkpoints.
- Reuse source: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-1/third-corpus/` contains the prior collector, independent auditor, manifests, dependency identities, pandas preselection receipts, and venv.
- `benchmark.py`, `hook_off/sitecustomize.py`: direct-entry collector and same-bytes hook-off treatment.
- `analyze.py`: independent raw-receipt/source/corpus audit, design verification, paired 50,000-resample intervals, identical-STOCK control, contention accounting, and regression-profile decision.
- `pandas_lint.py`, `pandas/receipts/{full,focused}-*`, `pandas/audit.json`: direct-entry replay plus passing independent historical/current/boundary audit. Raw JSON2 shows 6,994/7,001/7,001 today; retained RELEASE-1 outputs show STOCK/S021/S022 at 7,002/7,004/7,004.
- `pandas_inference.py`, `pandas/inference-summary.json`: passing per-tree probe for exact `safe_infer`/`node_type` facts. Two earlier diagnostic-only serialization failures are retained; the corrected outputs cover STOCK/S011/S024/S025/reverted S025.
- `pandas/variants/base-revert-protocol/`, `pandas/receipts/{focused,full}-base-revert-protocol.*`: scratch copy of BASE with only patch-series hunk 0021 reversed. Its normalized changed-file hash matches S011, and its focused/full runs remove precisely the requested pair.
- `README.md`, `pandas/variant-audit.json`: paste-ready pandas decision and machine-readable proof that the scratch variant changes only hunk 0021.
- `pandas_correctness.py`, `pandas/correctness.json`: passing version-matched runtime and pinned-functional-oracle witness. It establishes the C0117 rewrite on supported dtype values and the W0143 operands' non-callability.
- `pacing_declined/sitecustomize.py`, `memory_pacing.py`: completed same-BASE-byte treatment and four-round balanced collector/RSS runner; both arms disable the exit hook and vary only admitted 100,000 versus caller-selected 1,999 pacing.
- `memory-pacing/runs.json`, `memory-pacing/summary.json`, `memory-pacing/audit.json`, `memory-pacing/receipts/`: passing independent audit of eight processes, exact parity, empty stderr, markers and paired recomputation; 1,999 saves 57.4158% RSS but loses 36.6112% time.
- `runs.json`, `summary.json`, `receipts/parity-*`: 24 completed parity processes and raw outputs.
- `receipts/timed-*`: raw outputs and per-process records for all 288 scored timing processes.
- `analysis.json`: passing independent audit, all paired values, fixed-seed 50,000-resample descriptive intervals, null control, host activity, sampling diagnostics, and empty profile-trigger list.
- `source-identities.json`, `corpus-validation.json`, `environment.json`: exact source, reused corpus, runtime, entry-point, affinity, rcfile, and pre-existing-callback probes.
- `final_audit.py`: final independent re-reader for historical/current pandas outputs, the one-file reverse-hunk identity, correctness facts, and all collector-pacing receipts.

## What remains untested

No cProfile was run because BASE had no negative median time comparison on any required package; SciPy's RSS loss instead triggered the same-bytes pacing profile above. This area did not retime the `pylint` console script or other Python/platform/package versions; its measured entry point is `python -m pylint` on pinned CPython 3.14 Linux.

**Release action: revert or fix patch 0021 before default enablement, make 100,000 collector pacing explicit opt-in, and publish the `python -m pylint` whole/hook-off time plus SciPy RSS tradeoff.**
