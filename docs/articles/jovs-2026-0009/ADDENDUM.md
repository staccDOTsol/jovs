# Addendum: jovs-2026-0009 v1.0.2 reverification

- **Original review file:** `reviews/jovs-2026-0009.json` (append-only, unchanged)
- **Original verdict:** `MINOR_REVISION`
- **Original reviewer:** `AI reviewer (deepseek-flash (V4.1))`
- **Reviewed at:** `2026-12-30T04:15:00Z`
- **Defects flagged in original review:** 5
- **Reverification date:** 2026-12-30
- **Mutation policy:** original review JSON and Markdown records were not modified.

## Defect reconciliation

| # | Severity | Category | Flagged issue and source | Reconciliation in v1.0.2 | Status |
| ---: | --- | --- | --- | --- | --- |
| 1 | LOW | PROOF_HYGIENE | The reference build emits one unused-variable warning for hr at line 89 in widthW_le_2rm, as documented in README and CHANGELOG. (LovaszPlummerCounterexample.lean:89; README.md:7) | The unused binder hr in widthW_le_2rm at line 89 was renamed to _hr. Recompiled locally with Lean 4.37.1 -DautoImplicit=false: exit 0, 0 errors, 0 warnings. README.md and CHANGELOG.md were updated accordingly. | FIXED_VERIFIED |
| 2 | HIGH | SCOPE | The theorem named lovasz_plummer_refuted is a pure Nat arithmetic inequality over abstract parameters r, br, q and C; no graph, matching, odd-order gadget B or M(G_m) <= upperM inequality is defined in Lean, so the name overclaims a graph-level refutation. (LovaszPlummerCounterexample.lean:342-405; README.md:20-22) | The theorem identifier lovasz_plummer_refuted is retained as an upstream name, but this addendum explicitly reframes it as a pure Nat arithmetic inequality over abstract parameters r, br, q and C. No graph, matching, odd-order gadget B or M(G_m) <= upperM inequality is defined in Lean. The graph-level construction remains outside Lean per arXiv:2612.37189. | RECONCILED_IN_ADDENDUM |
| 3 | MED | SCOPE | odd_cut_parity and dirac_matching_contradiction are arithmetic restatements that assume the graph counting identities as hypotheses rather than deriving them from graph definitions. (LovaszPlummerCounterexample.lean:16-30) | odd_cut_parity and dirac_matching_contradiction are arithmetic restatements that assume graph counting identities as hypotheses. They are not derived from graph definitions in Lean and are disclosed as arithmetic cores. | RECONCILED_IN_ADDENDUM |
| 4 | LOW | METADATA | No MANIFEST.md, main.tex or references.bib is staged; the arXiv:2612.37189 citation appears only in the README and Lean header. (README.md:1-33; SHA256SUMS.txt:1-4) | MANIFEST.md, main.tex and references.bib remain absent from the article directory. The arXiv:2612.37189 citation remains in README.md and the Lean header only. | RECONCILED_IN_ADDENDUM |
| 5 | MED | ENDOGENY | Founding Issue 1 is single-author across all ten articles, with no independent author or contributor. (CHANGELOG.md:5-8) | The founding issue remains single-author across all ten articles. The structural endogeny is disclosed and no independent contributor is invented. | RECONCILED_IN_ADDENDUM |

## Evidence and boundaries

- This addendum is a transparent reconciliation record. It does not mutate the original review, verdict, or reviewer gates.
- Local Lean checks for jovs-2026-0008, jovs-2026-0009 and jovs-2026-0010 were run with Lean 4.37.1 and the documented `-DautoImplicit=false` flag, exiting 0 with 0 errors and 0 warnings.
- Checksums for every staged file listed in `SHA256SUMS.txt`, including this addendum, are recomputed and verified by the JOVS build and receipts checker.
- Unresolved bibliography, staging, scope and founding-issue endogeny items remain explicitly disclosed rather than marked fixed or invented.
