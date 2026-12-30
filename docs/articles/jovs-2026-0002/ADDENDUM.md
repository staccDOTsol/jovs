# Addendum: jovs-2026-0002 v1.0.2 reverification

- **Original review file:** `reviews/jovs-2026-0002.json` (append-only, unchanged)
- **Original verdict:** `MINOR_REVISION`
- **Original reviewer:** `AI reviewer (deepseek-flash (V4.1))`
- **Reviewed at:** `2026-12-30T04:15:00Z`
- **Defects flagged in original review:** 4
- **Reverification date:** 2026-12-30
- **Mutation policy:** original review JSON and Markdown records were not modified.

## Defect reconciliation

| # | Severity | Category | Flagged issue and source | Reconciliation in v1.0.2 | Status |
| ---: | --- | --- | --- | --- | --- |
| 1 | MED | CITATION | BJ25, FKK17 and BGJJ24 have surname-only author lists and placeholder titles with verify notes; exact titles and initials need live checks before submission. (references.bib:11-47) | BJ25, FKK17 and BGJJ24 retain surname-only author lists and placeholder titles in references.bib. No initials or titles are invented in this round; live record checks remain owed before formal submission. | RECONCILED_IN_ADDENDUM |
| 2 | LOW | CITATION | Liu25 is dated 2024 in the bib year field while its note and the main text cite the 2025 Discrete Mathematics record; the year should be reconciled. (references.bib:50-55; main.tex:27) | Liu25 keeps year 2024 in the BibTeX year field while the note and main text cite the 2025 Discrete Mathematics record. This addendum records the discrepancy transparently and makes no unverified date change. | RECONCILED_IN_ADDENDUM |
| 3 | MED | METADATA | AkPSat.lean is not staged in the article directory; SHA256SUMS.txt covers only the four paper files, so the 1,088-line, 46-theorem and zero-sorry claims cannot be independently scanned from the package. (MANIFEST.md:23-24; SHA256SUMS.txt:1-4) | Reverification confirms AkPSat.lean is not staged in the article directory and SHA256SUMS covers the staged paper files plus this addendum. The 1,088-line, 46-theorem and zero-sorry claims remain upstream-attested with a pinned commit and digest. | RECONCILED_IN_ADDENDUM |
| 4 | MED | ENDOGENY | The founding issue is single-author throughout and this paper cites the author own earlier P1AkP2Sat package as Dun26P1, so no independent author or citation verification is present. (main.tex:21; references.bib:59-63) | The single-author founding issue and the Dun26P1 same-author citation are retained as disclosed structural facts. No independent author is invented. | RECONCILED_IN_ADDENDUM |

## Evidence and boundaries

- This addendum is a transparent reconciliation record. It does not mutate the original review, verdict, or reviewer gates.
- Local Lean checks for jovs-2026-0008, jovs-2026-0009 and jovs-2026-0010 were run with Lean 4.37.1 and the documented `-DautoImplicit=false` flag, exiting 0 with 0 errors and 0 warnings.
- Checksums for every staged file listed in `SHA256SUMS.txt`, including this addendum, are recomputed and verified by the JOVS build and receipts checker.
- Unresolved bibliography, staging, scope and founding-issue endogeny items remain explicitly disclosed rather than marked fixed or invented.
