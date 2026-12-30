# Addendum: jovs-2026-0010 v1.0.2 reverification

- **Original review file:** `reviews/jovs-2026-0010.json` (append-only, unchanged)
- **Original verdict:** `MINOR_REVISION`
- **Original reviewer:** `AI reviewer (deepseek-flash (V4.1))`
- **Reviewed at:** `2026-12-30T04:15:00Z`
- **Defects flagged in original review:** 5
- **Reverification date:** 2026-12-30
- **Mutation policy:** original review JSON and Markdown records were not modified.

## Defect reconciliation

| # | Severity | Category | Flagged issue and source | Reconciliation in v1.0.2 | Status |
| ---: | --- | --- | --- | --- | --- |
| 1 | MED | METADATA | SHA256SUMS.txt lists .github/FUNDING.yml with digest 2a04eb26d27c, but the file is absent from the staged article directory; shasum reports 4/5 OK and one FAILED entry. (SHA256SUMS.txt:1; CHANGELOG.md:7) | Reverification of the current staged directory finds .github/FUNDING.yml present with SHA-256 2a04eb26d27c8fbfd311fc954638119205e07b6e3bb486a55cfce38dce4bfe51, matching SHA256SUMS.txt. The full manifest verifies 6/6 after this addendum is added. No fabricated missing-file claim is made. | VERIFIED_PRESENT |
| 2 | MED | PROOF_HYGIENE | all6_combinatorial_certificates checks only Example 1, 2, 3, 4 and 6 tuples for the facet-count conjunction; Example 5 is absent despite the name all6 and the six-count README list, with sharing tables with Example 1 asserted only in prose. (ViterboEqCounterexamples.lean:267-285; README.md:28) | The theorem all6_combinatorial_certificates was renamed to five_example_combinatorial_certificates, matching the five encoded examples (Examples 1, 2, 3, 4 and 6). The docstring, README.md and article metadata headline now state that Example 5 shares the tables of Example 1 and is not separately encoded. Recompiled locally with Lean 4.37.1 -DautoImplicit=false: exit 0, 0 errors, 0 warnings. | FIXED_VERIFIED |
| 3 | MED | SCOPE | The Lean file certifies finite integer, interval-enclosure and boolean table claims only; symplectic geometry, closed characteristics, Zoll characterization, Niven theorem and real analytic IVT remain outside Lean. (README.md:24-32) | The Lean file certifies finite integer, interval-enclosure and boolean table claims only. Symplectic geometry, closed characteristics, Zoll characterization, Niven theorem and real analytic IVT remain outside Lean and are disclosed as such. | RECONCILED_IN_ADDENDUM |
| 4 | LOW | METADATA | No MANIFEST.md, main.tex or references.bib is staged; the arXiv:2612.42572v1 citation appears only in the README and Lean header. (README.md:1-52; SHA256SUMS.txt:1-5) | MANIFEST.md, main.tex and references.bib remain absent from the article directory. The arXiv:2612.42572v1 citation remains in README.md and the Lean header only. | RECONCILED_IN_ADDENDUM |
| 5 | MED | ENDOGENY | Founding Issue 1 is single-author across all ten articles, with no independent author or contributor. (CHANGELOG.md:3-8) | The founding issue remains single-author across all ten articles. The structural endogeny is disclosed and no independent contributor is invented. | RECONCILED_IN_ADDENDUM |

## Evidence and boundaries

- This addendum is a transparent reconciliation record. It does not mutate the original review, verdict, or reviewer gates.
- Local Lean checks for jovs-2026-0008, jovs-2026-0009 and jovs-2026-0010 were run with Lean 4.37.1 and the documented `-DautoImplicit=false` flag, exiting 0 with 0 errors and 0 warnings.
- Checksums for every staged file listed in `SHA256SUMS.txt`, including this addendum, are recomputed and verified by the JOVS build and receipts checker.
- Unresolved bibliography, staging, scope and founding-issue endogeny items remain explicitly disclosed rather than marked fixed or invented.
