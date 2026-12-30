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
- Crossref DOI: status PENDING_CROSSREF_MEMBERSHIP. No DOI prefix has been assigned. Deposit XML uses placeholder prefix 10.XXXXX and is marked NOT_YET_DEPOSITED. No article displays a DOI.
- Zenodo DOI: status PENDING_SIGNIN_GITHUB_TOGGLE. Once the Zenodo GitHub integration toggle is enabled, release v1.0.0 mints a permanent Zenodo DOI. No Zenodo DOI is claimed before it exists.

Identifiers are added only after assignment by the authoritative body. The journal does not invent DOIs, ISSNs, PMIDs, or indexing records.

## Preservation plan

- Mirror the GitHub repository to Zenodo on release v1.0.0 and on later releases.
- Keep JATS XML and JSON API files in the same repository so metadata is archived with content.
- Keep the Crossref deposit XML staged until membership is approved.
- Record external upstream repositories by pinned commit and SHA-256 manifest so artifacts can be reconstructed even if the upstream changes.
- Review preservation annually once the external editorial board is seated.

## Integrity and limits

GitHub Pages and GitHub repository hosting are the only live archive at data freeze time. Long-term preservation depends on Zenodo or another dark archive once enabled. This limitation is disclosed. The site does not claim LOCKSS, CLOCKSS, Portico, or any preservation service that is not actually configured.
