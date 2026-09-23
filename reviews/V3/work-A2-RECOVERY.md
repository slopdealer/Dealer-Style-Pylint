# work-A2: deferring build-time attribute-store registration in dependency modules

**Verdict: CLOSED for the assigned lever (no sound form reaches the gain; the part that pays is provably
state-dependent). Shipped instead: one exact code-shape fix found by the fresh profile, OPEN, +0.55 % vs work-LG
(6/6, null −0.08 %) = 47.87 % saved vs stock (work-LG 47.52 %). 50 % is not reached (0.92 s short).**

Numbers (box CPU 42, CPython 3.14, seven phases): see "Timing" below — final six-round run
`timing-final6.txt`. Patch: `H:\Projects\Leagues\rc2\work-A2.patch` (runtime diff vs `rc2/work-LG`, one hunk in
`astroid/astroid/_lazy_body.py`). Scripts and receipts: `rc2/work-A2/scripts/`, `rc2/work-A2/*.txt|json`.

## 1. Census — where the store-registration time is and what the ceiling is

`scripts/census_assattr.py` (work-LG, all seven phases, per `delayed_assattr` call, nested module builds
separated; `census-assattr-LG.txt`):

| | calls | exclusive s | nested builds s (inclusive, overlapping) |
|---|---:|---:|---:|
| dependency builds, lexical-`self` fast path | 7,254 | 0.33 | 1.18 |
| dependency builds, general route (inferred receiver) | 4,144 | 0.45 | 1.47 (name 0.95, cls 0.49) |
| corpus-file builds (targets + non-target corpus modules) | 4,296 | 0.25 | (4.8 incl.) |

Of the general dependency stores, 1,825 infer to nothing; destinations: same-module instance 1,335, other-module
instance 211, same-module class locals 324, function `instance_attrs` 325, other-module *module* locals 76, other-module class locals 7.

Ceiling, measured not estimated (UNSOUND hack trees, `scripts/ceiling-*.diff`, 3 rounds, all phases):

| arm | summed median | vs work-LG | wins |
|---|---:|---:|---:|
| work-LG | 22.633 / 22.583 s | — | — |
| skip ALL dependency-module store registration | 21.406 s | **+5.55 %** (startup +56.5 %) | 3/3 |
| skip only lexical-`self` fast-path stores | 22.351 s | +0.89 % | 3/3 |
| skip only general-route stores | 21.566 s | **+4.46 %** | 3/3 |
| null (work-LG) | | −0.03 % / −0.01 % | |

So the whole lever is worth ~1.23 s — just enough for 50 % (needs 1.14 s) — and ~80 % of it sits in the
**general-route** stores, whose cost is mostly the modules their receiver inference imports (a cascade that the
lint never needs: startup loses more than half its time to it).

## 2. Soundness — why the general part cannot be deferred

1. **Destination is unknown without the inference.** A general store `recv.attr = v` registers into whatever
   `recv` infers to: 13 % of registering general stores (294 of 2,278) land in *another* module (instance or module locals).
   A per-class trigger is therefore insufficient; the only complete trigger is "any access to any
   `instance_attrs`/`locals`", and every name lookup reads a `locals` dict — the trigger fires on the first
   lookup after the build, i.e. immediately (dependency builds happen *inside* target inference).
   A name-keyed trigger (materialise pending stores for `attr` on any access to key `attr` of any dict) would
   need every `locals`/`instance_attrs` access site in astroid, pylint and plugins to be instrumented, and still
   cannot restore dict **key order** (a later eager store can insert its key before the deferred one).
2. **The registration is state-dependent** — the hazard the brief names, now with a receipt.
   `scripts/early_late.py` (`early-late-work-LG.json`): for every dependency store in all seven phases it
   records the eager registration (inside `_post_build`, before the module's transforms) and recomputes the
   same decision after the lint (module transformed, all modules loaded, inference cache cleared) — the state a
   deferred materialisation would run in. **392 of 4,453 general stores (8.8 %) register differently**, in
   both directions. Examples: `typing` `Callable.__doc__ = ...` registers eagerly into `_CallableType`'s
   `instance_attrs`, late into the brain-replaced `Callable` ClassDef's `locals`; `enum` `enum_class.__str__`
   eagerly into `EnumType.instance_attrs`, late nowhere; `contextlib` `new_stack._exit_callbacks` eagerly
   nowhere, late into `_BaseExitStack.instance_attrs`; `_py_abc` `cls._abc_registry` eagerly into
   `ABCMeta.instance_attrs`, late nowhere. These are node-state differences visible to `getattr`/`igetattr`
   and pylint's attribute checks — not introspection details. Eager semantics freeze a pre-transform,
   mid-import inference; no later moment reproduces it.
3. Fast-path stores (destination syntactic: the owner class): their remaining cost is `owner.type` and
   `_can_assign_attr` (slots/MRO inference, which imports base-class modules). Deferring those moves two
   memos (`ClassDef._type`, `_all_slots`) from pre-transform to post-transform time: the same census finds
   **2 owners whose slots memo differs** late (0 metaclass differences). A metaclass owner also routes its
   stores to `owner.locals`, so the trigger would have to park class `locals` too. Ceiling 0.89 % (0.23 s),
   with a demonstrated memo divergence and a large contract surface: **PARKED, not built.**

**The syntactic fast path the brief asks about already exists in work-LG** (`builder._lexical_self_owner`):
receiver `Name('self')` with no tip; exactly one lexical binding; that binding is the *leading* positional
(or positional-only) parameter; its scope is a `FunctionDef` whose parent is a `ClassDef`; no decorators;
not `__new__`/`__init_subclass__`/`__class_getitem__`; the method name bound once in the class; no branch
constraints on the receiver; owner not a metaclass; then `_can_assign_attr` (slots, not `builtins.object`).
Witness here (`scripts/fastwit.py`, 640 stdlib modules plus their imports, eager builds): all **7,208**
admitted stores register exactly where general inference would (0 diffs); the census above shows 8,314 fast
dependency stores in the seven phases. It already skips the receiver inference; what it cannot skip without
inference is `owner.type`/slots, which is where its remaining cascade cost is.

## 3. What was shipped instead (fresh profile of work-LG)

`scripts/profile.py` (`profile-work-LG.json`, `profile-LG.txt`) and an un-profiled candidate census
(`scripts/census_candidates.py`, `census-candidates-LG.txt`, wrapped in place so registry identity and the
Call dispatch index are unchanged). `_lazy_body._SourceIndex.__init__` cost **0.205 s over the seven phases**,
90 % of it the `\bfor\b` scan: a pattern starting with a zero-width assertion gets no literal-prefix search.
Respelled `f(?<!\wf)or\b` — same matches, same start offsets by construction (`\b` before the word character
`f` holds iff the previous character is not `\w`, which is what the lookbehind asserts after `f`).
Checked on the box against the old spelling on every UTF-8-readable .py file under the stdlib, linux-deps and corpus roots:
1,427 files, 20.3 M characters, both the file text and its `\n`-rejoined form, plus 25 adversarial strings
(Unicode word characters, `ffor`, string edges): **0 mismatches**; scan time 0.539 s -> 0.038 s
(`scripts/forcheck.py`). Contract at the point of use in `_lazy_body.py`. Nothing else changes.

Iteration timing, 3 rounds all phases (`timing-regex-3r.txt`): work-LG 22.551 s, **work-A2 22.367 s (+0.82 %,
3/3, every phase positive)**, null −0.20 %.

## 4. Ground truth and witnesses (final bytes)

- Parity, seven phases vs a fresh stock oracle: **PARITY PASS** (`parity-all.txt`).
- `tmp/rc2_witness.py all stock,work-A2` (`witness-all.txt`): same 12 exact / 8 documented pattern as
  `rc2/witness-final4.txt`; every payload identical to final4's tree arm except `lifecycle` file_bytes 971
  (= stock 967 + 2 x the arm-name length difference, exactly as work-L's 969).
- S024 lazy witnesses adapted by work-L (`scripts/run_lazy_witness.py`, `lazy-witness.txt`): work-A2 equals
  work-LG on every field; the rows that differ from stock are work-L's documented residuals (B0/B10
  `__dict__`, B7 side-module timing, B8 rare record).
- Upstream suites (work-L's gate recipe, CPUs 56–59, arms work-LG vs work-A2): astroid 2,250 collected, pylint 2,229
  collected; **failure sets identical** (astroid: 1 common environmental; pylint: 9 common, the same 7 stock
  environmental + 2 pyreverse drifts as work-L); 0 work-A2-only failures (`suites-run.txt`, `suites-compare.txt`).

## 5. Timing (final)

Six paired rounds, all seven phases, arms work-LG / work-A2 / null (= work-LG again) / stock
(`timing-final6.txt`):

| arm | summed median | vs work-LG | wins | peak HWM | saved vs stock |
|---|---:|---:|---:|---:|---:|
| work-LG | 22.589 s | — | — | 215 MB | 47.52 % |
| **work-A2** | **22.438 s** | **+0.55 %** | **6/6** | 215 MB | **47.87 %** |
| null (work-LG) | 22.610 s | −0.08 % | 2/6 | 215 MB | — |
| stock | 43.044 s | −90.45 % | 0/6 | 269 MB | 0 |

Per phase (work-A2 vs work-LG): startup +2.36 %, werkzeug +0.71 %, jinja2 +0.64 %, click +0.90 %, web +0.35 %,
rich +0.42 %, click-ext +0.69 % — every phase positive in both the 3-round and the 6-round run; the null's
per-phase readings are all ≤ 0.28 % in magnitude. 50 % of this lane's stock is 21.522 s: **0.92 s below
work-A2.**

## 6. Why not 50 %, and the best remaining lever

After this patch 50 % of stock still needs 0.92 s. The one pool large enough — build-time inference and the
import cascade it drives (general stores 1.0 s; the ClassDef predicate `_is_enum_subclass` 1.19 s inclusive in
dependency builds, `_looks_like_dataclasses_replace` 0.62 s inclusive, both mostly nested builds) — is frozen
by stock at a pre-transform, mid-import moment and is state-dependent (section 2), so it is not deferrable.
The remaining un-profiled costs outside closed lines are all small: `get_constraints` 0.46 s with wrapper
overhead (an exact-type pass-through skip measured only −15 % locally, ~0.05 s), the lexical fast path's
lookup/constraints (~0.1 s), checker-side first inferences (`is_terminating_func` 0.88 s, special-methods
call results 0.62 s, constant-test 0.56 s, context-manager stack 0.40 s exclusive) that are cached work
another checker would otherwise pay. **Single best remaining sound lever, priced:** none of ≥0.9 s is visible
outside the closed list; the largest open, sound item is the transform walk's "per-class child plans" listed as
untested in S023 (transform callbacks + walk exclusive of nested builds: 0.76 s in dependency builds, 0.33 s in
corpus builds; a plan can at most remove part of the walk share, estimated 0.1–0.2 s). Reaching 50 % soundly
needs several such items together, not one.

## Remaining contract

Unchanged from work-LG (work-L's four points). The regex respelling adds none: it returns the identical list.
