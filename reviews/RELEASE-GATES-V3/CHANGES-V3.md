# V3 changes on top of RC2 (release bytes `rc3/tree`, box `scouts/RELEASE-RC2/tree-v3`)

Three mechanisms, all in astroid plus one pylint hook; RC2's switches, contracts and defaults are unchanged
(fast exit on 3.11–3.14 with its guards, pacing 10x on 3.14). Measured on the pinned lane (CPU 42, six paired
rounds, seven phases): RC2 final 23.96 s, V3 22.44 s, stock 43.04 s → **47.87% vs stock** (RC2: 44.1% on the
same run), peak RSS −14% vs RC2. Parity 7/7, 20 witnesses same pattern as RC2, upstream suites same failure sets.

## 1. Lazy bodies for dependency modules (`astroid/_lazy_body.py`, builder/rebuilder/scoped_nodes/transforms, pylinter)

During pylint's sequential `check()`, modules built from files that are NOT lint targets (stdlib, site-packages)
park function bodies whose rebuild has no effect outside the function (no `global`/`nonlocal`, no attribute
stores, no `from` imports, no PEP 695 type params — decided from the raw ast; checked against a full walk on
78,702 stdlib functions, 0 mismatches). A parked body is rebuilt and transformed on its first ordinary read
(`.body`, `.locals`, `get_children`, lookups, inference...) with the transform set snapshotted at build time.
Deferral is allowed only while the registered transforms are exactly astroid's stock set; any plugin
registration before a build makes that build eager. Targets, the astroid API outside `check()`, and `--jobs`
workers stay eager. `extra_decorators` no longer builds method bodies it discards.

Stated contract (introspection only): a parked FunctionDef's instance `__dict__` lacks `body`/`locals` until the
first ordinary read; stock callbacks on a deferred body run at first access, so their non-node side effects move
(modules a stock predicate's inference would import, inference-cache clears, `Module.rare_nodes_recorded`
retirement); RecursionError headroom at materialisation depends on the access depth. Acceptance: the seven S024
lazy witnesses equal stock (they closed the earlier lookup-only form), 636 stdlib modules identical when fully
materialised.

## 2. Generated-source templates (`astroid/_source_templates.py`, builder `_data_build`)

When a brain builds the same generated text (namedtuple, enum, typing...) a third time, the freshly rebuilt tree
(before any caller, transform or inference sees it) is recorded as a flat plan holding no node or mutable
object; later builds of that text get brand-new node graphs from the plan, then the normal `_post_build`
(transforms with the live registry, tips, from-import locals, delayed assattr) runs on them. Nothing after the
rebuild is shared. Falls back to a fresh parse+rebuild for builder subclasses, a patched `ast.parse` /
`_parse_string` / rebuilder / `astroid.nodes`, texts that can warn while parsing, unknown value types, Python
>= 3.15. Ground truth: 548/548 planned texts from all seven phases identical to fresh builds before and after
transforms on 3.11–3.14. Contract (introspection only): fewer `compile` audit events; immutable atoms shared with
the plan; node `__init__`/`postinit` not re-run for re-issued trees.

## 3. Index scan respelling (`_lazy_body.py`)

`\bfor\b` respelled `f(?<!\wf)or\b` (identical matches and offsets by construction; 0 mismatches over 1,427
files). Scan cost 0.54 s → 0.04 s over the seven phases.
