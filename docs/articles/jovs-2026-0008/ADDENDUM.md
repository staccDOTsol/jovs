# Addendum: jovs-2026-0008 v1.0.2 reverification

- **Original review file:** `reviews/jovs-2026-0008.json` (append-only, unchanged)
- **Original verdict:** `MINOR_REVISION`
- **Original reviewer:** `AI reviewer (deepseek-flash (V4.1))`
- **Reviewed at:** `2026-12-30T04:15:00Z`
- **Defects flagged in original review:** 6
- **Reverification date:** 2026-12-30
- **Mutation policy:** original review JSON and Markdown records were not modified.

## Defect reconciliation

| # | Severity | Category | Flagged issue and source | Reconciliation in v1.0.2 | Status |
| ---: | --- | --- | --- | --- | --- |
| 1 | MED | PROOF_HYGIENE | checkIndP6 has no soundness bridge lemma analogous to isIndP4_of_check; the README admits it is checked by inspection, so the boolean check in g3_all_nonedges_have_odd_path_b0 does not formally establish an induced length-5 path. (EverettReedCounterexample.lean:344-386; README.md:27) | checkIndP6 still has no soundness bridge lemma analogous to isIndP4_of_check. The README and this addendum state that the boolean check in g3_all_nonedges_have_odd_path_b0 is inspected rather than formally bridged to an induced length-5 path. No unproved bridge is invented. | RECONCILED_IN_ADDENDUM |
| 2 | LOW | PROOF_HYGIENE | The docstring above g3_twoEdges_exact still states 2 * /E(G_3)/ = 300 and /E(G_3)/ = 150 while the proved theorem is degreeSum 3 = 240, that is 120 edges. (EverettReedCounterexample.lean:368-372) | The docstring above g3_twoEdges_exact now states 2 * edge_count(G_3) = 240, that is edge_count(G_3) = 120, matching the proved theorem degreeSum 3 = 240. Recompiled locally with Lean 4.37.1 -DautoImplicit=false: exit 0, 0 errors, 0 warnings. | FIXED_VERIFIED |
| 3 | LOW | PROOF_HYGIENE | The exhaustive check covers only pairs with the first vertex in B_0 (8 x 24 = 192 pairs); extension to all vertex pairs via gnAdj_rot_aut is prose rather than a Lean theorem. (EverettReedCounterexample.lean:380-386; README.md:22) | The exhaustive check still covers only pairs with the first vertex in B_0, 8 x 24 = 192 pairs. Extension to all vertex pairs via gnAdj_rot_aut remains a prose argument rather than a Lean theorem and is disclosed as such. | RECONCILED_IN_ADDENDUM |
| 4 | MED | SCOPE | Membership of G_n in the target graph class (no odd hole, antihole or odd prism) and perfect contractility of every proper induced subgraph remain outside Lean despite the counterexample headline. (README.md:24-31) | Membership of G_n in the target graph class and perfect contractility of every proper induced subgraph remain outside Lean despite the counterexample headline. This boundary is disclosed. | RECONCILED_IN_ADDENDUM |
| 5 | LOW | METADATA | No MANIFEST.md, main.tex or references.bib is staged; the arXiv:2612.39609 citation lives only in the README and Lean header. (README.md:1-40; SHA256SUMS.txt:1-4) | MANIFEST.md, main.tex and references.bib remain absent from the article directory. The arXiv:2612.39609 citation remains in README.md and the Lean header only. | RECONCILED_IN_ADDENDUM |
| 6 | MED | ENDOGENY | Founding Issue 1 is single-author across all ten articles, with no independent contributor or authorial check. (CHANGELOG.md:5-8) | The founding issue remains single-author across all ten articles. The structural endogeny is disclosed and no independent contributor is invented. | RECONCILED_IN_ADDENDUM |

## Evidence and boundaries

- This addendum is a transparent reconciliation record. It does not mutate the original review, verdict, or reviewer gates.
- Local Lean checks for jovs-2026-0008, jovs-2026-0009 and jovs-2026-0010 were run with Lean 4.37.1 and the documented `-DautoImplicit=false` flag, exiting 0 with 0 errors and 0 warnings.
- Checksums for every staged file listed in `SHA256SUMS.txt`, including this addendum, are recomputed and verified by the JOVS build and receipts checker.
- Unresolved bibliography, staging, scope and founding-issue endogeny items remain explicitly disclosed rather than marked fixed or invented.
