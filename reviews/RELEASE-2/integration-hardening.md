# Integration-hardening report

## Outcome

READY, with one mandatory packaging condition. The scratch tree keeps S025's CPython 3.14 behavior by default and adds independent documented opt-outs: `PYLINT_FAST_EXIT=0` / `--fast-exit=no` for guarded teardown, and `PYLINT_GC_MULTIPLE=1` / `--gc-multiple=1` for collector pacing. Unsupported or ambiguous states fall back to ordinary behavior. Public `pylint.run_pylint` and `pylint.lint.Run` never register a terminal handler, so an embedder can catch `SystemExit` without the host process being killed.

`python -m pylint` owns its existing guarded boundary. A sound console-script form is also present, but only through the supplied `console-entry-point.patch`: the private target arms on Linux/CPython 3.14 only when exactly one installed Pylint distribution actually records the imported `pylint/__init__.py`, has the expected single console entry point and single recorded `pylint` launcher, and that launcher is `samefile` with the kernel's `/proc/self/cmdline` script operand. Missing or duplicate metadata, copied/raw-exec/runpy/private routes, callbacks, threads, output closers, or stream failure decline. Without the packaging redirect, the legacy `pylint:run_pylint` command receives the lint-time improvements only, as `README.md` states.

## Honest two-part timing

Entry point: **`python -m pylint`**. Positive percentages below mean the first arm used less wall time. These are medians of six paired per-round percentages over the sum of all seven phases, not ratios of pooled samples.

- Whole command, hook on: hardened tree versus BASE was **-0.036%**, 2/6 round wins and 22/42 phase wins. The identical-tree control was **-0.038%**, 3/6 and 17/42. Default integration cost is therefore not measurable here.
- Same bytes, hook disabled with ordinary finalization while retaining 50× pacing: hardened tree versus BASE was **-0.052%**, 2/6 and 20/42. Median hardened-tree seven-phase total was 34.466 s.
- Both public switches disabled on the hardened tree, with equivalent scratch-only controls on BASE: **+0.075%**, 3/6 and 22/42. The switch plumbing costs nothing distinguishable from the null.
- What the exit hook contributes on the hardened tree, not lint-time speed: whole-command 23.054 s versus hook-off 34.466 s by median arm totals; the paired saving was **33.173%**, 6/6 and 42/42, with a median paired absolute difference of **11.413 s** across seven phases. BASE independently read 33.121%, 6/6.
- With the hook already off, 50× collector pacing contributed **7.687%** and **2.857 s**, 6/6 and 42/42. Its max-of-seven-phase VmHWM saving was 4.772%, 6/6. Default hardened-vs-BASE VmHWM was -0.025% (1/6), while the identical-tree control was +0.012% (4/6); no default memory shift is established.

Thus the release number remains two parts: ordinary-finalization/lint-time behavior, then the additional whole-command teardown saving. No lint operation, diagnostic, or reporter work is removed by the exit hook.

## Method

The release plan, map doctrine, S024/S025/S026 reviews, RELEASE-1 and S022-END handoffs, and S026 T2 ledgers/channel were read before implementation. Rejected exec-to-module, deferred-body, and supervisor console routes were not revived.

All corpus commands used the pinned CPython 3.14 interpreter, tree `astroid` then `pylint` then pinned dependencies on `PYTHONPATH`, the corpus package cwd, exact rcfile and flags, `PYTHONHASHSEED=0`, `PYTHONNOUSERSITE=1`, and `PYTHONUTF8=1`. Work ran in a collected `boxagents.slice` transient service with `taskset -c 52-53`. Timing used one payload process at a time, parent `perf_counter_ns`, sampled `/proc/<pid>/status` `VmHWM`, rotated and reversed phase/arm orders, one excluded warmup per source/phase, and six measured rounds. Every one of 294 timed outputs was checked against the fresh pinned-stock normalized digest, return code, and empty stderr before acceptance. Runtime identities were unchanged before/after.

Exact-command parity against a freshly run pinned-stock oracle passes 7/7 phases: normalized `json2` messages and statistics, message counts, exit codes, and empty stderr match for startup, werkzeug, jinja2, click, web, rich, and click-ext.

## Receipts

- `patch.diff` is runtime-only and changes six Pylint files, no Astroid files; SHA-256 `2b361d722b4cf87389765be8f5f54c4f9103179afc34f228e3812c7b076de167`. `patch-verification.json` records `git apply --check`, an actual application to a temporary S025 copy, and byte equality with the delivered tree.
- `console-entry-point.patch` is the separate packaging change; SHA-256 `26dc9907860bd296a5f523361b08bf018133128df53733e9cc5c7e7068db33ab`. The same patch receipt records successful apply-check and exact expected `pyproject.toml` bytes.
- `witness-results.json` (`c1a38f1a…`) passes 17/17 source cases, including both switch interfaces, help text, coverage-shaped pre-existing callback, non-daemon thread, runpy, public callers, `Run(exit=False)`, reporter closure, late callback ordering, and GC pacing/restore/thread decline.
- `console-witness-results.json` (`c95365a7…`) passes 18/18 installed-artifact cases. Its focused wheel (`8ceff75f…`) covers eligible direct/PATH/symlink/`python SCRIPT` launches and conservative copied/raw-exec/runpy/private, duplicate-owner, ambiguous-RECORD, callback, thread, closer, stream-failure, and opt-out declines.
- `parity-results.json` (`1e8cf749…`) plus `parity-receipts/` records the 7/7 stock-oracle gate. `timing-results.json` (`d0c8e9f3…`) contains all 14 excluded warmups, 294 measured rows, arm definitions, per-round/per-phase comparisons, wins, RSS, orders, commands, oracle hashes, and stable source identities.
- `verification-results.json` records clean self-lint/format checks and 69/69 selected upstream lint/run tests. Two repository-layout/importlib-dependent cases were explicitly deselected after a diagnostic 69/71 run showed only those harness failures.
- `CHANGES.md` is the release-note text for both behaviors. `README.md` states the console packaging condition and the required two-part reporting rule. `witnesses.py`, `console_witness.py`, `witness_sitecustomize/`, and `witness_plugin.py` are replayable witnesses.

## What remains untested

The focused wheel proves the construction but is not the production release wheel. Console-script performance was not timed, so only eligibility and semantics are established for that entry point. A real coverage invocation, injected reporter-close failure, descriptor census, signal matrix, and real non-Linux/older-Python executions remain untested; those paths are guarded to decline, and the coverage callback shape plus strict stream failure are witnessed. Two upstream tests needing a full repository package layout were deselected as recorded above.

## Release action

Release action: apply `patch.diff` and `console-entry-point.patch`, build the real wheel, and rerun the installed-console witness on that wheel; otherwise advertise the legacy console script as lint-time-only.
