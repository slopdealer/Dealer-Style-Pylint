# Wheels-v3 release-gate report

## Outcome

**PASS — all requested packaging acceptance items passed on the final `+league.3` wheel bytes.**

- **PASS — rebuild and labels:** Astroid and Pylint wheels built from BASE as `+league.3`; [wheel-inspection.json](receipts/wheel-inspection.json) records ZIP/RECORD/source identity and hashes.
- **PASS — console entry point:** wheel metadata targets `pylint._console:_run_pylint_console`; [console-boundary.json](receipts/console-boundary.json) passes 21 ownership/decline cases.
- **PASS — find-links and fresh installs:** hash-pinned [index.html](find-links/index.html) and two-line [INSTALL.md](INSTALL.md); fresh CPython 3.11/3.13/pinned 3.14 receipts all pass.
- **PASS — both-entry corpus parity:** [fresh-venv-parity.json](receipts/fresh-venv-parity.json) records 63 processes and 42/42 installed-vs-stock comparisons across seven phases, with matching normalized JSON2 and exits.
- **PASS — version and reproducibility:** both entries report the `+league.3` labels; [build-reproducibility.json](receipts/build-reproducibility.json) records byte-identical second builds.

No uploads or external publication actions were performed. No timing claim is made by this packaging gate.

## Scope and acceptance mapping

- Rebuild Astroid and Pylint from `RELEASE-RC2/tree-v3` with local labels `+league.3`.
- Apply the supplied console-entry metadata patch so the installed `pylint` script targets `pylint._console:_run_pylint_console`.
- Regenerate a hash-pinned `find-links/index.html`, install from it into fresh CPython 3.11, 3.13, and pinned 3.14 environments.
- Run all seven corpus phases through both `pylint` and `python -m pylint`, comparing normalized JSON2 and exit status to stock.
- Verify `pylint --version`, wheel hashes, and byte-for-byte reproducibility from a second build.

Receipts are linked in the outcome and detailed gate sections below.

## Preparation receipt

The protected inputs are `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC2/tree-v3` (BASE), the pinned packaging trees under `/opt/zkgolf/corpus/Leagues/fireworks-deepseek/pylint-v5/workspace/upstream`, and the supplied patch at `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-RC/repair/packaging-metadata/console-entry-point.patch`. The reusable RELEASE-2 lane contains the build recipe, inspection/parity scripts, and prior uv environments. Its scripts are being copied into this scratch lane and adjusted mechanically for `+league.3`, the `_console:_run_pylint_console` target, and this lane's receipts; protected inputs remain read-only.

Scratch staging completed: upstream project metadata and resources were copied, BASE's Astroid and Pylint runtime packages overlaid, and `pylint/py.typed` plus `pylint/testutils/testing_pylintrc` restored. The supplied patch is retained at `receipts/console-entry-point.patch` (SHA-256 `26dc9907860bd296a5f523361b08bf018133128df53733e9cc5c7e7068db33ab`). The staged local labels are `4.4.0-dev0+league.3` and `4.1.0-dev0+league.3`; Pylint metadata has the exact paired Astroid requirement and the requested console target. A preliminary checker error resulted solely from passing TOML to Python's parser; Python source checks are rerun separately below.

The corrected source/TOML verification passed on the reusable CPython 3.11 interpreter. Staging contains 99 Astroid and 183 Pylint Python files plus the two required Pylint package-data files.

Both wheels built successfully with uv 0.12.17's cached build isolation, `SOURCE_DATE_EPOCH=1704067200`, and affinity 42–43. Build commands were `uv build --offline --wheel --out-dir dist src/astroid` and the corresponding Pylint command; output names are the expected `+league.3` `py3-none-any` wheels.

Wheel inspection passed: [receipts/wheel-inspection.json](receipts/wheel-inspection.json) verifies ZIP integrity, every `RECORD` hash and size, metadata versions and `Requires-Python`, exact `astroid==4.4.0.dev0+league.3`, the four Pylint entry points with `pylint = pylint._console:_run_pylint_console`, package data, and byte-exact identity of all staged Python files. The hashes are Astroid `13c1050e907523251204af121ed2ed14ae1142b251024bd6fc74e6c07ae5bdd3` (334,092 bytes) and Pylint `55d6c0090e594c50fcfe5c869327e21cc9a5f7aea5fdda3892f83987b900fe0f` (603,672 bytes).

[find-links/index.html](find-links/index.html) was regenerated from those hashes, with relative sibling `dist/` links and `data-requires-python=">=3.10.0"`. [INSTALL.md](INSTALL.md) now contains the two exact `+league.3` pip commands.

Fresh-install receipts [install-3.11.json](receipts/install-3.11.json), [install-3.13.json](receipts/install-3.13.json), and [install-3.14.json](receipts/install-3.14.json) all pass. The venvs are CPython 3.11.16, 3.13.15, and pinned 3.14.0; each installed Astroid then Pylint from the local page, passed `pip check`, imported the local packages, reported both local labels, recorded exactly one generated `pylint` launcher, and exposed all four console entry points. The installed metadata target is `pylint._console:_run_pylint_console` in every version.

The full matrix receipt [fresh-venv-parity.json](receipts/fresh-venv-parity.json) is PASS: 63 processes (3 routes × 7 phases × 3 Python versions), empty stderr, valid JSON2, and 42/42 installed-vs-stock comparisons matching normalized messages and exit bitmasks. Both installed entries matched one another on every phase and version. The runner used the pinned corpus cwd, league rcfile, `--jobs=1 --persistent=no --score=n --reports=n --output-format=json2`, `PYTHONHASHSEED=0`, and CPUs 42/43.

Independent audit [parity-audit.json](receipts/parity-audit.json) passed without rerunning Pylint: all stored raw and normalized hashes, complete JSON2 statistics and message fields after only the established R0801 quoted-line normalization, empty stderr, and exit codes were reproduced. Of 42 installed comparisons, 18 raw JSON documents were identical and 24 differed only in the permitted R0801 representation/order while canonical comparison passed.

The BASE lifecycle implementation was reviewed before the console witness: `pylint._console:_run_pylint_console` performs RECORD ownership checks and uses the strict FastExit boundary on eligible CPython 3.14 console launches; output closers, pre-existing callbacks, live threads, wrappers, and copied scripts decline automatically. The adapted witness below records those decisions and uses only CPUs 42/43.

For the supplemental lifecycle-only witness, coverage 7.16.1 (already present in the reusable prior 3.14 environment) was copied into the scratch 3.14 venv after the fresh-install receipt had been frozen. The required fresh-install/parity environments were not modified by this addition.

The final-wheel boundary receipt [console-boundary.json](receipts/console-boundary.json) is PASS for 21 cases on affinity [42, 43]. Direct, PATH, symlink, and `python SCRIPT` launches reached the owned 3.14 fast path; copied scripts, raw `exec`, `runpy`, private/public callers, source shadows, duplicate metadata, pre-existing callbacks, and live threads declined. Console and module output files were complete and equal. The strict console path declined on output closers and a late plugin atexit callback, preserving the callback's buffered bytes; coverage 7.16.1 retained data; 3.11 and 3.13 fell back to ordinary finalization.

Reproducibility receipt [build-reproducibility.json](receipts/build-reproducibility.json) is PASS. A second offline uv build using the same staged inputs, `SOURCE_DATE_EPOCH=1704067200`, uv 0.12.17/setuptools 84.0.0, and CPUs 42–43 produced byte-identical files: Astroid 334,092 bytes / `13c1050e907523251204af121ed2ed14ae1142b251024bd6fc74e6c07ae5bdd3`; Pylint 603,672 bytes / `55d6c0090e594c50fcfe5c869327e21cc9a5f7aea5fdda3892f83987b900fe0f`.
