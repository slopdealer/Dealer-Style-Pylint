> Page draft for slopdealer.com. Numbers are final and carry receipts in the repository. Replace
> `OWNER/REPOSITORY` with the publication location.

# A drop-in Pylint that finishes 44% sooner, with identical output

Pylint is the slowest tool in most Python CI pipelines. This is a build of Pylint and Astroid that produces
exactly the same diagnostics as upstream and finishes in a little more than half the time on a typical
`python -m pylint` run. It installs with two `pip` lines, keeps your configuration, pragmas, plugins and
exit codes, and can be switched back in one line.

```console
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "astroid==4.4.0.dev0+league.2"
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "pylint==4.1.0.dev0+league.2"
```

## The numbers

Measured against upstream Pylint and Astroid at the same commits, on a frozen 249-file corpus of real
packages (Flask, Werkzeug, Jinja2, Click, Requests, urllib3, Rich), seven phases per round, paired rounds
with the order alternated, one process per phase on an isolated core, output compared to upstream's before
any time is counted.

| CPython | whole command, default settings | same bytes, both speed switches off |
|---|---:|---:|
| 3.14 | **43.7%** faster (42 of 42 rounds; judge) | 13% |
| 3.13 | 36% | 14% |
| 3.12 | 33% | 12% |
| 3.11 | 31% | 12% |
| 3.10 | 13% | 12% |

Peak memory is 4 to 7% lower than upstream on 3.11 to 3.14 and 7% higher on 3.10. On a second corpus of
Django, SciPy, pydantic and Ansible slices the command saved 48% at the defaults and 40% with the switches off.
All of it is receipted: the judge's machine-readable result, the per-version runs, the third corpus, and the
five release gates are in the repository.

## Where the time goes

About a third of the saving is lint work: cheaper ancestry lookups, a per-module summary of rare node kinds,
indexed dispatch of Astroid's brain transforms, byte-level prefilters in a few checkers, less allocation in
the inference plumbing. Two seasons of a measured search found those, at one to three percent each.

The larger part is the boundary of the process. On this corpus CPython spent between a quarter and a half of
a `pylint` command tearing down the Astroid graph after the result had already been written. The build
returns the exit code first and lets the operating system reclaim the memory, but only when it owns the
process: launched by the interpreter itself, no wrapper, no embedder, no coverage, no live thread, no `atexit`
handler. Anything else keeps ordinary finalization. The garbage collector's young-generation threshold is
also raised tenfold for the duration of the command on 3.14, a multiple chosen so that SciPy's peak memory
stays below upstream's.

Both are behaviour changes, so both have an off switch:

```console
PYLINT_FAST_EXIT=0 pylint ...       # or: pylint --fast-exit=no
PYLINT_GC_MULTIPLE=1 pylint ...     # or: pylint --gc-multiple=1
```

The one stated contract: when the fast path is taken, `__del__` finalizers on cyclic plugin objects do not run
at exit. Register an `atexit` handler and the fast path declines.

## What it took to make it publishable

The fastest tree the search produced was 47% faster. A maintainer-style review of its 90 changes found ten
that were unsound: stale caches after public mutations, a diagnostic lost after a plugin transform, a
wrapper's exit status taken over. Every one was removed or repaired to a form that passes the review's own
witnesses, and the tree was re-measured. Then the release gates found two more things: the safe repair had
quietly limited the fast exit to CPython 3.14 (fixed, with per-version witnesses), and a receipt diff showed
five warnings on pandas that upstream does not emit (bisected to one "harmless" skipped inference, reverted).
The published number is the number after all of that. It is 6% slower than the unsound tree, and it says so.

Every mechanism is a separate patch in an upstream-ready series, with the ones that did not work recorded
alongside, so a maintainer can take pieces.

## Get it

Repository: `https://github.com/OWNER/REPOSITORY` (README, install, change log with every contract, wheels,
patch series, all reviews). To go back: `pip install --force-reinstall` your previous pins.

The installed `pylint` console script, the command most people actually run, was timed separately in fresh
virtual environments against upstream's installed console script: **37.6% faster** on the same seven phases, 6 of 6
rounds, identical output.
