# Exact maintainer import commands

The commands below use the replay-tested mailboxes in this directory. Every base is an exact SHA; `upstream/main` is intentionally not consulted while importing. The commit identity is synthetic release-work identity and may be rewritten by a publishing maintainer.

```bash
ARTIFACT_ROOT=/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/patch-series

git clone https://github.com/pylint-dev/astroid.git astroid
git -C astroid switch --detach b5051ff170e8fbe46ff217d21c837898a4209c04
git -C astroid switch -c league-pinned
git -C astroid am --3way "$ARTIFACT_ROOT"/mailboxes/astroid/league-pinned/*.patch
test "$(git -C astroid rev-parse 'HEAD^{tree}')" = d0542ce04fc7bb6ac3de01436d493f3c40295a22

git -C astroid switch --detach 37218dc3597c08336a8875a4bf261eafd4452f77
git -C astroid switch -c league-main
git -C astroid am --3way "$ARTIFACT_ROOT"/mailboxes/astroid/league-main/*.patch
test "$(git -C astroid rev-parse 'HEAD^{tree}')" = ba7a02e9c418b30c2d5e482da700323f0b60f7c3

git clone https://github.com/pylint-dev/pylint.git pylint
git -C pylint switch --detach 68f02810f61f79a1342b0286be804514706259ea
git -C pylint switch -c league-pinned
git -C pylint am --3way "$ARTIFACT_ROOT"/mailboxes/pylint/league-pinned/*.patch
test "$(git -C pylint rev-parse 'HEAD^{tree}')" = 5deae3c6200200291caceb16502ee4a806ad07dd

git -C pylint switch --detach 1ba4103715bf01dbc8e9a22b51dac341864751c4
git -C pylint switch -c league-main
git -C pylint am --3way "$ARTIFACT_ROOT"/mailboxes/pylint/league-main/*.patch
test "$(git -C pylint rev-parse 'HEAD^{tree}')" = 431f639f912106795b2942e1d985668b708001c4
```

The mailboxes were independently replayed from those four bases with exactly `git am --3way`, and the assertions above are their verified Git tree IDs. The `league-main` SHAs are frozen audit tips. If upstream advances, import at the recorded SHA first and rebase the resulting branch.

The four full-history bundles can instead be cloned directly:

```bash
ARTIFACT_ROOT=/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/patch-series
git clone -b league-pinned "$ARTIFACT_ROOT/bundles/astroid-league-pinned.bundle" astroid-league-pinned
git clone -b league-main "$ARTIFACT_ROOT/bundles/astroid-league-main.bundle" astroid-league-main
git clone -b league-pinned "$ARTIFACT_ROOT/bundles/pylint-league-pinned.bundle" pylint-league-pinned
git clone -b league-main "$ARTIFACT_ROOT/bundles/pylint-league-main.bundle" pylint-league-main
```

Verify their transport hashes from the artifact root with:

```bash
sha256sum -c receipts/bundle-sha256.txt
```

`series/series` is the global one-mechanism order. Two mechanisms span both projects, so the per-project mailbox counts sum to more than the global mechanism count. Patches 0056 and 0057 are deliberately the collector-pacing and fast-exit tail; patch 0058 is their runtime-only integration hardening. A maintainer can stop before 0056 to take only the ordinary lint/source mechanisms; process-policy adopters should take 0056–0058 together.

The integration-hardening deliverable is runtime-only by contract. Its private console target is activated in a release wheel only by the sibling metadata patch `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-2/integration-hardening/console-entry-point.patch`; these repository branches intentionally do not smuggle that packaging change into `patch.diff`.
