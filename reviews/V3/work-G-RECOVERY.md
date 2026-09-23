# work-G — cutting the cost of brain-generated source builds

**Verdict: C (pre-transform template re-issue) OPEN — ship. +1.52% whole-command vs final (6/6 wins, null −0.17%),
46.20% saved vs stock (final: 45.32%), peak memory neutral. B subsumed by C; C2 (post-transform memo) CLOSED; D PARKED.**

Patch: `rc2/work-G.patch` (= `diff -ruN rc2/tree rc2/work-G`, runtime only: new `astroid/astroid/_source_templates.py`,
a 20-line hook in `astroid/astroid/builder.py::_data_build`). Pylint untouched.

## A. Census (tree-final, instrumented, CPU 44; `scripts/census_*`)

| Phase | generated builds | distinct texts | excl ms (parse / rebuild / transforms) | imported-file builds |
|---|---:|---:|---|---:|
| startup | 158 | 60 | 29 (7 / 14 / 7) | 90 |
| werkzeug | 1,388 | 262 | 280 (78 / 110 / 84) | 163 |
| jinja2 | 554 | 131 | 59 (15 / 25 / 15) | 106 |
| click | 190 | 55 | 42 (11 / 18 / 11) | 90 |
| web | 3,108 | 283 | 543 (150 / 222 / 155) | 235 |
| rich | 3,031 | 259 | 410 (110 / 158 / 123) | 142 |
| click-ext | 190 | 55 | 43 (11 / 18 / 11) | 90 |

Repeats dominate: in web, 479 of 543 ms are second-and-later builds of the same text. Top web texts: namedtuple
`Url` class (325 builds, 208 ms) and `_ParseResultBase` (247, 145 ms) from `infer_named_tuple`; `_extract_single_node`
of `tuple` (620) and `collections.namedtuple` (615); typing `class Meta(type)` stubs; `__class_getitem__` snippets.
Enum class texts (`infer_enum_class`) are mostly distinct one-offs.

## Design (C, pre-transform)

Only the pure front half of `_data_build` is re-issued: `ast.parse` + `TreeRebuilder.visit_module` for `path=None`
builds. On the third fresh build of a `(data, modname)` pair, the just-rebuilt tree — before `_data_build` returns,
so before any caller, `_post_build` step, transform or inference has touched it — is recorded as a flat plan:
node classes, per-node attribute names in order with atomic values, index refs for node links and for mutable
containers (lists, `locals`/`globals` dicts incl. the `globals is locals` alias, sets), plus the rebuilder's two
hand-off lists (ImportFrom + `global` name view, delayed AssignAttr). The plan holds no node and no mutable tree
object. Later builds instantiate a brand-new graph (object.__new__ + generated per-shape store functions doing plain
attribute stores in recorded order, so instances keep the compact per-class layout) and then run the normal
`_post_build`: cache_module, from-import locals, delayed assattr, transform walk with the live registry. This is why
the S023/S024 "shared-Meta" hazard does not arise: nothing after the rebuild is shared or memoised — each caller gets
objects no other caller has, and every transform/tip/inference runs on them as in stock.

Guards (contract in the module docstring at the point of use): builder is exactly `AstroidBuilder`; `ast.parse`,
`builder._parse_string`, `rebuilder.TreeRebuilder`, and the `rebuilder` module / `TreeRebuilder` class / `astroid.nodes`
namespaces equal their snapshot (taken at first generated build) — otherwise fresh parse+rebuild; texts that can
warn in `ast.parse` on 3.10–3.14 (any backslash, `finally`, digit-run touching a letter) are never planned; unknown
value types, custom `__new__`/`__setattr__`, data descriptors on stored names, foreign node links → ineligible;
off on Python ≥ 3.15; ≤ 4,096 tracked texts.

Stated non-reproduced details (introspection only): fewer `compile` audit events; identity of immutable atoms
(str/tuple/Position) shared with the plan; node `__init__`/`postinit` not re-run (the release rebuilder already
bypasses `__init__` for its hottest nodes), so an in-place patch of a node-class method made after a text's plan is not
seen for that text (a patch of the rebuilder/parse pipeline is seen — guarded); fewer Python frames than a recursive
rebuild (recursion-limit boundary shifts, as with any frame-count change in the release).

## Witnesses

| Check | stock | final | work-G |
|---|---|---|---|
| `witness_templates.py`, 555 texts from all 7 phases: re-issued vs fresh graph (classes, attr order, values, positions, parents, container aliasing, hand-offs, zero shared objects) | — | — | 548/548 identical (66,927 nodes), 7 ineligible; post-`_post_build` 548/548 identical; same on CPython 3.11, 3.12, 3.13, 3.14 |
| `contract_witness.py` (isolation after mutation, late transform, patched visitor / ast.parse / tokenizer, parse warnings per build, subclass builder, hand-offs) | payload P | = P | = P (3.11–3.14, byte-identical) |
| `tmp/rc2_witness.py all` (20 cases) | — | final4 | = final4 on all 20 (lifecycle bytes 969 vs 965: arm-name length only) |
| Parity, 7 phases vs fresh stock oracle | — | — | PARITY PASS |
| Upstream suites (gate recipe) | — | astroid 1 / pylint 9 failures | identical failure sets, 0 work-G-only |

Files: `witness-templates-final.txt`, `contract-{stock,work-G}.txt`, `witness-all.txt`, `parity-final.txt`,
`suites-compare.txt`.

## Timing (CPU 44, CPython 3.14, `timing-final6.txt`, 6 rounds all phases)

| Arm | summed median | vs final | wins | peak HWM |
|---|---:|---:|---:|---:|
| final | 24.109 s | — | — | 250.4 MB |
| work-G | 23.718 s | **+1.517%** | 6/6 | 249.1 MB |
| null (final again) | 24.107 s | −0.166% | 1/6 | 250.4 MB |
| stock | 44.088 s | −82.4% | 0/6 | 268.5 MB |

Per phase vs final: web +3.27, werkzeug +2.20, rich +2.16, jinja2 +0.09, click +0.07, startup −0.21, click-ext −0.54
(null band ±0.25). Saved vs stock: final 45.32% → work-G 46.20%.

Census after (web): 2,743 re-issued builds from 22 plans; parse+rebuild 372 → 173 ms instrumented; instantiate
88 ms; plan making 11 ms; plans hold 0.37 MB (rich 0.57 MB). Micro (Url, 151 nodes): fresh parse+rebuild ~1.1 ms vs
re-issue 65 µs, 40 KB vs 59 KB allocated per tree.

## Directions

- **A census** — done (above).
- **B parse memo** — subsumed by C (C skips parse and rebuild). Note for anyone reviving B alone: the rebuilder
  MUTATES the ast (`_get_doc` reassigns `node.body`), so a shared parsed ast is not read-only; and parse warnings must
  be handled as C does.
- **C template re-issue (pre-transform)** — **OPEN**, ship. Iterations that failed on memory: `obj.__dict__ = d`
  (+32 MB peak), `__dict__.update` (+10 MB); generated store functions fixed it (+0 net).
- **C2 post-transform memo** — **CLOSED**: transform predicates/transforms on generated texts run inference (class
  ancestors, `is_subtype_of`, base inference; profiled on the typing `Meta` stub), whose answers depend on process state
  and populate inference caches; the web transform stage (~150 ms) cannot be re-issued without proving each transform
  pure per text — the result-tree hazard the brief names.
- **D avoidable builds** — **PARKED**: `_extract_single_node("tuple")` / `("import collections; collections.namedtuple")`
  (~1,235 builds in web) are now cheap re-issues (~20 ms total left); replacing them with direct lookups changes brain
  behaviour for a gain inside the noise. The 325× repeated `infer_named_tuple` of one call site is inference-tip
  caching territory (previously found unsound), not build cost.

## Reaching 50%

This lane alone moves 45.3% → 46.2% vs stock. Stacked with work-L's lazy bodies (+4.2% vs final on its run) the
estimate is ~48% — not 50%. The remaining generated-build cost is the transform walk (~150 ms web), which is not
soundly removable here. The two patches touch disjoint code (builder `_data_build` vs lazy body machinery) but have
not been measured together; lazy bodies may change which generated builds happen.
