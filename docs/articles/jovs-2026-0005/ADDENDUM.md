# Addendum: jovs-2026-0005 v1.0.2 reverification

- **Original review file:** `reviews/jovs-2026-0005.json` (append-only, unchanged)
- **Original verdict:** `MINOR_REVISION`
- **Original reviewer:** `AI reviewer (deepseek-flash (V4.1))`
- **Reviewed at:** `2026-12-30T04:15:00Z`
- **Defects flagged in original review:** 5
- **Reverification date:** 2026-12-30
- **Mutation policy:** original review JSON and Markdown records were not modified.

## Defect reconciliation

| # | Severity | Category | Flagged issue and source | Reconciliation in v1.0.2 | Status |
| ---: | --- | --- | --- | --- | --- |
| 1 | MED | METADATA | The JSON certificate records elapsed_s 262.23 while REPORT.md states 215.57s from an earlier run; the package cites the JSON value but the upstream report text is still inconsistent. (MANIFEST.md:9; main.tex:58,80) | The package cites the SHA-256-verified JSON value elapsed_s 262.23. The upstream REPORT.md value 215.57s is from an earlier run. The discrepancy is recorded here without mutating the upstream repository. | RECONCILED_IN_ADDENDUM |
| 2 | MED | PROOF_HYGIENE | main.tex describes q_spread_cost_ge_one as the integer-scaled proof of equation (1), but the staged Package contains no Lean definitions of q-spreadness, cover or cost, so that formalization claim is not auditable and overstates a likely arithmetic cancellation lemma. (main.tex:54-56) | This addendum narrows the wording: q_spread_cost_ge_one is an arithmetic core lemma, not a formalization of q-spreadness, cover or cost definitions. Those definitions are not staged in the article directory. No end-to-end theorem claim is made. | RECONCILED_IN_ADDENDUM |
| 3 | MED | METADATA | RobustSunflowerC6.lean, certify_robust_sf_c6.py and cert_robust_sf_c6.json are not staged; the 147-line scan, float-free check and 841-box rerun cannot be independently verified from the article directory. (MANIFEST.md:13-22; SHA256SUMS.txt:1-4) | Reverification confirms RobustSunflowerC6.lean, certify_robust_sf_c6.py and cert_robust_sf_c6.json are not staged in the article directory. Their digests are pinned in MANIFEST.md, and no local rerun is claimed from package contents alone. | RECONCILED_IN_ADDENDUM |
| 4 | MED | SCOPE | The Lean layer is limited to q-spread cost, rational arithmetic, tail thresholds and generic DP soundness; the probabilistic reduction relies on Bell Proposition 4 and the 841-box certificate remains outside Lean. (main.tex:63,80) | The Lean layer is limited to q-spread cost, rational arithmetic, tail thresholds and generic DP soundness. The probabilistic reduction relies on Bell Proposition 4 and the 841-box certificate remains outside Lean. | RECONCILED_IN_ADDENDUM |
| 5 | HIGH | ENDOGENY | The paper cites Dun26PP8, the same-author companion submitted as jovs-2026-0004 in the same single-author founding issue, creating an intra-issue self-citation dependency. (main.tex:54; references.bib:19-24) | The intra-issue self-citation to Dun26PP8, the same-author companion in jovs-2026-0004, remains a disclosed structural dependency. No independent author or citation check is invented. | RECONCILED_IN_ADDENDUM |

## Evidence and boundaries

- This addendum is a transparent reconciliation record. It does not mutate the original review, verdict, or reviewer gates.
- Local Lean checks for jovs-2026-0008, jovs-2026-0009 and jovs-2026-0010 were run with Lean 4.37.1 and the documented `-DautoImplicit=false` flag, exiting 0 with 0 errors and 0 warnings.
- Checksums for every staged file listed in `SHA256SUMS.txt`, including this addendum, are recomputed and verified by the JOVS build and receipts checker.
- Unresolved bibliography, staging, scope and founding-issue endogeny items remain explicitly disclosed rather than marked fixed or invented.
