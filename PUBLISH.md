# Publication record

Published 2026-09-24 at the operator's instruction ("do final checks then ship to slopdealer website and github").

- Repository: https://github.com/slopdealer/Dealer-Style-Pylint (public, created from this directory).
- Wheels: served by GitHub Pages from the repository root; the find-links page is
  `https://slopdealer.github.io/Dealer-Style-Pylint/wheels/find-links/` and links `wheels/dist/` with SHA-256
  fragments. `.nojekyll` keeps Pages from filtering any path.
- GitHub release: tag `v4.1.0-dev0-league.3` with both wheels attached and `CHANGES.md` Part 3 as notes.
- slopdealer.com: `https://slopdealer.com/tools/pylint/` (tool 002), card on `/tools/`, deployed to Cloudflare
  Pages project `slop-dealer`.

Verify from a clean machine:

```bash
python -m venv t && . t/bin/activate
python -m pip install --find-links "https://slopdealer.github.io/Dealer-Style-Pylint/wheels/find-links/" "astroid==4.4.0.dev0+league.3"
python -m pip install --find-links "https://slopdealer.github.io/Dealer-Style-Pylint/wheels/find-links/" "pylint==4.1.0.dev0+league.3"
pylint --version          # pylint 4.1.0-dev0+league.3 / astroid 4.4.0-dev0+league.3
```

`SHA256SUMS` holds the wheel hashes; the find-links page pins the same hashes, so pip refuses anything else.

## Reversible decisions recorded in `RELEASE-STATUS.md`

- Fast exit is armed on CPython 3.11–3.14; collector pacing 10×, CPython 3.14 only. One-line reversals are in
  `pylint/_fast_exit.py` and `pylint/__init__.py`.
- V3's dependency-build diet is on for pylint's sequential run; it has no switch of its own because fully built
  trees are identical to stock (stated introspection-only contracts in `CHANGES.md` Part 3).
- Series patch 0042 (an incumbent mechanism that skipped an inference) stays reverted.

## Upstream

`series/` is the mechanism-per-patch series for maintainers (`series/APPLY.md`, `series/PR-ORDER.md`), with the
release repairs and V3 as single diffs on top (0059, 0060, 0061).
