# Vectors to 50% on the final release bytes (2026-09-23, box CPU 42/43, CPython 3.14)

Final bytes: 24.0 s seven-phase sum vs stock 44.4 s = 43.67% (judge). 50% needs 22.2 s, i.e. 1.8 s off.

Measured today:
- Interpreter flags (2 rounds, `rc2/timing-v3-probe.txt`): PYTHON_JIT=1 -0.98%, GC multiple 1000 (effectively off) +0.23%, PYTHONOPTIMIZE -0.01%. DEAD.
- Profile (`tmp/v3_profile.py` -> `rc2/v3-profile.json`): import 0.06 s/phase, GC 0.06-0.26 s/phase (1.1 s total). ~all time is lint work.
  **Stdlib dependency module builds (exclusive, incl. transforms) 0.77-1.16 s per phase = 6.35 s of the sum (~27%).**
- Naive cross-run cache (`tmp/v3_pickle_probe.py`): pickle fails on inference-tip closures; dill works but 110 modules = 490 MB, load 10.8 s vs build 1.2 s. DEAD in that form.
- Body census, web phase (`tmp/v3_body_census.py`): 109 dep modules, 234,224 nodes; 191,800 (82%) inside function bodies;
  687 of 5,000 functions ever inferred into; **134,774 nodes (57.5%) in bodies never touched.**

Lead: per-function lazy body materialisation for dependency (non-target) modules. Ceiling ~ 57% x (6.35 s minus compile share)
= roughly 2.5-3.5 s -> ~50.5-53% vs stock, cold, no cache. Must pass S024 scout B's seven witnesses that CLOSED
lookup-only deferral (registry changes after build, sibling tips reading .locals/.body, Module transforms, AST-cache aliases)
— new argument: materialise on ANY public access (.body/.locals/get_children/nodes_of_class), registry snapshot at build,
instance_attrs/global pre-scan from the raw ast. S024's ceiling (17.6/39.8 ms) priced only wholly-untouched modules.
- 2026-09-23 pylint: Opus agent lazy-bodies launched on rc2/work-L (per-function lazy dependency-body materialisation; acceptance = S024 scout B lazy_witness.py + rc2 witnesses + parity). $0 API.
