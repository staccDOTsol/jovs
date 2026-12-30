# Archiving and Preservation Policy

## Current archive

- Primary public archive: GitHub repository https://github.com/staccDOTsol/jovs
- Published site: https://staccdotsol.github.io/jovs (GitHub Pages from docs/)
- Article artifacts: docs/articles/jovs-2026-0001 through docs/articles/jovs-2026-0010
- API snapshots: docs/api/v1/articles.json, feed.json, stats.json
- Policies: policies/ sources rendered to docs/policies/index.html
- Filing dossiers: plumbing/FILINGS.md and plumbing/crossref/vol1-issue1-deposit.xml

## Versioning

- Source artifacts are pinned to git commits, including upstream Lean repositories when linked.
- Each article directory has a SHA256SUMS.txt manifest.
- The build recomputes local SHA-256 digests and reports mismatches or missing files instead of hiding them.
- Published article edits require a new commit and a new checksum manifest.
- Corrections and retractions remain visible in history.

## Formats

- Manuscripts: PDF where supplied, LaTeX source where supplied.
- Machine-readable full text metadata: JATS 1.3 XML for every article.
- Citations: BibTeX citation.bib per article plus original references.bib where supplied.
- Checksums: SHA-256 manifests plus rendered digest tables.
- Feed and statistics: JSON under /api/v1/.
- Web pages: static HTML with embedded CSS and JavaScript, no external runtime dependency.

## Persistent identifiers

- e-ISSN: status READY_TO_FILE_US_ISSN_UPLINK. No ISSN has been assigned. No ISSN is displayed.
- Zenodo archives Volume 1, Issue 1 (v1.0.4) under the permanent DataCite DOI [10.5281/zenodo.25807427](https://doi.org/10.5281/zenodo.25807427).
- Individual article DOIs await Crossref membership. No prefix has been assigned. Deposit XML uses placeholder prefix 10.XXXXX and is marked NOT_YET_DEPOSITED.

Identifiers are added only after assignment by the authoritative body. The journal does not invent DOIs, ISSNs, PMIDs, or indexing records.

## Preservation plan

- Archive subsequent GitHub releases on Zenodo and record each version's DOI after publication.
- Keep JATS XML and JSON API files in the same repository so metadata is archived with content.
- Keep the Crossref deposit XML staged until membership is approved.
- Record external upstream repositories by pinned commit and SHA-256 manifest so artifacts can be reconstructed even if the upstream changes.
- Review preservation annually once the external editorial board is seated.

## Integrity and limits

GitHub Pages and the repository serve the current journal. Zenodo preserves the v1.0.4 snapshot. The site does not claim LOCKSS, CLOCKSS, Portico, or any preservation service that is not actually configured.
