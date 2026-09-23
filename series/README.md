# Mechanism series

This directory contains **58 global mechanism patches** from the pinned stock source to `integration-hardening/tree (incumbents/S025 plus patch.diff)`. `series` is the authoritative order; `mechanisms.json` carries each mechanism, necessary condition, evidence scope, assumptions, paths, and line counts; `manifest.json` pins source and patch hashes.

Patch 0057 is the exact LF-normalized S025 runtime prefix. Patches 0056 and 0057 keep collector pacing and process-finalization skipping separate from the ordinary source/lint mechanisms. Patch 0058 is integration-hardening's runtime patch.

The GNU diffs use combined-checkout paths (`astroid/astroid/...`, `pylint/pylint/...`). For normal Git use, prefer the replay-tested per-project mailboxes documented in `../APPLY.md`: 32 Astroid commits and 28 Pylint commits. Cross-project mechanisms intentionally appear in both project histories but remain one row here.

Effects in commit messages are scoped exactly as measured. Composite season results, same-tree toggles, work counts, and correctness-only repairs are not interchangeable and must not be added together. `../PR-ORDER.md` separates clean transport/rebase status from semantic readiness.

## Release repairs on top of the series (added 2026-09-22)

- `0059-rc-safe-repair.patch` — the safe repair (RC): every mechanism the maintainer review marked unsound
  removed or bounded, both behaviour changes given switches and automatic declines, the CPython 3.10
  traceback repair, patch 0021 reversed. Applies on top of patch 0058 (the hardening tree).
- `0060-rc2-sound-recovery.patch` — the sound recovery (RC2, the released bytes): rare-node summaries with
  exact-identity provenance, the validating MRO memo, the Fixme hoist under an exact type, the fast-exit
  ownership guard, release defaults (fast exit on, pacing 10×), and the regression tests aligned to those
  defaults. Applies on top of 0059.
- `stock-to-rc2-packages.patch` — one package-only unified diff from pinned stock to the released bytes
  (`astroid/astroid`, `pylint/pylint`, the release regression tests). Use it to check the tree, not as the
  upstream submission; the mechanism-per-patch regeneration of 0059/0060 is listed as remaining work.

Both repair patches are plain `diff -ruN` output with `a/`/`b/` prefixes (`patch -p1` or `git apply`).

Note (2026-09-23): the released bytes revert series patch 0042 (compare-inference skip) — see `0060-rc2-sound-recovery.patch`
and CHANGES.md; a maintainer importing the series should drop 0042.

## V3 on top of RC2 (added 2026-09-23)

- `0061-v3-dependency-build-diet.patch` — the V3 release bytes: lazy function bodies for dependency
  (non-target) modules, generated-source templates, and the index-scan respelling (contracts in
  `../CHANGES.md`, V3 section). Applies on top of 0060 (`patch -p1`).
- `stock-to-v3-packages.patch` — one package-only unified diff from pinned stock to the V3 released bytes
  (`astroid/astroid`, `pylint/pylint`, `pylint/tests/release_rc`), a/ b/ prefixes. Supersedes
  `stock-to-rc2-packages.patch` for checking the released tree.
