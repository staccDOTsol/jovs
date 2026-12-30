# Journal of Open Verified Science (JOVS)

[![Zenodo DOI 10.5281/zenodo.25807427](https://zenodo.org/badge/DOI/10.5281/zenodo.25807427.svg)](https://doi.org/10.5281/zenodo.25807427)

Zero-APC Diamond Open Access journal for machine-checked proofs and explicit counterexamples with pinned artifacts, SHA-256 checksum manifests, JATS 1.3 XML, and a public JSON API.

**Cite the issue archive**

Dunn, Jarett (2026). *Journal of Open Verified Science (JOVS), Volume 1, Issue 1, v1.0.4*. Zenodo. [10.5281/zenodo.25807427](https://doi.org/10.5281/zenodo.25807427) · [CITATION.cff](CITATION.cff)

- Live site: https://staccdotsol.github.io/jovs
- Repository: https://github.com/staccDOTsol/jovs
- Founding editor: Jarett Dunn (@staccoverflow), Founding Editor-in-Chief & Publisher
- Founding date: 2026-12-30
- Volume 1, Issue 1: 10 research articles
- License: CC-BY-4.0 for content, MIT for code
- APC: 0 USD
- External editorial board: RECRUITING_0_OF_5 (0 of 5 appointed)
- Individual article DOIs await Crossref membership. The DataCite DOI covers the complete issue archive.
- e-ISSN status: READY_TO_FILE_US_ISSN_UPLINK (no ISSN assigned yet)

## Honest state at a glance

| Item | Status |
| --- | --- |
| Founding issue articles | 10 (jovs-2026-0001 through jovs-2026-0010) |
| Founding issue authorship | All 10 authored by founding editor Jarett Dunn (@staccoverflow) |
| Local Lean hygiene | 5 local Lean files, 0 sorry / admit / native_decide / axiom statements after comment stripping |
| Local SHA-256 verification | 42 of 42 checksum entries match |
| JATS 1.3 XML | 10 generated and xml.etree parsed |
| Reviews | Read from reviews/jovs-2026-*.json; missing reviews render as IN_REVIEW |
| External editorial board | 0 of 5, public recruitment open |
| US e-ISSN | READY_TO_FILE_US_ISSN_UPLINK, not filed |
| Crossref membership | PENDING_CROSSREF_MEMBERSHIP, no prefix |
| Zenodo archive | [v1.0.4](https://doi.org/10.5281/zenodo.25807427) archived with a permanent DataCite DOI |
| DOAJ | BLOCKED: needs external board of at least 5 and non-founder authors |
| Scopus | BLOCKED: needs at least 1 year and 2 issues |
| PubMed Central | BLOCKED: needs at least 25 final biomedical articles and 2 years publisher history |

## Articles

| ID | Kind | Title | Artifact |
| --- | --- | --- | --- |
| jovs-2026-0001 | PROOF | Unconditional Linear Lower Bound sat*(n, N) >= n + 3 for All n >= 3 | Lean 4.37.1 formalization, PDF, 5 references |
| jovs-2026-0002 | PROOF | Universal Linear Lower Bound n + 1 for Induced Saturation of A_k ⊕ P and P ⊕ A_k | Lean 4.37.1 formalization, PDF, 7 references |
| jovs-2026-0003 | PROOF | Exact Induced Saturation Numbers and Single-Point Spectra in 2D Hypergrids | 4 Lean 4.37.1 modules, PDF, 3 references |
| jovs-2026-0004 | PROOF | An Explicit Constant K <= 8 for the Park-Pham / Kahn-Kalai Theorem | Hybrid Lean core plus Decimal certificate, PDF |
| jovs-2026-0005 | PROOF | An Explicit Constant c <= 6 for the q-Spread Threshold and Robust Sunflower Lemma | Hybrid Lean core plus Decimal certificate, PDF |
| jovs-2026-0006 | PROOF | Zarankiewicz Problem z(m, n; 2, 2) in Zero-Import Lean 4 | 38 theorems, zero imports |
| jovs-2026-0007 | COUNTEREXAMPLE | Christophersen Counterexamples: Exact Finite Combinatorial and Invariant Certificates | 15 theorems, zero imports |
| jovs-2026-0008 | COUNTEREXAMPLE | Everett-Reed Counterexample: Exact 8n-Vertex Graph Family Certificates | 16 theorems, zero imports |
| jovs-2026-0009 | COUNTEREXAMPLE | Lovasz-Plummer Counterexample: Exact Structural and Matching Certificates | 18 theorems, zero imports |
| jovs-2026-0010 | COUNTEREXAMPLE | Viterbo Equality Case Counterexamples: Exact Algebraic and Interval Certificates | 15 theorems, zero imports |

## Layout

- journal.config.json: single source of truth for journal metadata, indexing status, board status, and identifiers.
- docs/: deployed GitHub Pages site. docs/index.html is the live feed; docs/articles/<id>/ holds article pages, JATS XML, citation BibTeX, PDFs, artifacts, and v1.0.2 ADDENDUM.md notices; docs/api/v1/ holds JSON feeds; docs/policies/index.html renders all policies; docs/reverification/index.html renders the append-only v1.0.2 defect reverification ledger.
- policies/: markdown sources for the 7 policies.
- reviews/: review transcripts owned by the sibling review process. The build script only reads this directory and never writes it. Missing files render as IN_REVIEW. Original review records are append-only and were not mutated for v1.0.2.
- reverification/vol1-issue1.json: append-only v1.0.2 ledger reconciling all 45 flagged defects to real review nodes in docs/tree.json and to per-article ADDENDUM.md files.
- plumbing/FILINGS.md: copy-paste filing dossiers for US e-ISSN, Crossref, Zenodo, DOAJ, Scopus, and PMC.
- plumbing/crossref/vol1-issue1-deposit.xml: staged Crossref 5.3.1 deposit, NOT_YET_DEPOSITED, placeholder prefix 10.XXXXX.
- scripts/build_and_verify.py: extracts true article metadata, verifies checksums and Lean hygiene, generates JATS XML, BibTeX, article pages, Crossref deposit, API JSON, feed UI, and policy pages, then validates everything.
- worker/: optional Cloudflare Worker edge proxy and feed cache (deploy only after Cloudflare auth is available).
- .github/: issue templates for structured submissions and review reports plus the desk-check workflow.

## Build and verify

```sh
python3 scripts/build_and_verify.py
```

The build script:

- Scans docs/articles/jovs-2026-0001 through jovs-2026-0010.
- Verifies local SHA-256 digests against each SHA256SUMS.txt.
- Strips Lean comments and verifies zero sorry, admit, native_decide, or axiom statements in local Lean files.
- Reads reviews/jovs-2026-*.json if present and renders IN_REVIEW when absent.
- Reads reverification/vol1-issue1.json, links every defect to its review node, publishes docs/api/v1/reverification.json and docs/reverification/index.html, and renders per-article ADDENDUM.md notices.
- Generates article.xml (JATS 1.3), citation.bib, and index.html with Google Scholar citation meta tags for every article.
- Generates plumbing/crossref/vol1-issue1-deposit.xml (Crossref 5.3.1, placeholder, NOT_YET_DEPOSITED).
- Generates docs/api/v1/articles.json, feed.json, and stats.json.
- Generates docs/index.html live feed with embedded JSON plus live refresh, filter chips, gate badges, defect pills, and honest indexing status.
- Generates docs/policies/index.html from the 7 policy sources.
- Validates all XML and JSON, checks all internal links, and fails on fake DOIs, em or en dashes, the retired handle, fake board claims, or approvals without real reviews.

## Submission and review

- Submit a paper: https://github.com/staccDOTsol/jovs/issues/new?template=submit_paper.yml
- Submit a review report: https://github.com/staccDOTsol/jovs/issues/new?template=review_report.yml
- Policies: https://staccdotsol.github.io/jovs/policies/
- Filing dossiers: plumbing/FILINGS.md

AI-first cross-family adversarial review is used with named human Editor-of-Record accountability. AI systems are never authors. No review, approval, board member, DOI, or ISSN is invented.

## License

- Content, PDFs, JATS XML, and site text: CC-BY-4.0, see LICENSE-CONTENT.
- Build scripts, site code, and worker code: MIT, see LICENSE.
- Article artifacts: MIT unless stated in the article directory.
