# Packaging report

## Outcome

**Packaging is complete, but these exact BASE-wheel hashes are assembly inputs, not publishable release bytes.** Two locally versioned pure-Python wheels are structurally clean, reproducible, installable through the static find-links page, and corpus-parity clean in genuinely fresh CPython 3.11.16 and 3.13.15 environments. The exact-wheel 3.14 boundary matrix also reproduces BASE's known late-callback buffered-output loss; the Phase-2 hardening patch and its explicit switches must therefore be assembled before the final rebuild.

`astroid-4.4.0.dev0+league.1-py3-none-any.whl` is 314,827 bytes (SHA-256 `29dccdf2fb1c5c40d8d8a4faf80c05956d786fef2f64bc2d40f97c397259dfd5`). `pylint-4.1.0.dev0+league.1-py3-none-any.whl` is 603,649 bytes (`0c291c20abdfb1fdb532951e35672ce102fd852a3e5e3ff9f8fdc08f4c7d66e6`). Nothing was uploaded.

## Method

The governing release plan and the S024-S026 reviews were read first. S024 discovered that interpreter teardown dominates much of the judge wall clock; S025 measured the incumbent at about 24% less time with the exit hook disabled and 46.9% less whole-command time through `python -m pylint`; S026 left S025 as BASE and identified wheel entry-point metadata as the delivery layer for console-script parity.

Prior RELEASE-1 work supplies uv-managed CPython 3.11 and 3.13 environments and a proven seven-phase invocation/oracle-comparison method. Those results concern source-tree overlays from S022, not installed S025 wheels, so this report will treat wheel contents and installed behavior as new evidence rather than carrying parity forward.

The exact source versions are `astroid 4.4.0-dev0` and `pylint 4.1.0-dev0`, canonically `4.4.0.dev0` and `4.1.0.dev0`. The chosen local versions are therefore `4.4.0.dev0+league.1` and `4.1.0.dev0+league.1`, which sort above their matching public dev versions while retaining those public versions. Pinned Pylint metadata requires `astroid>=4.2.0b5,<=4.3`, which cannot resolve with the paired 4.4.0.dev0 tree; the wheel metadata therefore binds the paired locally versioned Astroid exactly.

This follows the [PyPA version-specifier standard](https://packaging.python.org/en/latest/specifications/version-specifiers/#local-version-identifiers): a downstream/private patched build appends `+<local label>` to the public version, and an exact `==` clause containing a local label compares that label. The exact metadata baselines are the pinned [Pylint pyproject](https://github.com/pylint-dev/pylint/blob/68f02810f61f79a1342b0286be804514706259ea/pyproject.toml) and [Astroid pyproject](https://github.com/pylint-dev/astroid/blob/b5051ff170e8fbe46ff217d21c837898a4209c04/pyproject.toml); all claims about the build inputs were checked against the local protected copies, not live `main`.

Pinned upstream packaging defines `pylint`, `pylint-config`, `pyreverse`, and `symilar` console scripts. It explicitly includes `pylint/py.typed` and `pylint/testutils/testing_pylintrc`; the package-only incumbent omits those resources, so the build staging tree must restore them from pinned stock. S026's installed-artifact construction further shows that a safe console teardown route needs a private target bound to the installer-generated `pylint` script through the wheel's `RECORD`; changing public `run_pylint` would arm embedders and is not acceptable.

The reusable uv interpreters are CPython 3.11.16 and 3.13.15. A path census confirms BASE's Astroid package has the same 97 paths as stock. BASE Pylint adds `checkers/_b24_reassign.py` but omits exactly seven pinned package resources: the five extension `.rst` files, `py.typed`, and `testutils/testing_pylintrc`. Staging overlaid BASE code on pinned upstream packaging so the resources declared by wheel metadata were retained.

The active league contract requires complete normalized JSON2 message identity and matching exit bitmasks. It also states that any lifecycle fast path must fall through to stock behavior on Python 3.10-3.13. Thus the requested 3.11/3.13 fresh-install runs validate ordinary installed behavior; the installer-owned console fast path, if staged, is eligible only on the measured CPython 3.14 runtime.

Scratch staging now overlays S025 runtime packages on the complete pinned upstream project trees. Before any metadata edit, `diff -qr --strip-trailing-cr` found Astroid identical to BASE and Pylint identical apart from the seven restored resources listed above.

These artifacts intentionally remain the packaging lane's BASE build. The parallel integration-hardening lane owns the release opt-out switches and stricter lifecycle guards, and the release plan assigns their assembly to Phase 2. Consequently, the wheel recipe and installed-byte evidence here are reusable, but the current wheel hashes are not publication hashes: the operator must apply that patch and rebuild/re-run this gate.

After its installation and parity receipts were frozen, the supplemental CPython 3.14 venv received coverage 7.16.1 solely for the exact-wheel lifecycle boundary test. The required 3.11/3.13 environments remain the freshly installed states recorded in their receipts.

A final scope audit identified six pip HTTP-cache objects created outside scratch by that supplemental install and removed those exact objects. Concurrent work repopulated the shared cache with newer objects moments later; those were left untouched. This lane's intended and retained artifacts are all under the assigned scratch directory.

The staged packaging delta changes only the two version strings, Pylint's Astroid requirement, the `pylint` console target, a CPython-3.14 guard in `__main__`, and one new private console module. The private route proves that the imported package and installer-generated executable belong to the same installed distribution through `RECORD`, rejects source shadows/copies/runpy/raw-exec, pre-existing callbacks, live threads, non-Linux/non-CPython, and Python 3.10-3.13, then uses `exec` to enter the existing `python -m pylint` process-owning path. Every declined case calls the unmodified public `run_pylint`; embedders are not armed.

Both wheels were built with uv 0.12.17/setuptools 84.0.0, `SOURCE_DATE_EPOCH=1704067200`, and affinity 62-63. Archive inspection verifies valid ZIPs and every wheel `RECORD` hash/size, exact identity for all 97 staged Astroid and 182 staged Pylint Python files, `py3-none-any`/purelib tags, `Requires-Python >=3.10.0`, the exact paired Astroid dependency, and all four upstream command names. Pylint carries the two resources its upstream `package-data` declares: `py.typed` and `testutils/testing_pylintrc`. The five source-tree extension `.rst` files are not included by upstream wheel configuration and are likewise absent here.

An independent second build with the same inputs reproduced both wheels byte-for-byte and therefore reproduced both SHA-256 digests.

The final consistency pass regenerated the index and reran wheel ZIP/RECORD/source-identity inspection, the independent 63-output parity audit, and all 21 console-boundary cases. Every expected positive gate and the intentional BASE-residual witness reproduced; the wheel hashes above were unchanged. `POST.txt` is 1,801 characters, below the 2,200-character limit.

`find-links/index.html` is a static page whose two relative links point to sibling `dist/` wheels and carry their SHA-256 fragments plus `data-requires-python`. `INSTALL.md` gives separate exact-pinned Astroid and Pylint install commands, suitable for the same layout on GitHub Pages, and the local file URL used for validation.

Fresh uv-seeded environments ran those two pip commands through the HTML page itself. Both `pip check` runs passed; imports resolved inside the new venvs; distribution metadata reported canonical local labels; the generated `pylint` executable appeared once in the installed Pylint `RECORD`; and all four entry points plus both package-data files were present.

All four generated executables were also launch-smoked on CPython 3.13. `pylint --version`, `pyreverse --version`, and `symilar --help` returned 0; the explicitly experimental `pylint-config --help` reached its parser and returned 32 while printing usage, exactly as the same generated launcher does when forced to import pinned-stock Pylint/Astroid.

The required corpus gate used one process at a time on CPUs 62/63 and made no timing claim. For CPython 3.11 and 3.13 and each of the seven canonical phases, it generated a pinned-stock source oracle, then ran the installed wheel through both `python -m pylint` and `pylint` with the exact rcfile/options. All 42 required processes produced valid JSON2 and empty stderr. All **28/28 required installed route/phase comparisons** matched the stock oracle's normalized messages and exit bitmask; both installed entry points matched one another. The same gate was additionally run on the pinned CPython 3.14 judge interpreter so that the installer-owned route was exercised, bringing the total to 63 processes and **42/42 installed comparisons**.

An independent second reader reproduced every stored stdout/stderr hash, normalized hash, and exit code. It also compared complete JSON2 statistics and every message field after only the established R0801 header normalization. All passed. Of the 42 total installed comparisons, 15 JSON documents were byte-identical to stock and 27 differed only in nondeterministic R0801 rendering/order.

The exact installed CPython 3.14 wheel then ran a 21-case functional console-boundary matrix, without timing. Direct, PATH, symlink, and `python SCRIPT` forms reached the module fast exit; copied scripts, raw `exec`, runpy, private calls, public API calls, source shadows, duplicate distribution metadata, pre-existing callbacks, and a live thread declined or left their caller in control as appropriate. CPython 3.11/3.13 also declined. Console and module multi-reporter files were both complete and byte-identical to their stdout (1,398 bytes). A real coverage 7.16.1 run forced ordinary finalization, emitted no stderr, and saved measurements for all 182 installed Pylint Python files.

That matrix also reproduced the known BASE residual that Phase 2 must repair: a plugin callback registered during lint ran, wrote 14 bytes to an open buffered file, and the terminal hook then used `os._exit`, leaving the file at 0 bytes. The declined copied-script control finalized normally and preserved all 14 bytes. This is why the current hashes must not be published even though lint-result parity passes.

Both version commands were identical within each environment and showed the local labels:

```text
pylint 4.1.0-dev0+league.1
astroid 4.4.0-dev0+league.1
```

## Receipts

- `STATUS.md` records each completed step.
- Prior environment/method precedent: `/opt/zkgolf/corpus/Leagues/scouts/RELEASE-1/version-matrix/REPORT.md`.
- Pinned packaging inputs: `/opt/zkgolf/corpus/Leagues/fireworks-deepseek/pylint-v5/workspace/upstream/{astroid,pylint}/{pyproject.toml,MANIFEST.in}`.
- S026 installed-console recipe: `/opt/zkgolf/corpus/Leagues/fireworks-deepseek/pylint-v5/workspace/teams/T2/S026/M002/candidate-review-B20/experiments/LEDGER.md`.
- Build staging: `src/astroid/` and `src/pylint/`.
- Frozen packaging code/metadata delta: `receipts/packaging-source.patch`; the stock resources restored around the BASE package overlay are enumerated above and checked in `receipts/wheel-inspection.json`.
- Wheel structure and hashes: `receipts/wheel-inspection.json`; validator: `scripts/inspect_wheels.py`.
- Independent byte-for-byte rebuild: `receipts/build-reproducibility.json`; rebuilt artifacts are under `build-work/repro-dist/`.
- Wheels: `dist/astroid-4.4.0.dev0+league.1-py3-none-any.whl`, `dist/pylint-4.1.0.dev0+league.1-py3-none-any.whl`.
- Installer artifacts: `find-links/index.html`, `INSTALL.md`; generator: `scripts/generate_find_links.py`.
- Fresh install receipts: `receipts/install-3.11.json`, `receipts/install-3.13.json`, and the supplemental `receipts/install-3.14.json`; runner: `scripts/create_fresh_venvs.py`.
- Corpus/version summary: `receipts/fresh-venv-parity.json`; all 126 raw stdout/stderr files: `receipts/parity/{3.11,3.13,3.14}/{stock,module,console}/`; runner: `scripts/validate_installed_corpus.py`.
- Independent raw-output audit: `receipts/parity-audit.json`; reader: `scripts/audit_parity_receipts.py`.
- Exact-wheel console matrix and fixtures: `receipts/console-boundary.json` and `receipts/console-boundary/`; runner: `scripts/test_console_boundary.py`.

## What remains untested

The requested fresh-install and corpus checks are complete. These exact wheels were not run through full upstream suites, CPython 3.10/3.12 installs, Windows/macOS/PyPy, remote HTTP hosting, `Run(exit=False)`, or a signal/supervisor witness. More importantly, they do not contain the separate integration-hardening patch, its env/CLI opt-outs, or its strict late-callback guard. The fast path intentionally declines on the required 3.11/3.13 versions; the added 3.14 corpus pass proves result parity through its eligible installed route but makes no teardown-performance claim. No timings were taken in this lane, so no whole-command or hook-disabled number is claimed.

## Release recommendation

Apply integration-hardening to the staged BASE, rebuild both wheels with this recipe, rerun the fresh-install/parity/boundary gates, and publish only the replacement hashes if the late-buffer and switch witnesses pass.
