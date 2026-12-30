# Addendum: jovs-2026-0004 v1.0.2 reverification

- **Original review file:** `reviews/jovs-2026-0004.json` (append-only, unchanged)
- **Original verdict:** `ACCEPT_WITH_NOTES`
- **Original reviewer:** `AI reviewer (deepseek-flash (V4.1))`
- **Reviewed at:** `2026-12-30T04:15:00Z`
- **Defects flagged in original review:** 6
- **Reverification date:** 2026-12-30
- **Mutation policy:** original review JSON and Markdown records were not modified.

## Defect reconciliation

| # | Severity | Category | Flagged issue and source | Reconciliation in v1.0.2 | Status |
| ---: | --- | --- | --- | --- | --- |
| 1 | MED | SCOPE | K = 7 is explicitly on HOLD because its Case 1 uses a greedy-path assumption, and K = 9 and K = 10 carry the same unclosed Case 1 audit note; only K = 8 and K = 12 are claimed path-assumption-free. (MANIFEST.md:9; main.tex:51-54) | K = 7 remains explicitly on HOLD because its Case 1 uses a greedy-path assumption. K = 9 and K = 10 keep the same unclosed Case 1 audit note. Only K = 8 and K = 12 are claimed path-assumption-free. | RECONCILED_IN_ADDENDUM |
| 2 | MED | METADATA | The JSON output records elapsed_s 77.55 while the upstream repository README text cites 78.21s from an earlier run; the package prefers the JSON value but the source README remains unreconciled. (MANIFEST.md:10; main.tex:73) | The package cites the SHA-256-verified JSON value elapsed_s 77.55. The upstream README text 78.21s is from an earlier run. The package value is used and the upstream text discrepancy is recorded here without mutating the upstream repository. | RECONCILED_IN_ADDENDUM |
| 3 | MED | METADATA | ParkPhamK8.lean, the Python certifier and the JSON certificate are not staged in the article directory; the 139-line scan, zero-float claim and 909-box rerun cannot be verified from package contents alone. (MANIFEST.md:13-24; SHA256SUMS.txt:1-4) | Reverification confirms ParkPhamK8.lean, the Python certifier and the JSON certificate are not staged in the article directory. Their pinned digests are listed in MANIFEST.md, but the 139-line scan, zero-float claim and 909-box rerun are not claimed as verified from package contents alone. | RECONCILED_IN_ADDENDUM |
| 4 | MED | SCOPE | The Lean layer covers rational arithmetic, tail thresholds and generic DP soundness only; the probabilistic halving iteration relies on Bell Proposition 4 and the 909-box certificate sits outside Lean. (main.tex:69-79) | The Lean layer covers rational arithmetic, tail thresholds and generic DP soundness only. The probabilistic halving iteration relies on Bell Proposition 4 and the 909-box certificate sits outside Lean. No end-to-end Lean claim is made. | RECONCILED_IN_ADDENDUM |
| 5 | LOW | CITATION | PP24 and TV24 use surname-only author lists with explicit verify-initials notes, and TV24 pairs a 2024 year with arXiv:2303.02144, which should be confirmed against the live record. (references.bib:1-27) | PP24 and TV24 retain surname-only author lists with verify-initials notes. TV24 keeps its 2024 year paired with arXiv:2303.02144. This addendum records that live bibliographic verification is still owed and invents no initials or dates. | RECONCILED_IN_ADDENDUM |
| 6 | MED | ENDOGENY | The founding issue is single-author throughout and this package is the companion target of the same-author cross-citation Dun26PP8 in jovs-2026-0005. (main.tex:1-21) | The founding issue remains single-author and this package is the same-author companion of Dun26PP8 in jovs-2026-0005. The cross-citation is disclosed as structural endogeny. | RECONCILED_IN_ADDENDUM |

## Evidence and boundaries

- This addendum is a transparent reconciliation record. It does not mutate the original review, verdict, or reviewer gates.
- Local Lean checks for jovs-2026-0008, jovs-2026-0009 and jovs-2026-0010 were run with Lean 4.37.1 and the documented `-DautoImplicit=false` flag, exiting 0 with 0 errors and 0 warnings.
- Checksums for every staged file listed in `SHA256SUMS.txt`, including this addendum, are recomputed and verified by the JOVS build and receipts checker.
- Unresolved bibliography, staging, scope and founding-issue endogeny items remain explicitly disclosed rather than marked fixed or invented.
