# Publishing this release (operator steps; nothing here is done by an agent)

Everything in this directory is final and verified. Publishing is three mechanical steps plus one
edit. Order matters only for step 3 (the find-links URL must exist before the install lines work).

## 1. Choose the location and fill the two placeholders

Pick the GitHub `OWNER/REPOSITORY` for this release. Replace `OWNER` and `REPOSITORY` in:

- `README.md` (the two `pip install` lines)
- `INSTALL.md` (same two lines)
- `wheels/INSTALL.md` (same)

Nothing else in the tree references the location.

## 2. Create the repository from this directory

```bash
cd H:/Projects/Leagues/release
git init -b main          # already done if .git exists
git add -A && git commit -m "Pylint + Astroid league build: 43.5% faster python -m pylint on the league corpus, diagnostics identical to stock"
gh repo create OWNER/REPOSITORY --public --source=. --push
```

## 3. Host the wheels behind the find-links page

Two options; the `pip install` lines assume GitHub Pages at `https://OWNER.github.io/REPOSITORY/find-links/`.

**GitHub Pages (matches the install lines as written).** Settings → Pages → deploy from branch `main`,
folder `/` (root). The page `wheels/find-links/index.html` links the two wheels in `wheels/dist/` with
hash fragments. Then change the URL in the install lines from `.../find-links/` to
`.../wheels/find-links/`, or move `wheels/find-links` and `wheels/dist` to the repository root.

**GitHub Releases (alternative).** `gh release create v4.1.0-dev0+league.2 wheels/dist/*.whl --notes-file CHANGES.md`,
then regenerate the find-links page against the release asset URLs (`wheels/scripts/generate_find_links.py`)
and point the install lines at wherever that page is served.

Verify from a clean machine before announcing:

```bash
python -m venv t && . t/bin/activate
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "astroid==4.4.0.dev0+league.2"
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "pylint==4.1.0.dev0+league.2"
pylint --version          # must print pylint 4.1.0-dev0+league.2 / astroid 4.4.0-dev0+league.2
```

SHA-256 sums of the wheels are in `SHA256SUMS`; the find-links page pins the same hashes, so pip refuses
anything else.

## 4. slopdealer.com

`SLOPDEALER-PAGE.md` is the page draft with the final numbers; it links to the repository. Fill the same
`OWNER/REPOSITORY` there.

## What the operator decided on the evidence (recorded in `RELEASE-STATUS.md`; reversible)

- Fast exit is armed on CPython 3.11–3.14 (the safe repair had 3.14 only). Reverse: one line in
  `pylint/_fast_exit.py`, rebuild.
- Collector pacing 10×, CPython 3.14 only.
- CPython 3.10 is installable and produces identical diagnostics; the README states its 6.8% peak-memory
  growth and recommends 3.11+ for the performance claim.
- Series patch 0042 (an incumbent mechanism that skipped an inference) is reverted; without it the release
  matched stock on pandas exactly.

## Upstream

`series/` is the mechanism-per-patch series for maintainers (`series/APPLY.md`, `series/PR-ORDER.md`). The
two release repair patches (0059, 0060) are single diffs; splitting them into mechanism commits is optional
follow-up work.
