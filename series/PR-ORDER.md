# Proposed upstream PR order

The shipped mailboxes preserve the validated numeric order. The review order below is deliberately different: it starts with small, testable changes and separates pure lint-work reductions from process-policy changes. A maintainer who changes the order should rediff each PR against current main rather than cherry-pick a dependent hunk out of sequence.

No grouped or season result is an isolated patch effect. Each commit message states whether its number is isolated, composite, a census, or a correctness-only result. In particular, the S025 release result is **46.9031% whole-command wall saved versus pinned stock, 42/42 paired wins, for `python -m pylint`**; the same bytes with the exit hook disabled saved about **23.6%**, while roughly 10.3 seconds of the seven-phase total was teardown. Those are two parts of one final-tree measurement, not effects to distribute among patches.

The risk dispositions also incorporate the contemporaneous 90-hunk review and paired witnesses in `../upstream-suites-semantic/semantic/HUNK-REVIEW.md`: 10 of 32 post-S022 mechanism families are currently classified unsound on supported mutation/extension/lifecycle inputs. “Rebases cleanly” therefore does not mean “ready to upstream unchanged.”

## Application dependencies

Logical/shared-state edges in the generated series are:

- 0001 → 0002
- 0003 → 0013 → 0017
- 0004 → 0009 → 0034 (0034 is the explicit-inference repair)
- 0005 → 0011 → 0028 → 0018 (0028 repairs the recursion-headroom contract; rediff when reordering)
- 0007 → 0010 and 0016
- 0008 → 0026
- 0002/0009 → 0029 (0029 restores delayed `AssignAttr` ordering)
- 0030 → 0031 and 0032; 0030 is one cross-repository mechanism and must coordinate its Astroid producer with its conservative Pylint consumers
- 0033 → 0036 → 0037 → 0038 → 0040, with 0036 → 0039
- 0041 → 0045 when proposed as one Unicode-prefilter family
- 0047 → 0054
- 0052 → 0057
- 0056 and 0057 remain separate tail changes; 0056/0057 → 0058, the runtime-only integration-hardening patch

These are mechanism dependencies, not a claim that every shared-file context line is an API dependency. Patches 0030 and 0055 each have matching commits in both repositories, which is why the 57 mechanisms produce 32 Astroid plus 27 Pylint commits.

## Smallest-risk-first queue

1. **Correctness/lifecycle with no speed claim:** 0019, 0028, 0029, 0034, 0039, and 0052. Submit a repair beside the optimization whose contract it repairs when that optimization is not already upstream.
2. **Narrow exact-shape filters:** 0015, 0020, 0025, 0027, 0035, 0042, and 0047→0054. Each should carry its focused fallback/customization tests.
3. **Contract-limited changes, only with explicit boundary tests:** 0041+0045, 0043, 0044, 0046+0048, 0049, 0051, and 0052. Their current standard-corpus behavior is not proof over mutable streams, filesystems, checker subclasses, or public lifecycle observation.
4. **Older core chains:** 0003→0013→0017; 0007 followed by 0010 and 0016; then 0001→0002, 0004→0009→0034, and 0005→0011→0028→0018. The S022 semantic witnesses remain required tests even where S023 repaired a known defect.
5. **Checker inference changes:** 0021 and 0022 only with observable-inference/exception witnesses; 0008→0026 only after repairing its alias/tip boundary; 0006 only after catalog-freshness repair and the four pyreverse fixture updates.
6. **Hold for repair or isolated evidence:** 0014, 0023, 0024, 0026, 0030→0031→0032, 0033→0036→0037→0038→0040, 0050, 0053, and 0055. Paired public-extension witnesses reproduce lost diagnostics, stale MRO/exception answers, re-entrant option drift, changed descriptors, and stale annotation names; other listed items have sub-noise/adverse evidence.
7. **Process policy last:** 0056 collector pacing and 0057 fast exit are not ordinary semantic-preserving optimizations. Propose them only together with 0058, its explicit opt-outs/automatic declines, and its companion console-entry metadata; do not quote 0057 as lint speed. Final exact-byte `python -m pylint` cost was -0.0361% whole-command (2/6) and -0.0516% with the hook disabled on the same bytes (2/6), inside a -0.0379% (3/6) identical-tree control.

## Per-patch disposition

| Patch(es) | Mechanism/evidence | Upstream disposition |
|---|---|---|
| 0001→0002 | Definition-position shortcut then direct rebuilt-node construction; S005 result is composite, not isolated | Late core PR; retain tokenizer and constructor-hook fallbacks |
| 0003→0013→0017 | Live Borg manager, native single-result storage, root loop | Medium-risk inference-core chain; descriptor/read-count tests first |
| 0004→0009→0034 | Lexical `self` ownership, early rebuilder-state release, explicit-tip guard; historical S011 +1.4903% is not final-form attribution | Submit together only after public inference-tip tests |
| 0005→0011→0028→0018 | Shared cache access, `_PathRestore`, recursion repair, metaclass seen-set | 0028 repairs the known headroom defect; still require recursion/exception/close tests |
| 0006 | Deprecated-attribute masks; S018 composite +0.5565%, 24,944/25,893 rejects | Hold for catalog freshness/tip repair and four fixture refreshes |
| 0007→0010,0016 | Indexed Call transforms, tuple traversal, builtin layout; strong composite/removal evidence | High value, high extension risk; repair callable-metadata admission and registry mutation tests first |
| 0008→0026 | Namespace-first assignment and receiver gate | Hold: alias correctness plus skipped-tip behavior; 0026 isolated web diagnostic was adverse |
| 0012 | Empty constraint/all fast path | Early/medium with builtin customization and generator-lifetime tests |
| 0014 | Lazy duplicate set | Do not lead: +0.1437%, 2/3 is inside noise and later variants were adverse |
| 0015 | Exact namedtuple formatting operands | Early, small exact-shape PR |
| 0019 | Install namespace-first reassignment predicates after discovery | First maintenance PR; no new speed attribution |
| 0020 | Exact immutable dangerous defaults | Early with explicit-inference guards; 2,746/2,928 admissions |
| 0021 | Infer special-method returns only when consumed | Strong evidence (+1.2403%, 41/42), but observable-inference tests are required |
| 0022 | Timeout CallSite gate | Medium; test `*args`/`**kwargs` inference and exception behavior |
| 0023 | Mutation-name/receiver hoists | Hold: no isolated positive evidence and broader variant was negative |
| 0024 | Nested min/max precondition | Drop from first PR wave: no proven gain; cache hits were cheaper than the guard |
| 0025 | List-render spelling gate | Early under canonical-renderer contract |
| 0027 | Release local token sequence | Early/medium memory-lifetime PR; historical RSS result is diagnostic, not fresh marginal timing |
| 0028 | Inline `_PathRestore` repair | Correctness PR/no speed claim; restores exactly two recursion frames in the witness |
| 0029 | Restore delayed `AssignAttr` queue order | Correctness PR/no speed claim; stock-exact ordering witness |
| 0030→0031→0032 | Rare-node record, statement-free graft gate, Pylint function-exit consumers | Hold: in-place and subclass replacement witnesses create false absence summaries and suppress diagnostics; repair the producer invariant before coordinated Astroid/Pylint PRs |
| 0033→0036→0037→0038→0040 | Structural generation and MRO/exception memos | Hold: direct public `bases` writes reproduce stale exception and MRO answers; +1.41% web evidence for 0037 does not waive the invalidation defect |
| 0035 | Class-name prefilter before qname | Small rider; +0.1083/+0.1402% toggle crossed zero, so lead with work-count evidence, not a speed claim |
| 0039 | Generation advance for in-body typing tips | Correctness support/no speed claim |
| 0041+0045 | Line and whole-buffer Unicode prefilters | One focused family; 0041 measured roughly 0.4–0.8% of web, 0045 belongs to a +0.4588% composite |
| 0042 | Skip unused Compare inference | Medium; corrected estimate is about 22 ms on Werkzeug, with consumer-visible witnesses |
| 0043 | Sibling-package answer per Module | Contract-limited: filesystem/path mutation reproduces staleness; add a filesystem epoch or narrow the supported lifetime |
| 0044 | Empty encoding guard | Contract-limited: the skipped stream open is observable; require exact immutable stream ownership or preserve the read |
| 0046 | Reuse one TokenWrapper | Contract-limited: checker subclasses can observe/retain wrapper identity; exact builtin-checker admission is part of the contract |
| 0047→0054 | Comma spelling gate then indexed trailing-comma scan | Submit together after equivalence corpus; 30,446 comma tokens had zero differences |
| 0048 | Remove unread line-list construction | Pair with 0046's exact-checker contract; no percentage claim |
| 0049 | Directory-listing rejection cache | Contract-limited: file creation plus direct cache clear reproduces a stale rejection; preserve a shared filesystem/cache epoch |
| 0050 | Hoist fixme option read | Hold: a re-entrant checker can mutate config between comments and BASE loses the second diagnostic |
| 0051 | Bind pragma token constants | Contract-limited to process-constant tokenize globals/compiled pattern; 17.47 ms across seven phases |
| 0052 | Close owned reporter outputs | Correctness prerequisite under exit-owned-file contract; catching `SystemExit` observes earlier close, so test/document ownership |
| 0053 | Derived line-position descriptors | Hold or document as contract-only: values match, but cache-dictionary observation/deletion and mutable positions are public/plugin-visible |
| 0055 | String-annotation names memo | Hold for exact callback provenance: mutable `__module__` prefix is not exact identity; S025 +2.8429% is composite |
| 0056 | Young-generation pacing | Policy PR last and only with hardening; raw `_thread` witnesses defeat S025's preflight, so version/thread/embedding guards plus opt-outs are required |
| 0057 | Owned module-command fast exit | Policy PR last and only with hardening; S025 raw-exec/finalizer witnesses diverge, and the effect saves teardown only |
| 0058 | Explicit tuning controls, ownership declines, and private RECORD-bound console target | Integration policy tail: 17/17 source and 18/18 installed-console witnesses pass; apply the separate console-entry metadata to activate the console route. Six-round `python -m pylint` default (-0.0361%, 2/6) and same-byte hook-off (-0.0516%, 2/6) costs are inside the identical-tree null, not speed claims. |

The release branch may carry the verified stack while upstream proposals are decomposed. That does not turn contract-limited patches into unconditional upstream recommendations, and no component table should add medians from different trees.
