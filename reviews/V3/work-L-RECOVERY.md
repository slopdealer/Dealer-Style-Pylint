# work-L: per-function lazy body materialisation for dependency modules

**Verdict: OPEN (sound, measurable, shippable) — but it does not reach 50 %.** Final bytes + this patch:
**+4.22 % faster than the final release** over six paired seven-phase rounds (6/6 wins, null +0.10 %),
**46.6 % saved vs stock** on the same lane (final: 44.2 %). Peak RSS drops 14 % (215 MB vs 250 MB).
The 50 % target needs another ~7 % off the final; this mechanism's measured ceiling is well below that (see
"Why not 50 %").

**Update after the operator's "push toward 50 %" round (sections "Step 1" to "Step 3" below):** both extra
steps were built soundly (ground truth 0 diffs on all 636 stdlib modules, parity PASS) and both are net
**slower** than the base mechanism over seven phases, so they are **PARKED** and not in the patch. The shipped
bytes are unchanged (the patch is byte-identical to the one validated below). Final six-round run with every
arm (`timing-final6-steps.txt`): final 24.096 s, **work-L 23.091 s (+4.14 %, 6/6, null +0.06 %) = 46.72 % vs
stock** (stock 43.343 s; final 44.41 %); step 1 on top +3.42 % (46.32 %), steps 1+2 on top +2.24 % (45.63 %).
50 % of this lane's stock is 21.67 s: 1.42 s below work-L.

Patch: `H:\Projects\Leagues\rc2\work-L.patch` (runtime files only; `diff -ruN rc2/tree rc2/work-L`, 6 files,
one new: `astroid/astroid/_lazy_body.py`). Scripts and receipts: `rc2/work-L/scripts/`, `rc2/work-L/*.txt`.

## Design

Scope: only `AstroidBuilder.file_build` of a file that is **not a lint target**, with transforms applied, and
only while the live transform registry is **exactly** the bundled-brain registry. Off by default in astroid;
pylint's sequential `check()` turns it on for one run (`_get_asts` drains the file-item generator first and
names every target file eager, so a target imported by another target before its turn still builds eagerly),
and turns it off in a `finally`. `--jobs>1`, `--from-stdin`, pyreverse, symilar and every direct astroid API
use stay eager.

1. **Rebuilder** (`_visit_functiondef`): for an exact `FunctionDef`/`AsyncFunctionDef` without PEP 695 type
   parameters, `_lazy_body.scan` decides from the raw `ast` whether the body records anything *outside* the
   function during an eager build. Ineligible: `global` (module locals), any attribute store
   (`_delayed_assattr` -> `instance_attrs` / foreign `locals`, inference at build time), `from` imports
   (post-build `add_from_names_to_locals` ordering). Statement targets are checked directly; comprehension
   targets through a text index (a comprehension contributes a `for` word to the span; if the span has more
   `for` words than `For` statements, each one's text up to the next `in` must be plain names, else a full
   walk). `With`/`Nonlocal` presence is recorded on the module at build time (`Module.has_*_node` = eager).
   Validated against a full-walk ground truth on **78,702 stdlib functions: 0 mismatches**
   (`scripts/scancheck.py`).
2. **Parking**: header (decorators, arguments, returns, position, docstring) is built as usual; `body` and
   `locals` leave the instance `__dict__`; a `LazyBody` keeps the args-only `locals` dict, the body's line span
   and a fingerprint (class, 4 positions, decorator count of each top-level statement).
3. **Materialisation** on *any* ordinary read of `body` or `locals` (`FunctionDef.__getattr__`, reached only
   for missing attributes, so eager functions never pay): re-parse the span (padded so positions come out as
   in the module parse, same `type_comments` mode), check the fingerprint (mismatch -> exact fallback: re-parse
   the whole module as the build did and take the function by position), rebuild with the module's own
   rebuilder into the original `locals` dict. `get_children`, `nodes_of_class`, `__getitem__`, lookups,
   `infer_call_result`, `is_generator`, `repr_tree`, `as_string`, `copy.copy` (shares body/locals as eager)
   all go through it.
4. **Transforms**: the build walk's own read of a parked body (`TransformVisitor._visit` of that build's
   visitor on that node, identified by frame) is the only read that does not materialise; it marks the body
   POST. A body materialised before the walk reaches it is only rebuilt and the walk transforms it in place, as
   eagerly. A POST body is rebuilt and then transformed by a visitor holding the **snapshot** of the bundled
   registry recorded at `mark_builtin_transform_callbacks` — i.e. the registry live at build time. Later
   registry changes never reach an old body, exactly as in stock.
5. **`extra_decorators`** (the one hot path that read every method body only to discard it): only `Assign`s
   whose frame *is* the class can contribute, so nested `FunctionDef`/`AsyncFunctionDef`/`ClassDef` subtrees
   (exact types) are skipped instead of scanned; same list, same order. Materialisations in web: 1,866 -> 573.

Contracts are written in the source at the point of use (`_lazy_body.py` module docstring, `scan`, `LazyBody`,
`FunctionDef.__getattr__`, `extra_decorators`, `mark_builtin_transform_callbacks`, `_get_asts`).

## Witnesses

### S024 scout B's seven lazy witnesses, adapted to the real mechanism (`scripts/lazy_witness_L.py`)

Part A registers the observer's transform on the manager, then builds a dependency *file* through the manager
with deferral on (as pylint does). Part B builds with the stock registry (deferral active) and changes the
registry / observes afterwards. Arms: stock (pinned upstream), final (tree-final), work-L.

| Witness | stock | final | work-L |
|---|---|---|---|
| A1 callbacks before build returns | `[10, 0]` | `[10, 0]` | `[10, 0]` |
| A2 Module transform reads body | 11 | 11 | 11 |
| A3 direct `nodes_of_class` | `[11, 1]` | `[11, 1]` | `[11, 1]` |
| A4 cached module identity / body | true / 11 | true / 11 | true / 11 |
| A5 explicit tip reads sibling via `.locals`/`.body` | 11 | 11 | 11 |
| A6 previously held body node | 11 | 11 | 11 |
| A7 after unregister/register then entry | 11 | 11 | 11 |
| B1 body after a transform registered post-build | 10 | 10 | 10 |
| B2 `nodes_of_class` on a deferred module | `[10, 0]` | `[10, 0]` | `[10, 0]` |
| B3 body via cached module | 10 | 10 | 10 |
| B4 call-result chain into a sibling body | `[10]` | `[10]` | `[10]` |
| B5 held node, registry changed, then entry | 10 | 10 | 10 |
| B6 stock tip on a deferred body after the stock entry was unregistered | tip / namedtuple P | same | same |
| B9 module repr_tree, as_string, locals order, instance_attrs | — | equal | equal |
| B11 `copy.copy` shares body and locals | true | true | true |
| B12 missing-attribute `AttributeError` (message, `name`, `obj`) | same | same | same |
| B13 `is_generator` / `is_abstract` / return inference | same | same | same |
| **B0/B10 `'body' in fn.__dict__` right after build** | true | true | **false** |
| **B7 module built by a stock predicate's inference, cached right after build** | true | true | **false** (true after first access) |
| **B8 `Module.rare_nodes_recorded` right after build** | n/a | false | **true** (false after first access) |

All seven S024 witnesses equal stock. Why: an observer's transform registered before the build makes the
registry non-stock, so that build is eager (A1–A7); with a stock registry at build, every read path
materialises and the deferred transforms run with the build-time registry (B1–B6). The three differences are
the stated residual: the instance `__dict__` (introspection), and side effects of *stock* callbacks that move
from build time to first access — a stock predicate's inference building another module into `astroid_cache`
(`_is_str_format_call` in B7), and the rare-node record being retired when the None-returning stock
`lru_cache` transform actually runs (B8; the `has_*` flags stay true of the tree at every moment). None of the
three is a node-state difference; each is observable only through cache membership/timing or `__dict__`.
Stock already builds modules and clears the inference cache mid-lint whenever an import is first inferred.

### Standard witnesses and suites

- `tmp/rc2_witness.py all stock,work-L` (`witness-all.txt`): same 12 exact / 8 documented differences as
  `rc2/witness-final4.txt`; `lifecycle` output bytes differ from final4 only by the scratch path's arm-name
  length (967 stock / 965 `tree` / 969 `work-L`).
- Parity, seven phases vs a fresh stock oracle: **PARITY PASS** (`parity-final.txt`; also v3 `parity-v3.txt`).
- Local exactness (`scripts/exact.py`): 636 stdlib modules built eager and lazy, then fully materialised:
  `repr_tree(include_linenos)`, `as_string()` and per-node tip presence identical, **0 diffs**, 0 re-parse
  fallbacks.
- Full upstream suites, gate recipe (CPUs 56–59), tree-final vs work-L with identical tests
  (`suites-compare.txt`): astroid 2,250 collected, pylint 2,229 collected (includes the release_rc
  regression tests); **failure sets identical** (astroid: 1 common environmental; pylint: 9 common = 7 stock
  environmental + 2 pyreverse drifts); 0 work-L-only failures.

## Timing (box CPU 42, CPython 3.14, `timing-final6.txt`)

Six paired rounds, all seven phases, arms final / mine / null (= final again) / stock:

| Arm | summed median | vs final | wins | peak HWM |
|---|---:|---:|---:|---:|
| final (tree-final) | 24.067 s | — | — | 250 MB |
| **mine (work-L)** | **23.021 s** | **+4.219 %** | **6/6** | **215 MB** |
| null (tree-final) | 24.053 s | +0.103 % | 4/6 | 250 MB |
| stock | 43.123 s | −78.98 % | 0/6 | 268 MB |

Per phase (mine vs final): startup +26.4 %, werkzeug +1.8 %, jinja2 +3.0 %, click +4.9 %, web +3.0 %,
rich +2.6 %, click-ext +4.5 %. Whole command vs stock (ratio of medians, this lane): final 44.19 %,
**work-L 46.62 %**. Applied to the judge's 43.67 % for final, the same 4.22 % gives ≈ 46.0 %.

Iteration history (3 rounds, startup+web): v1 +3.3 % (HWM +12 %), v2 `extra_decorators` +6.6 %,
v4 re-parse instead of retained `ast` +6.9 % (HWM −14 %), v5 cheaper scan +7.3 %; v3 all phases +4.3 %.

## Why not 50 %

Measured, not estimated (`scripts/profile.py`, `scripts/census.py`, local split): a dependency build is
~37 % compile (`ast.parse`, paid anyway), ~22 % `_post_build` `delayed_assattr` (inference; stays with the
eager functions that own the stores), ~19 % rebuild and ~20 % transform walk. Deferral removes the rebuild and
transform share of eligible bodies (web: 5,564 deferred, 573 materialised, 1,168 ineligible) minus the scan
(0.04 s/web) and re-parse of touched bodies (0.12 s/web): dependency builds in web 1.16 s -> ~0.95 s. The V3
ceiling (2.5–3.5 s) assumed the whole dependency build scaled with body nodes; compile and `delayed_assattr`
do not. Seven-phase result: −1.05 s; 50 % of this lane's stock (43.12 s) needs 21.56 s, i.e. −2.5 s from
final (the brief's judge framing: −1.8 s).

Next vectors (not built; priced from census, parked here for the operator):
- Self-store methods (`self.x = ...` only; 26 % of method body nodes; web: 364 such methods, 24.9k nodes,
  1,107 stores in classes whose `instance_attrs` is never read after build). Needs `ClassDef.instance_attrs`
  deferral with placeholder ordering in `_post_build`; `_all_slots`/`type` must still be evaluated at the
  eager loop position, so the saving is only rebuild/transform + per-store lookup. Estimate ~+1–1.5 % of the
  seven-phase sum, with a much larger contract surface.
- Generated brain modules (web: 3,108 `string_build`s, 0.67 s exclusive; 1,850 of them namedtuple templates,
  0.54 s). Their bodies are one-liners — the cost is per-build overhead, not bodies, so this mechanism does
  not reach it; a template memo (a different mechanism, previously reviewed) would.

## Remaining contract (what a plugin author must accept)

1. A parked `FunctionDef`'s instance `__dict__` lacks `body`/`locals` until first ordinary read
   (`vars()`, `__dict__`, `object.__getattribute__` see the parked state).
2. With the stock registry at build time, stock callbacks on a deferred body run at first access, so their
   non-node side effects move: modules a stock predicate's inference would import, inference-cache clears,
   and `Module.rare_nodes_recorded` retirement. Any non-stock registration before a build makes it eager.
3. RecursionError headroom at materialisation depends on the depth of the access (stock's already depends on
   the depth of the inference that first imports a module).
4. Only while `configure(True, targets)` is on (pylint sequential `check`); a module deferred in one `check()`
   and linted as a target in a later `check()` in the same process is materialised by the walk (exact, not
   eager-built).

## Step 1 — deferring methods whose only attribute stores are `self.x` (PARKED)

Patch for the record: `rc2/work-L/step1-selfstore.patch` (on top of work-L). Box snapshot `work-L-s1`.

Design. A method (direct child of a `ClassDef`, no decorators, not `__new__`/`__init_subclass__`/
`__class_getitem__`, leading parameter named `self`) may be parked when every attribute store in it is a
statement target `self.<name>` in the method's own scope that the eager `delayed_assattr` would send down its
lexical `self` fast path: no enclosing `if` test mentions `self` (`get_constraints`), nothing in the method
scope binds `self` (statement targets, `for`/`with`/`except`/`import`/`def`/`class`/`del`; walrus and
comprehension targets from the source text), no store in a nested scope, no `match`/`nonlocal`. Each store
becomes a `SelfStore` placeholder in the AssignAttr's slot of the rebuilder's `_delayed_assattr` list;
`_post_build` replays the fast path at that slot: `owner.type`, the rebinding of the method name in the class
and `_can_assign_attr` (slots inference) are evaluated at the eager position and in the eager order; if the
fast path would decline, the method is materialised there and the real node takes the general route. The
owner's `instance_attrs` dict is parked with the placeholders in the eager slots; both `delayed_assattr` paths
write to it in place; `ClassDef.instance_attr`/`instance_attr_ancestors` resolve only the requested name (keys
are exact, so membership needs nothing); any other read of `instance_attrs` (`ClassDef.__getattr__`)
materialises all parked methods of the class. Materialising a method swaps its placeholders for the real nodes
before its transforms run.

Soundness. Ground truth on every non-test stdlib module (636), eager build vs lazy build: `instance_attrs`
(keys, order, node positions) of every class and function, `locals` of every scope, `repr_tree`, `as_string`
and tip presence identical: **0 diffs**, 8,832 self-store methods parked (`scripts/exact2.py`,
`exact2-full-c.txt`). Parity startup+web PASS. Lazy witnesses: same outcome as work-L (A1-A7 equal stock; the
same three residual rows).

Price. Web parks 513 more bodies (6,077 vs 5,564), but the dependency classes the targets use have their
instance attributes read, which re-parses and rebuilds those methods; the admission check first cost 0.1 s per
web run (full `ast.walk`), then cut to a statement-level walk plus text checks. Paired A/B vs work-L, 3 rounds,
all phases (`timing-s1-all.txt`): **-0.68 %** (null +0.21 %); startup +2.9 %, web -1.9 %, werkzeug -1.7 %,
rich -1.3 %. Final six-round run: +3.42 % vs final, against work-L's +4.14 %.

## Step 2 — lazy parse of eligible bodies (PARKED)

Patch for the record: `rc2/work-L/step2-lazyparse.patch` (on top of step 1). Box snapshot `work-L-s2`.

Design. Scope: files under the running interpreter's stdlib, outside test packages (all dependency modules of
this corpus are stdlib). Contract: such files are valid Python for that interpreter (a masked body is not
syntax-checked until first read). Before `ast.parse`, an exact string/comment lexer (a character-class search
plus one anchored match per literal; PEP 701 f/t-string fields scanned by hand) produces a sanitized text.
Function regions come from `def` lines, header bracket balance and the dedent line. A textual necessary
condition proves the region deferrable: no `global`; no `from` except `yield from`/`raise ... from`; `as` and
`for` targets (comprehensions and f-string fields included) plain names; no attribute followed by an
assignment or annotation; no statement-level `=` with an attribute or closing bracket in its target; no
`# type:` comment. `with`/`nonlocal` set the module flags. The region's lines are blanked and its last line
becomes a stub name ending at the same line and byte column, so every other position (and the function's
`end_lineno`/`end_col_offset`) is unchanged; a leading (doc)string statement stays in the parse. The rebuilder
parks masked functions with their kept statements and region; materialisation parses the region from the
original lines (padded so positions match), as work-L already re-parses parked bodies. A masked parse that
fails falls back to the ordinary parse; a masked function without its stub raises `MaskMismatch` and the module
is rebuilt from the ordinary parse.

Soundness. Lexer = `tokenize` on all 3,646 stdlib files incl. tests (0 mismatches, `scripts/lextest.py`);
AST-level splice (masked parse + region re-parse) = ordinary parse with all attributes on a 1-in-7 sample
(7,669 regions, 0 diffs, 0 masked-parse failures, `scripts/masktest.py`); astroid ground truth as in step 1 on
all 636 modules with 122,975 bodies masked: **0 diffs** (`exact2-full-s2.txt`); parity startup+web PASS.

Price. Masking costs about 0.6x the parse it replaces (19 large stdlib files, 41k lines: parse 176 ms;
lexer 26 ms, keyword/assignment scans 31 ms, region loop ~45 ms; the masked parse is 38 % of the full parse),
so the saving is gone before touched bodies are re-parsed. A/B vs work-L, 3 rounds startup+web
(`timing-s2-ab.txt`): **-2.2 %** (startup -4.9 %, web -1.8 %); final six-round run +2.24 % vs final (work-L
+4.14 %). To pay, masking would have to cost well under a third of the parse; the two whole-text regex passes
alone are ~17 % of it. Not pursued further.

## Step 3 — where the remaining time is (work-L, all phases, `profile-work-L.json`)

In-process totals over the seven phases (box CPU 43, un-profiled run): lint 22.6 s, of which dependency-module
builds 5.21 s (final: 6.35 s), target builds 1.64 s, GC 0.86 s, imports 0.4 s; the remaining ~15 s is
inference and checkers on the targets. Profiled buckets on the large phases: astroid node methods 30-33 %,
astroid inference/other 15 %, builtins (mostly `isinstance`) 13 %, pylint checkers 14-17 %, parse (compile +
rebuild) 10-13 %, transforms 5-6 %. Largest self-time functions summed over phases (profiled seconds):
`isinstance` 2.4, `compile` 2.4, `NodeNG.nodes_of_class` 2.3 (657,778 calls in web, a recursive generator),
`NodeNG.infer` 1.8, `ClassDef.ancestors` 1.35 (397k calls in web; callers `ancestors`, `_find_metaclass`,
`getattr`, `instance_attr_ancestors`), `ASTWalker.walk` 1.1, the transform walk 3.1 (`_transform` +
`_visit_generic` + `_visit`), `qname` 0.8, `_infer_stmts` 0.8 (`scripts/callers.py` for callers).

Best next lever, in my judgement: the target-side traversal cost, not dependency builds. Dependency builds are
now 5.2 s of 22.6 s, and this mechanism already removed what can be removed there without re-parsing. The
missing 1.4 s must come out of the ~15 s of target inference and checking: (a) `nodes_of_class` as an
iterative walk in the same order and with the same generator laziness (2.3 profiled seconds, a code-shape
change with no contract); (b) the transform walk over target modules (3.1 profiled seconds including
dependencies), where the existing Call dispatch index could be extended to the other hot node buckets.
`ancestors`/MRO memoisation was already judged unsound by the release review and is not a lever.
