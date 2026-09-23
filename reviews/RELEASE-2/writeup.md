# Release write-up report

## Outcome

The publication drafts are complete: `README.md`, `SLOPDEALER-PAGE.md`, the claim map `RECEIPTS.md`, and the 2,074-character operator summary `POST.txt`. They describe the confirmed benchmark without representing S025, the packaging-input wheels, or the hardening-only tree as finished release bytes.

The headline is **46.9031% less whole-command wall time / an approximately 23.6% lint-side saving** against pinned Pylint 4.1.0-dev0 plus Astroid 4.4.0-dev0 on the frozen 249-file, seven-phase corpus under CPython 3.14.0. It belongs to direct `python -m pylint`: the 42-round S025 comparison won 42/42 and matched all 890 oracle units. The second part toggles only the exit hook on the same bytes, still includes ordinary interpreter finalisation, and is a teardown-sensitive whole-command subtraction rather than an in-process lint timer. Exact source: `RECEIPTS.md` and `/opt/zkgolf/corpus/Leagues/reviews/2026-09-21-S025-review.md`.

**Publication verdict: HOLD.** The completed semantic audit assigns all 90 post-S022 hunks to 32 mechanism rows: 11 sound, 11 contract-limited, and 10 unsound, comprising 23/30/37 hunks. Its 20-case paired matrix produced 40/40 valid subprocess receipts and reproduced stale inference, lost diagnostics, public descriptor differences, process-global GC exposure, raw-exec takeover, and skipped finalizers. The README groups every unsound row and links the 26-test remediation plan. Receipt: `../upstream-suites-semantic/REPORT.md`.

Installation and behavior documentation is exact. The install block copies packaging's two pinned `find-links` commands. Fast exit can be disabled with `PYLINT_FAST_EXIT=0` or `--fast-exit=no`; collector pacing can be disabled with `PYLINT_GC_MULTIPLE=1` or `--gc-multiple=1`. Console fast exit requires both hardening's runtime `patch.diff` and separate `console-entry-point.patch`; without the metadata redirect, the legacy console receives lint-time changes plus ordinary finalisation. The drafts state that working controls and guards do not waive the separate default-safety blockers. Receipts: `../packaging/INSTALL.md`, `../integration-hardening/CHANGES.md`, and `../integration-hardening/REPORT.md`.

The packaging recipe is proven but its wheels predate hardening: both inputs reproduce byte-for-byte, and 42/42 installed entry-point/phase comparisons across CPython 3.11, 3.13, and 3.14 match stock after the established normalization. S025 plugin/mode evidence is final for pylint-django 2.8.0/Django 6.1.1, pylint-celery 0.3/Celery 5.6.3, a custom inference-tip/class-mutation plugin, jobs=4, persistent mode, an editor file, and `--version`. `pylint-pytest 2.0.0a1` remains unverified because both arms crash; all 13 external lifecycle cells pass, but raw S025 fails the stronger automatic-decline gate. Receipts: `../packaging/REPORT.md` and `../plugins-modes/REPORT.md`.

The CPython 3.10–3.14 source matrix is complete and every timing is reported as direct-module whole-command / same-byte hook-off. Raw S025 suites qualify on 3.11–3.14. Python 3.10 has a BASE-only exception-model failure and 2.3937% RSS growth; a two-line native-path-restoration repair makes the suites stock-identical but has not been performance- or RSS-priced, so 3.10 remains conditional. The README includes all five six-round rows and marks pre-3.14 whole-command values diagnostic because hardened release fast exit declines there. Receipt: `../version-matrix/REPORT.md` and its `benchmarks/<version>/summary.json` files.

Integration hardening is a verified input, not an assembled release. Source witnesses pass 17/17, installed-console witnesses 18/18, exact parity 7/7, and all 294 timed outputs match the oracle. Against raw S025 through `python -m pylint`, hardened bytes measure -0.0361% whole-command / -0.0516% hook-off, versus a -0.0379% identical-tree control; no cost or gain resolves. The runtime and metadata patches apply exactly. Receipt: `../integration-hardening/timing-results.json` and `../integration-hardening/patch-verification.json`.

Upstream transport passes. The 58-patch series exactly reconstructs S025 at patch 57 and the hardening tree at patch 58. Pinned replays are exact; current-main rebases drop nothing and require one additive Astroid conflict resolution; current-main suites add only the known two Pylint pyreverse fixture failures. Four mailboxes replay and four verified bundles clone to their recorded trees. The PR order separates low-risk, contract-limited, unsound, and process-policy work: transport cleanliness is not semantic approval. Receipt: `../patch-series/REPORT.md`.

The alternate-corpus task is intentionally not promoted into a result. Its 24-process parity preflight passes, but only 8/12 balanced timing rounds are complete. The unfinished block retains a provisional SciPy-driven 52.83% aggregate peak-RSS regression; pandas and same-byte RSS witnesses are prepared but not complete. Both public drafts therefore make no third-corpus transfer claim. Receipt: `../third-corpus/REPORT.md` and `../third-corpus/STATUS.md`.

## Method

I read the release plan, S024/S025/S026 reviews, MAP-DOCTRINE, the S022 consolidated write-up and end-window reports, all RELEASE-1 reports, and each RELEASE-2 handoff. Claims use S025 as the benchmark snapshot and distinguish it from future assembled bytes. Complete-tree results are not constructed by adding historical mechanism effects.

The README follows the required order: product and two-part headline; install; behavior changes and controls; entry-point attribution; Python versions; plugins and modes; paired method; one measured paragraph per mechanism family; semantic blockers; closed registry; league story; reproduction; receipts. The shorter page preserves the same claim boundaries for a general technical reader.

The main method is stated exactly: isolated assigned cores, one fresh process per phase, fixed rcfile/dependencies/environment, parent wall time, `/proc` peak RSS, rotated/reversed ordering, seven-phase sums inside each round, and the median of paired per-round percentages. The direct-module entry point is named wherever the exit hook is involved; same-byte hook-off and identical-tree controls accompany relevant timing.

Final checks find the required section order intact, no broken local Markdown target, no uncited measurement paragraph or data row, no publication placeholder, and `POST.txt` within its 2,200-character limit. Remaining “pending” language refers only to genuinely unassembled or unfinished validation.

`RECEIPTS.md` distinguishes closed validation from the conditional Python 3.10 and incomplete alternate-corpus evidence, and now indexes the final 58-patch transport explicitly.

## Receipts

- Claim index: `RECEIPTS.md`.
- Main result: `/opt/zkgolf/corpus/Leagues/evidence/benchmarks/ff102a7cb14a4402bd599625c91d01da/result.json`, `/opt/zkgolf/corpus/Leagues/evidence/benchmarks/ff102a7cb14a4402bd599625c91d01da/job-spec.json`, and `/opt/zkgolf/corpus/Leagues/reviews/2026-09-21-S025-review.md`.
- Teardown/collector discovery and no-promotion registry: `/opt/zkgolf/corpus/Leagues/reviews/2026-09-21-S024-review.md` and `/opt/zkgolf/corpus/Leagues/reviews/2026-09-22-S026-review.md`.
- Semantics and tests: `../upstream-suites-semantic/REPORT.md`, `../upstream-suites-semantic/semantic/HUNK-REVIEW.md`, and `../upstream-suites-semantic/semantic/PUBLIC-TESTS.md`.
- Install and wheels: `../packaging/INSTALL.md` and `../packaging/REPORT.md`.
- Controls, entry points, patches, and cost: `../integration-hardening/REPORT.md`, `../integration-hardening/CHANGES.md`, `../integration-hardening/timing-results.json`, and `../integration-hardening/patch-verification.json`.
- Versions: `../version-matrix/REPORT.md`.
- Plugins and modes: `../plugins-modes/REPORT.md`.
- Alternate corpus: `../third-corpus/REPORT.md` and `../third-corpus/STATUS.md`.
- Upstream transport: `../patch-series/REPORT.md`, `../patch-series/APPLY.md`, and `../patch-series/receipts/final-validation.json`.

## What remains untested

No exact release candidate exists. Phase 2 must repair or remove all unsound mechanisms, decide and document every contract-limited row, include and remeasure the Python 3.10 repair or raise the floor, refresh four pyreverse fixtures, apply both hardening patches, and rebuild both wheels. Those exact bytes then need the 26 public regressions, full multi-version suites, fresh installs, plugin/mode/lifecycle/console parity, completed alternate-corpus disposition, and a new 42-round two-part stock confirmation. Console performance remains unmeasured; four alternate-corpus rounds plus its pandas/RSS witnesses remain incomplete.

**Release action:** do not publish unchanged S025 or the current wheels; publish only repaired, assembled bytes that pass every exact-byte gate and their own two-part confirmation.
