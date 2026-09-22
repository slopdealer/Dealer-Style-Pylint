# Pylint + Astroid league build (release candidate RC2)

> Publishing: replace `OWNER`/`REPOSITORY` in the two install lines (see `PUBLISH.md`). Every number in
> this file is final and carries its receipt.

A drop-in build of Pylint and Astroid. Install the two wheels in place of the upstream packages and run the
same `pylint ...` or `python -m pylint ...` command, configuration, pragmas, plugins and CI you already use.
Diagnostics are identical to upstream on every corpus and test suite we ran; the command finishes sooner.

**Headline (CPython 3.14.0, `python -m pylint`, release defaults):** the release tree used **43.67% less
whole-command wall time** than pinned stock Pylint 4.1.0-dev0 plus Astroid 4.4.0-dev0 on the frozen
249-file, seven-phase league corpus, winning 42 of 42 paired rounds, with a 7.1% smaller peak RSS. Most of
that is the two process-level mechanisms: the same bytes with both switches off (stock exit, stock
collector) save 13.1% on six paired rounds, which is the lint-time part. The table below gives both numbers
for every Python version. The judge result is `reviews/RC2/RC2-REPORT.md` (confirmation section); the
machine-readable receipt is benchmark job `b404ec9d293a4eab87685f0b954dd419`.

Both packages carry a PEP 440 local version label (`+league.2`). Nothing about the import names, the
console scripts or the configuration model changes.

**What "stock" means here.** The build is cut from upstream `main` at astroid `b5051ff1` and pylint `68f02810`
(the pinned commits in `series/APPLY.md`, versions 4.4.0.dev0 and 4.1.0-dev0), not from a PyPI release. Every
comparison in this document is against exactly those commits with the same dependency set. If you come from
pylint 4.0.x you also receive upstream's changes since that release; the league's own changes are the ones in
`CHANGES.md` and `series/`.

**Platforms.** All measurements are Linux x86-64 (the box described under Method). The wheels are pure Python
(`py3-none-any`). On Windows 10 with CPython 3.14.0 a fresh venv install of these wheels passed a smoke test:
both `pylint` and `python -m pylint` report the league versions with exit 0, and linting a 300-line file
produced identical messages and exit status at the defaults, with `--fast-exit=no --gc-multiple=1`, and with
`PYLINT_FAST_EXIT=0 PYLINT_GC_MULTIPLE=1`. No Windows or macOS timing is claimed.

## Install

```console
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "astroid==4.4.0.dev0+league.2"
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "pylint==4.1.0.dev0+league.2"
```

Install both, as a pair; the Pylint wheel pins the matching Astroid wheel exactly. `INSTALL.md` has the
exact lines and the local `file://` form. The wheels in `wheels/dist/` were built twice from the release
tree and are byte-identical:

| wheel | SHA-256 |
|---|---|
| `astroid-4.4.0.dev0+league.2-py3-none-any.whl` | `74500fd8a370a9efa330ad848a686c9bc728a12020a962239c29c309c3749e75` |
| `pylint-4.1.0.dev0+league.2-py3-none-any.whl` | `9a6718f1dacf6b3fec59ef2638bf8b9cb9eb415c45609e25a181ef8a2c53c650` | Fresh `uv` installs on CPython 3.11,
3.13 and 3.14 ran the seven corpus phases through both `pylint` and `python -m pylint` with 42/42
normalized message, statistics and exit-code comparisons equal to stock (`wheels/receipts/`).

To go back: `pip install --force-reinstall "pylint==<your version>" "astroid==<your version>"`.

## What changes behaviour, and how to switch it off

Everything in this build is a pure optimisation except two mechanisms that change process behaviour. Both
are on by default, both decline automatically where their witnesses found a risk, and each has one
environment variable and one command-line option.

**Fast exit.** When `python -m pylint` is launched by the interpreter itself and Pylint owns the process
status, the process returns its exit code without asking CPython to tear down the Astroid graph the
operating system is about to reclaim. Reporter output files are closed and flushed first. It declines
when anything else owns the process: an `exec` or `runpy` wrapper, a test harness, an embedder calling
`run_pylint()` or `pylint.lint.Run`, coverage or tracing, a live non-daemon thread, a pre-existing or
later-registered `atexit` handler, or an unsupported interpreter (CPython 3.11–3.14 are supported). The
one stated contract: with fast exit taken, `__del__` finalizers on cyclic plugin objects do not run at
exit. An `atexit` handler registered before Pylint starts (the `coverage run` shape) makes the shortcut decline
on both entry points. A handler registered during the lint has already run when the shortcut fires (`atexit`
is last-in-first-out); on `python -m pylint` the shortcut is then still taken, so output such a handler left in
an unflushed buffered file is lost (flush what you write), while the installed `pylint` script is stricter and
declines. `logging.shutdown`, registered whenever `logging` is first imported, is handled on both routes: the
boundary imports `logging` up front, accounts for that callback exactly, and calls `logging.shutdown()` before
exiting so buffered log handlers are flushed and closed.

```console
PYLINT_FAST_EXIT=0 pylint ...
pylint --fast-exit=no ...
```

**Collector pacing.** During a Pylint command the young-generation garbage-collection threshold is raised
by a factor of 10 and restored before the command returns. Stated contract: the collector is process-global,
so a raw `_thread` started before the command observes the raised threshold for the command's duration
(a `threading.Thread` makes pacing decline). The multiple was chosen from a SciPy peak-RSS sweep: at 10×
the peak stays within +10% of stock on the heaviest project we found; 25× and 50× do not. It is armed only
on CPython 3.14, the interpreter it was measured on; other versions keep the stock collector settings.

```console
PYLINT_GC_MULTIPLE=1 pylint ...
pylint --gc-multiple=1 ...
```

Command-line values take precedence over the environment. Invalid values take the stock path. Both
switches have regression tests (`pylint/tests/release_rc/`). `CHANGES.md` describes every behaviour
change and every stated contract in this release.

## Entry points and the number each receives

| Entry point | Fast exit | Pacing | Measured saving vs stock |
|---|---|---|---|
| `python -m pylint` | yes, when the interpreter launched the module | yes | 43.67% whole-command, 42/42, CPython 3.14 (judge, 42 rounds) |
| installed `pylint` console script | yes: the script routes through the process-owning module boundary (`pylint._console`) with the same guards | yes | **37.64%** whole-command vs stock's installed console script, 6/6 (six rounds, fresh venvs; table below) |
| `run_pylint()` / `pylint.lint.Run(...)` from your own code | no (never armed for callers) | yes, for the duration of the command | lint-time saving only; no separate number claimed |

Installed wheels in fresh venvs (stock installed from the pinned upstream trees), six paired seven-phase rounds, CPU 42, output identical across all four arms and every round: yes:

| entry point (installed) | stock median | league median | saved | wins | peak RSS vs stock |
|---|---:|---:|---:|---:|---:|
| `pylint` console script | 42.639 s | 26.588 s | **37.64%** | 6/6 | +6.8% smaller |
| `python -m pylint` | 42.735 s | 23.971 s | **43.89%** | 6/6 | +6.8% smaller |

The console script gets the same treatment because the wheel's entry point is defined as the owned module
route rather than the public `run_pylint` function; the 21-case console boundary witness (RECORD ownership,
wrappers, threads, coverage, output files, late plugin output) is in `wheels/receipts/console-boundary.json`.

## Python versions

Two-part numbers, per version, on the release bytes, six paired seven-phase rounds each, `python -m pylint`,
whole-command with the release defaults / the same bytes with both switches off:

| CPython | Suites vs stock | Whole-command saved | Switches-off saved | Peak RSS vs stock |
|---|---|---:|---:|---:|
| 3.10.21 | identical | 12.76% (6/6) | 12.49% (6/6) | **6.8% larger** |
| 3.11.16 | identical | 31.15% (6/6) | 12.01% (6/6) | 4.1% smaller |
| 3.12.14 | identical | 33.15% (6/6) | 12.11% (6/6) | 7.1% smaller |
| 3.13.15 | identical | 36.32% (6/6) | 14.35% (6/6) | 5.3% smaller |
| 3.14.0 | identical | 45.61% (6/6); **43.67% on the judge's 42 rounds** | 13.11% (6/6) | 5.6% smaller (7.1% on the judge) |

"Identical" means the full astroid and pylint upstream suites give the same pass/fail set as stock on that
interpreter, after the two documented pyreverse fixture refreshes (`reviews/RELEASE-GATES/version-matrix.md`).
The 3.11–3.13 rows come from the per-version instrument on the release bytes (`reviews/RC2/timing-final-ver.txt`);
the 3.10 and 3.14 rows from the version-matrix gate.

Reading the table: fast exit is armed on CPython 3.11–3.14 and collector pacing on 3.14 only; on 3.10 the
saving is the lint-time part alone. Each 3.11–3.13 row was witnessed on that interpreter: seven-phase parity
equal to stock, no cyclic-finalizer event at the default, the finalizer restored by `PYLINT_FAST_EXIT=0`, the
raw-exec wrapper keeping its own exit status. **CPython 3.10:** diagnostics and suites are identical and the
command is 12.8% faster, but peak memory grows by 6.8% on this corpus (measured, not explained; the earlier
validation of the unrepaired tree saw 2.4%). If memory matters more than time on 3.10, stay on stock there.

## Plugins, parallel jobs and modes

On the installed wheels (`reviews/RELEASE-GATES/plugins-modes.md`): pylint-django on Django, pylint-celery
on Celery and a custom transform-plus-inference-tip plugin all produce output identical to stock at both entry
points (8 of 8 rounds each); persistent mode cold and warm, single-file runs and `pylint --version` match; the
lifecycle matrix (coverage, runpy wrappers, embedders, a live thread, pytest-pylint, pre-commit, JSON2 to a
file) passes 39 of 39 cells at the defaults and with each opt-out form. Two known limitations, both shared
with stock: `--jobs=4` output for the web and Werkzeug phases is not byte-identical from run to run inside
either tree (the parallel scheduler orders some messages differently), and pylint-pytest's JSON2 serialization
fails identically on stock and on this build.

## Other projects

Django, SciPy, pydantic and Ansible slices, twelve balanced paired rounds each, `python -m pylint`, CPython 3.14
(`reviews/RELEASE-GATES/third-corpus.md`): every one of the 312 processes produced output identical to stock
after normalization, and the combined slice saved **48.1% whole-command / 39.8% with the exit shortcut off**,
12 of 12 rounds each. SciPy's peak RSS at the release defaults is 2.5% *below* stock (the 10× pacing choice was
made on this project; 50× would have tripled it).

**pandas.** The unrepaired incumbent emitted a false `comparison-with-callable` on `pandas/core`; this release
emits exactly stock's messages on the pandas files we checked (dtypes, indexes, internals: 599 of 599 identical). One
incumbent mechanism that skipped an inference whose value was unread was reverted for this, because the skipped
inference's side effects changed what a later checker saw. That class of change is called out in `CHANGES.md`.

## What is in the tree

Mechanism families, all with diagnostics identical to stock on the corpus, both upstream test suites and
the 20-case maintainer witness matrix (`reviews/semantic/`):

- **Process exit** (above). Interpreter finalisation was 27–50% of the wall time of a pylint command on
  this corpus after the result had already been written.
- **Collector pacing** (above). The web phase ran 871 young collections at stock settings.
- **Ancestry memo.** A context-free MRO memo that validates its inputs on every hit and refuses
  chain-dependent stores; the exception-subclass answer is derived from it.
- **Rare-node module summaries.** Per-module bits recording whether `Global`/`Nonlocal`/`Fixme`-relevant
  nodes exist, with exact-identity provenance so a plugin transform that grafts such nodes in place retires
  the summary.
- **Transform dispatch.** `Call` brain predicates are indexed by callee spelling with an ordered fallback
  for unknown extensions.
- **Inference plumbing.** Lexical-owner shortcut for delayed attributes, path-restoration object instead of a
  context manager, direct result loops, tuple traversal without a closure.
- **Checker prefilters.** Byte prefilters for bidirectional-Unicode markers, indexed trailing-comma scan,
  token-wrapper reuse, gated encoding checks, hoisted pragma constants.
- **Line positions and rendering.** Derived line positions retained only where needed, namedtuple rendering,
  scalar defaults, list-literal rendering.

`CHANGES.md` has the exact list per stage. Ten mechanisms that the maintainer review found unsound in the
league's incumbent were removed or repaired before this release; the repaired forms are re-witnessed, and
the seven that stayed out (with their measured cost) are listed in `reviews/RC2/RC2-REPORT.md`.

## Method

The promotion judge runs a frozen source tree against pinned stock over seven real package phases from a
249-file corpus (Flask startup, Werkzeug, Jinja2, Click, Flask+Requests+urllib3, Rich, Click with all
extensions) on an isolated core. Each phase is a fresh process with `--jobs=1 --persistent=no --score=n
--reports=n --output-format=json2` and a fixed rcfile; the parent records wall time and peak RSS. Rounds
alternate order; the reported number is the median over rounds of the per-round paired percentage of the
seven-phase sum. Every arm's output is compared to a stock oracle (890 units for the confirmation) before
any time is counted. Promotion needs 29 of 42 wins, at least 0.1% saved, and peak RSS within 2% of stock
(a memory increase must be bought at two points of speed per point of memory).

Per-version and gate timings use the same phases and the same paired method at six rounds.

## Upstream path

`series/` holds a mechanism-per-patch series from stock (58 patches, `series/README.md`, `APPLY.md`,
`PR-ORDER.md`), plus `0059-rc-safe-repair.patch` and `0060-rc2-sound-recovery.patch` which carry the
release repairs on top, and `stock-to-rc2-packages.patch`, the single package-only diff from pinned stock
to the released bytes. The console entry-point change is packaging metadata (`wheels/receipts/
console-entry-point.patch`), not source.

## Closed registry: what did not work

Exact constructions closed under their recorded conditions; none is a claim that its territory is
impossible.

| Tested construction | Result |
|---|---|
| Remove indexed Call dispatch to preserve mutation-during-walk behaviour | −1.8% to −2.2%, 0/6 each |
| Lazy wrapper around `NodeNG.infer` with direct context-cell reads | −0.51%, 0/6 |
| `gc.freeze` plus threshold treatment at startup | −0.44%, 0/6 |
| Shared object for an "empty" inference context | 19/35 directed checks failed |
| Skip traversal when no message consumer appears active | a real diagnostic disappeared |
| Replay completed subtree results | −0.43% and −0.56% on same-source toggles |
| Slots on leaf nodes | performance-null, broke `vars(node)` |
| Dict-free line-number descriptors (S025 form) | +0.9% but breaks public `__dict__` behaviour; the sound slot form measures −0.13% |
| Patch 0021 protocol-return inference | +2.05% but a false positive on pandas from an inference-cache side effect |
| Console-exit shim in source only | fails ownership/exit-status witnesses; delivered as packaging metadata instead |
| Parallel `--jobs` and warm persistent runs as optimisation targets | out of scope of the judge's instrument; recorded for a later season |

Full registry with receipts: `reviews/`.

## The league story, briefly

The tree is the product of a sequence of measured optimisation seasons in which four agent teams proposed
mechanisms, a memo-blind builder implemented them, and a judge promoted only complete trees that preserved
diagnostics against the stock oracle and beat the incumbent under paired timing. Lint-time mechanisms were
found season by season at one to three percent each. The large step came when the search was re-aimed at
the boundaries of the process rather than its middle: interpreter teardown turned out to be a third to a
half of the command. The general lesson is written up as `doctrine/MAP-DOCTRINE.md`. A maintainer-style
review then found that ten of the incumbent's mechanisms were unsound; this release keeps only what
survived that review or was repaired to survive it, and re-measured the result honestly (it is about six
percent slower than the unrepaired incumbent).

## Reproduce

Judge script: `benchmarks/pylint_judge.py`. One phase by hand, with the pinned interpreter and dependency
set from the receipt, from the corpus `packages` directory:

```console
PYTHONHASHSEED=0 PYTHONNOUSERSITE=1 PYTHONUTF8=1 \
PYTHONPATH="$TREE/astroid:$TREE/pylint:$DEPS" \
"$PYTHON" -m pylint --rcfile="$PROJECT/workloads/league.pylintrc" \
  --jobs=1 --persistent=no --score=n --reports=n --output-format=json2 <PHASE_TARGETS>
```

One run is a validation, not the published comparison; the number comes from paired, order-rotated rounds
and the median of per-round percentages.

## Receipts

- Confirmation and recovery record: `reviews/RC2/`
- Behaviour changes and contracts: `CHANGES.md`
- Maintainer semantic review and witness harness: `reviews/semantic/`
- Release gates on the exact bytes: `reviews/RELEASE-GATES/`
- Earlier validation of the unrepaired tree: `reviews/RELEASE-2/`, safe repair: `reviews/RELEASE-RC/`
- Season reviews (S023–S026): `reviews/`
- Search doctrine: `doctrine/MAP-DOCTRINE.md`
