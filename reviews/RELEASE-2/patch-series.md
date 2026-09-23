# Release-2 mechanism patch series

## Outcome

**Transport verdict: PASS. Publication verdict: HOLD.** The final deliverable is a replay-tested **58-patch global mechanism series** from pinned stock to S025 plus integration hardening. Patch 0057 is the exact LF-normalized S025 runtime prefix; patch 0058 is the separate runtime-only hardening tail. The independent semantic review still makes unchanged publication unsafe: 10 of 32 post-S022 mechanism families were unsound on supported mutation, extension, or lifecycle inputs, and hardening repairs the process-policy boundary rather than the remaining stale-inference/lost-diagnostic paths.

The global order comprises the regenerated 27 S022 mechanisms, 15 S023 mechanisms, 10 S024 lint/correctness mechanisms, three S025 lint mechanisms, then standalone collector-pacing and `python -m pylint` fast-exit patches 0056/0057, followed by hardening patch 0058. Two mechanisms span both repositories, so the global 58 patches become 32 Astroid commits plus 28 Pylint commits. Every patch message has explicit `Mechanism`, `Necessary condition`, `Measured effect`, `Assumptions and limits`, and `Evidence` fields.

Identity is exact at both intended boundaries:

- After patch 0057, all **278/278 runtime Python files** equal S025 modulo CRLF; all 35 stock-relative S025 manifest paths match. The real Pylint repository also preserves seven pinned package-data files absent from the incumbent's Python-only snapshot.
- After patch 0058, all **280/280 runtime Python files** equal integration-hardening's delivered tree modulo CRLF; all 38 final manifest paths match. The captured sibling runtime patch is `2b361d722b4cf87389765be8f5f54c4f9103179afc34f228e3812c7b076de167`.

Patch 0058 adds `PYLINT_FAST_EXIT=0` / `--fast-exit=no` and `PYLINT_GC_MULTIPLE=1` / `--gc-multiple=1`, keeps public `run_pylint` and `Run(exit=False)` unarmed, and adds guarded module/installed-console ownership. Its frozen source identity `e60602ed3f6451c1e341560acb7ffcac0d6809fd64410028ba5bd72dce5bd52e` is identical in the current tree, fresh parity receipt, and final timing receipt. Source witnesses pass 17/17, installed-console witnesses pass 18/18, and all seven judge phases match the pinned-stock oracle.

The timing is deliberately two-part. S025's inherited 42-round reference for **`python -m pylint`** is **46.9031% whole-command wall saved versus pinned stock (42/42)**; disabling the exit hook on those same S025 bytes leaves about **23.6% saved**, with roughly 10.3 seconds of the seven-phase sum attributable to teardown. This is a reference for the exact S025 prefix, not a fresh 42-round claim for patch 0058. On final hardening bytes, six paired seven-phase rounds versus S025 measured **-0.0361% whole-command (2/6)** and **-0.0516% with the hook disabled on the same bytes (2/6)**; both sit inside the **-0.0379% (3/6)** identical-tree control. Both switches disabled measured +0.0752% (3/6), and the final-tree hook share was 33.1730% (6/6). No hardening cost is resolved. The installed `pylint` route is functionally witnessed but was not paired-timed; these timing numbers name only `python -m pylint`.

Pinned and frozen-main branches are:

| Project / branch | Exact base | Commits | Head | Tree |
|---|---|---:|---|---|
| Astroid / `league-pinned` | `b5051ff170e8fbe46ff217d21c837898a4209c04` | 32 | `966cde81ca8e521fdc859bc6d264cd04b29ecd26` | `d0542ce04fc7bb6ac3de01436d493f3c40295a22` |
| Pylint / `league-pinned` | `68f02810f61f79a1342b0286be804514706259ea` | 28 | `1acc1ab8a8870a7247df8f87d750eeca5e2cf8a4` | `5deae3c6200200291caceb16502ee4a806ad07dd` |
| Astroid / `league-main` | [`37218dc3597c08336a8875a4bf261eafd4452f77`](https://github.com/pylint-dev/astroid/commit/37218dc3597c08336a8875a4bf261eafd4452f77) | 32 | `fea387b5fab70eaed0a415224ecb59d48128eb8c` | `ba7a02e9c418b30c2d5e482da700323f0b60f7c3` |
| Pylint / `league-main` | [`1ba4103715bf01dbc8e9a22b51dac341864751c4`](https://github.com/pylint-dev/pylint/commit/1ba4103715bf01dbc8e9a22b51dac341864751c4) | 28 | `661acb4a74986a0afc89d6b4fcec15852aa23e58` | `431f639f912106795b2942e1d985668b708001c4` |

Both remote-main SHAs still matched live `refs/heads/main` at 2026-09-21T23:12:56Z. Pylint rebased conflict-free. Astroid had one textual conflict at patch 0030: upstream [`.pyi` support](https://github.com/pylint-dev/astroid/commit/269c15b20b09fae5ba2b17946304575b9d01be8d) added `_is_stub` beside the league's `_rebuilt_module`; the resolution retains both plus upstream's `is_stub` constructor argument. Range-diff reports 28/28 Pylint rows equivalent, 31/32 Astroid rows equivalent, the one additive Astroid row, and zero drops.

The overlap audit found 20 mechanism components sharing a file with three unique upstream implementation commits: the Astroid `.pyi` change above, Astroid's [empty `six.with_metaclass()` guard](https://github.com/pylint-dev/astroid/commit/40e375f6be76624f5a0b6cbd43f73f7102f498fb), and Pylint's [`open()` default-mode inference](https://github.com/pylint-dev/pylint/commit/9d789cf613ee5ef4a72670a0e7fdac299269ddeb). Manual hunk/symbol inspection found zero superseded mechanisms; only `.pyi` support intersected textually.

Final current-main CPython 3.14 suites match their exact-main controls. Astroid collected 2,306 tests in both arms: each had 2,196 passed, one common environment failure, 94 skipped, 15 xfailed, and 37 subtests passed; there are no branch-only failures or skips. Pylint collected 2,231 in both arms: release branch 2,075 passed / 10 failed / 141 skipped / 5 xfailed versus control 2,077 / 8 / 141 / 5. The only branch-only failures are the documented stale pyreverse `colorized` and `custom_colors` fixtures; the other eight failures are shared environment/dependency outcomes.

All four ordered mailboxes replay with exactly `git am --3way` to the recorded trees. All four full-history bundles pass `git bundle verify`, clone cleanly, and reach those same trees. Bundle hashes are in `receipts/bundle-sha256.txt`; exact import commands and tree assertions are in `APPLY.md`. No upload or external mutation was performed.

The publication hold is independent of transport quality. The contemporaneous review assigns all 90/90 post-S022 hunks once across 32 mechanism rows: 11 sound, 11 sound only under stated contracts, and 10 unsound (23/30/37 hunks respectively). Patch 0058 hardens exit/collector ownership, but it does not repair the documented stale MRO/exception memos, rare-node missed diagnostics, re-entrant Fixme option drift, public descriptor changes, or annotation-name staleness. `PR-ORDER.md` therefore separates a cleanly transportable fork stack from what should be proposed upstream unchanged.

## Method

1. Read the release plan, search doctrine, S023-S026 reviews, RELEASE-1 reports, S022-END handoffs, winning ledgers, and the final 90-hunk semantic review.
2. Diffed normalized S022→S023→S024→S025 snapshots and replayed each ledger-defined mechanism independently; S026 contributed no promoted runtime byte.
3. Generated each GNU patch cumulatively from pinned stock, syntax-parsed every edited Python file, asserted exact S025 at patch 57, then appended the sibling's sealed six-file runtime hardening as patch 58 and asserted its exact normalized tree.
4. Built deterministic per-project pinned branches, emitted mailboxes, and independently replayed each from the exact pin with `git am --3way`; compared the patch-57 prefix and patch-58 final tree separately.
5. Rechecked live upstream heads, rebased both ordered stacks, saved the Astroid conflict and resolution diffs, range-diffed pinned versus rebased stacks, and audited pin-to-main same-file history.
6. Ran complete Astroid and Pylint suites on the rebased branches and exact-main controls on CPUs 60/61 under the pinned CPython 3.14/dependency environment; Pylint primer directories were excluded consistently with the established release gate.
7. Captured the sibling hardening handoff only after its `STATUS.md` ended in `DONE` and current/parity/timing identities agreed; archived runtime and console-entry metadata patches separately.
8. Generated four mailboxes and four bundles, then independently replayed/cloned them and compared tree IDs; rendered application and series documentation from the verified receipts.

## Receipts

- `build_series.py`, `series/series`, `series/mechanisms.json`, `series/manifest.json`, and `series/README.md`: deterministic order, structured mechanism records, hashes, exact prefix/final identities, and usage notes.
- `series/0001-*.patch` through `series/0058-*.patch`: one global mechanism per patch; policy patches remain a separately selectable tail.
- `receipts/pinned-branch-build.json`, `receipts/pinned-runtime-comparison.json`, and `receipts/pinned-hardening-comparison.json`: exact pins/commits/trees plus the 278-file S025-prefix and 280-file hardening comparisons.
- `receipts/pinned-mailbox-replay.{json,log}` and `receipts/release-artifacts.json`: pinned and four-way mailbox replay results.
- `receipts/rebase-summary.json`, `receipts/{astroid,pylint}-rebase-range-diff.txt`, `receipts/astroid-rebase-{conflict,resolution}.diff`, `receipts/upstream-overlap.json`, and `receipts/{astroid,pylint}-upstream-history.tsv`: rebase, conflict, range-diff, and upstream-overlap evidence.
- `test-results/main-branch-{astroid,pylint}-final/`, `test-results/main-control-{astroid,pylint}/`, and `receipts/main-{astroid,pylint}-suite-comparison.json`: commands, exact imports/affinity, collection, outcomes, logs, JUnit, and normalized differentials.
- `receipts/integration-hardening.json` and `receipts/integration-hardening/`: frozen sibling patch, separate console metadata, witnesses, parity, timing, changes, and report with hashes.
- `mailboxes/{astroid,pylint}/{league-pinned,league-main}/`, `bundles/*.bundle`, `receipts/{artifact-replay.log,bundle-verify.log,bundle-sha256.txt}`, and `APPLY.md`: final transport artifacts and exact application commands.
- `PR-ORDER.md`: dependency-aware smallest-risk-first upstream order incorporating the 90-hunk semantic verdicts and honest timing scopes.
- `receipts/upstream-remote-heads.json`, `receipts/release-manifest.json`, and `receipts/final-validation.json`: live-head, aggregate release, and fail-closed final validation receipts.

## What remains untested

- This area did not run a fresh 42-round stock comparison on exact patch-58 bytes; the 46.9031% / approximately 23.6% two-part figure is the S025-prefix reference, while the exact hardening delta has six rounds.
- The installed console route passed 18 focused boundary cases but was not paired-timed. The runtime series intentionally excludes its separate `pyproject.toml` entry-point patch; packaging must apply that metadata and repeat final-wheel install, parity, and timing gates before making a both-entry-points performance claim.
- Current-main full suites here are CPython 3.14 only. Python 3.10-3.13, plugins, `--jobs=N`, persistent mode, third-corpus, Windows/case-insensitive filesystem behavior, and final-wheel tests belong to the other Release-2 gates and were not duplicated here.
- The documented semantic blockers and four pyreverse fixture expectations remain unfixed. A future upstream-main advance will require another rebase/audit from the frozen SHAs.

**Release action:** Do not publish this tree unchanged; use the verified transport artifacts as integration inputs, repair or remove the remaining unsound semantic mechanisms, apply the console metadata, refresh fixtures, then pass the final wheel, multi-version, and 42-round gates.
