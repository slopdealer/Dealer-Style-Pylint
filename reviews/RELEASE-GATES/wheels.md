# Release-gate report

## Outcome

**PASS.** Every requested packaging acceptance item passed on the RC2 release tree. The release bytes are
the `+league.2` wheels below; no upload was performed.

| Acceptance item | Result | Receipt |
|---|---|---|
| Rebuild Astroid and Pylint from BASE/RC2 with local labels | PASS | [`receipts/wheel-inspection.json`](receipts/wheel-inspection.json) |
| Apply the console entry-point metadata patch | PASS: `pylint = pylint._console:_run_pylint_console` | [`receipts/console-entry-point.patch`](receipts/console-entry-point.patch) |
| Wheel ZIP/RECORD/package-data/source identity | PASS | [`receipts/wheel-inspection.json`](receipts/wheel-inspection.json) |
| Byte reproducibility (second build) | PASS: both wheels byte-identical | [`receipts/build-reproducibility.json`](receipts/build-reproducibility.json) |
| Hash-pinned find-links index | PASS | [`find-links/index.html`](find-links/index.html) |
| Two-line installation document | PASS | [`INSTALL.md`](INSTALL.md) |
| Fresh 3.11, 3.13, and pinned 3.14 installs | PASS: pip check/import/package-data/version probes | [`receipts/install-3.11.json`](receipts/install-3.11.json), [`receipts/install-3.13.json`](receipts/install-3.13.json), [`receipts/install-3.14.json`](receipts/install-3.14.json) |
| Seven corpus phases through both entries | PASS: 63 processes; 42/42 installed-vs-stock comparisons | [`receipts/fresh-venv-parity.json`](receipts/fresh-venv-parity.json), [`receipts/parity-audit.json`](receipts/parity-audit.json) |
| Console ownership/fast-exit boundary | PASS: 21 cases, including coverage, output-file, thread, wrapper, and late-callback guards | [`receipts/console-boundary.json`](receipts/console-boundary.json) |

## Wheel bytes

- `astroid-4.4.0.dev0+league.2-py3-none-any.whl`: 318,538 bytes; SHA-256 `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75`.
- `pylint-4.1.0.dev0+league.2-py3-none-any.whl`: 603,056 bytes; SHA-256 `d765b5f9026520ce80f80b374412997134f248be3827481d197d739895effd49`.

The Pylint wheel contains `py.typed`, `testutils/testing_pylintrc`, RC2's `_console.py` and `_fast_exit.py`,
all four upstream console-script names, and the exact dependency `astroid==4.4.0.dev0+league.2`.

## Method and receipts

The staged projects start with pinned upstream packaging files and overlay the read-only
`/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/tree` package bytes. The supplied metadata patch is recorded
unchanged; builds used uv 0.12.17, isolated setuptools 84.0.0, `SOURCE_DATE_EPOCH=1704067200`, and
`taskset -c 42-43`.

Fresh uv venvs installed through the local `find-links/index.html` with the two exact pins. `pylint --version`
and `python -m pylint --version` show `pylint 4.1.0-dev0+league.2` and `astroid 4.4.0-dev0+league.2` on
3.11, 3.13, and 3.14.

The corpus used the pinned rcfile, `--jobs=1`, `--persistent=no`, `--score=n`, `--reports=n`, and JSON2.
Every route had empty stderr; normalized messages, all JSON2 statistics/message fields, and exit bitmasks
matched stock after only the allowed R0801 quoted-source-line normalization. The independent audit reproduced
all 63 stored stdout/stderr hashes and found 18 raw JSON matches plus 24 canonical-only matches.

The 21-case boundary receipt confirms the RECORD-owned console route fast-exits where eligible, declines for
coverage, output-file closers, live threads, wrappers, source shadows, duplicate metadata, and public/private
callers, and preserves the late callback's buffered output. The output-file case intentionally declines fast
exit per RC2's contract. Coverage 7.16.1 was installed only as a supplemental 3.14 witness after the fresh
install receipt was frozen.

The final artifact audit reran wheel inspection and index generation, matched both dist wheels to their
rebuilds and index hash fragments, verified both installation pins, and confirmed POST.txt is 1,513
characters (1,515 UTF-8 bytes).

No timing claim is made. Full upstream suites, Python 3.10/3.12, and non-Linux/non-CPython environments were
outside this mechanical packaging gate.

## Release action

These `+league.2` artifacts satisfy this gate and are ready for the next release assembly/publish review.
