# JOVS Filing Dossiers and Live Status Tracker

Journal: Journal of Open Verified Science (JOVS)
URL: https://staccdotsol.github.io/jovs
Repository: https://github.com/staccDOTsol/jovs
Founding editor and publisher: Jarett Dunn (@staccoverflow), Founding Editor-in-Chief & Publisher
Founding date: 2026-12-30
License: CC-BY-4.0 for content, MIT for code
APC: 0 USD
External editorial board: RECRUITING_0_OF_5 (0 of 5 appointed)

This file is the working docket for identifier and index applications. Every field is copy-paste ready except where an application portal requires a personal contact email or a real assigned identifier. Do not invent an ISSN, DOI, or index acceptance. Confirm live fees and form fields at the official portal when filing.

## Live status tracker

| Item | Status | Real state | Blocker / next action |
| --- | --- | --- | --- |
| e-ISSN (global, non-US-first: ISSN Canada / LAC, ISSN UK / British Library, CIEPS Paris, US ISSN Center / LoC) | READY_TO_FILE_US_ISSN_UPLINK | Not filed. No ISSN assigned. | File free application using dossier 1 below. Recommended non-US-first order: ISSN Canada / Library and Archives Canada (about 10 business days), then ISSN UK / British Library (about 2 weeks), then CIEPS Paris for international or no national centre, then US ISSN Center / LoC (ISSN Uplink) as fallback. |
| Crossref Direct Membership and DOI prefix | PENDING_CROSSREF_MEMBERSHIP | Not a member. No prefix assigned. Deposit XML staged with placeholder prefix 10.XXXXX and marked NOT_YET_DEPOSITED. | File membership application using dossier 2; obtain real prefix; then update and upload XML. |
| Zenodo GitHub Integration | PENDING_SIGNIN_GITHUB_TOGGLE | Not enabled. No Zenodo DOI minted. .zenodo.json is committed. | Sign in to Zenodo, toggle staccDOTsol/jovs ON, publish GitHub release v1.0.0. |
| DOAJ Diamond OA | BLOCKED | 10 research articles published. Diamond OA and policies are public. | Blockers: independent external editorial board of at least 5 (currently 0 of 5) and non-endogeny across non-founder authors (currently 0 non-founder authors). |
| Scopus | BLOCKED | Volume 1, Issue 1 only. | Needs at least 1 year of publishing and at least 2 issues. |
| PubMed Central (PMC) | BLOCKED | JATS 1.3 XML generated for all 10 articles. | Needs at least 25 final biomedical articles (currently 0), and 2 years of publisher history (currently 0). ISSN also needed. |

Indexing status values are also tracked in journal.config.json. No record on this page claims an identifier that has not been assigned.

---

## Dossier 1: e-ISSN (global, non-US-first)

Status: READY_TO_FILE_US_ISSN_UPLINK (the existing config key is retained; the filing routes below are global and non-US-first)
Assigned ISSN: none yet (null)

Notes: the ISSN is assigned per medium, so the online version gets its own e-ISSN. Pre-publication ISSNs are rarely assigned to online titles; JOVS is already published online at Volume 1, Issue 1, so file as an existing online serial. Processing times are the published estimates and must be confirmed at the official portal when filing.

### Global non-US-first filing routes (all free)

| Route | Official centre | Cost | Published estimate | When to use |
| --- | --- | ---: | --- | --- |
| ISSN Canada / Library and Archives Canada (LAC) | https://library-archives.canada.ca/ | 0 USD | About 10 business days | First choice for the non-US-first filing order. |
| ISSN UK / British Library | https://www.bl.uk/ | 0 USD | About 2 weeks | Second choice for a UK or international online serial. |
| CIEPS Paris (International Centre for the ISSN) | https://www.issn.org/ | 0 USD | Confirm at portal | For international titles or when no national centre applies. |
| US ISSN Center / Library of Congress (ISSN Uplink) | https://www.loc.gov/issn/ | 0 USD | About 6 weeks or longer for online titles | Fallback route; retains the existing READY_TO_FILE_US_ISSN_UPLINK status key. |

Recommended filing order: ISSN Canada / LAC first (about 10 business days), ISSN UK / British Library second (about 2 weeks), CIEPS Paris for international or no national centre, and US ISSN Center / LoC via ISSN Uplink as fallback. Only one assigned ISSN is ever recorded; do not claim any identifier before assignment.

### Jurisdiction-agnostic legal wrappers

No legal entity has been formed or is claimed. Candidate wrappers under evaluation are a Dutch Stichting (foundation) and a Swiss Verein (association). Delaware AIC is noted strictly as un-enacted draft legislation under Congressional inquiry, NOT live today, and is not an available entity or filing option.

### US ISSN Uplink copy-paste fields (fallback route)

### Copy-paste dossier

- Resource type: Serial / continuing resource, online (electronic) version
- Country of publication: choose the true publisher jurisdiction for the chosen national centre, or file with CIEPS Paris as international / no national centre; do not invent an address or entity
- Title (key title): Journal of Open Verified Science
- Abbreviated title: JOVS
- Former title: none
- Publisher: Jarett Dunn (independent publisher), Founding Editor-in-Chief & Publisher
- Publisher handle: @staccoverflow
- Publisher website: https://staccdotsol.github.io/jovs
- Publisher repository: https://github.com/staccDOTsol/jovs
- Contact name: Jarett Dunn
- Contact email: use the monitored email entered on the ISSN Uplink account (required field; not stored in this public repo)
- URL of online serial: https://staccdotsol.github.io/jovs
- First issue URL: https://staccdotsol.github.io/jovs/
- Medium: Online
- Format: HTML and PDF
- Language: English
- Frequency: Annual, continuous publication
- First issue date: 2026-12-30
- Volume and issue: Volume 1, Issue 1
- Subject: Mathematics; Computer Science; Formal verification
- Access: Open access, no subscription or paywall
- APC: 0 USD
- License: CC-BY-4.0 (content), MIT (code)
- Description: Diamond Open Access journal publishing machine-checked proofs and explicit counterexamples with pinned commits, SHA-256 checksum manifests, JATS 1.3 XML, and a public JSON API. Founding issue Volume 1, Issue 1 published 2026-12-30 with 10 research articles.

### Required fields checklist

- [x] Title and abbreviated title
- [x] Publisher name and editor contact
- [x] Country of publication (true publisher jurisdiction; non-US-first routes listed above)
- [x] Online URL (live)
- [x] Medium (online) and format (HTML, PDF)
- [x] Language (English)
- [x] Frequency (annual, continuous publication)
- [x] First issue date and volume/issue numbering
- [x] Subject classification
- [x] Access and license statement
- [ ] Contact email entered in ISSN Uplink by the publisher (do not publish personal email in this repo)
- [ ] Uplink account created and application submitted
- [ ] ISSN recorded in journal.config.json only after assignment

Filing command checklist: start with ISSN Canada / Library and Archives Canada (https://library-archives.canada.ca/) or ISSN UK / British Library (https://www.bl.uk/) using the same fields; use CIEPS Paris (https://www.issn.org/) if no national centre applies; use US ISSN Uplink (https://www.loc.gov/issn/) only as fallback. Submit one live application at a time, save the request number, and update journal.config.json only when a real certificate arrives.

---

## Dossier 2: Crossref Direct Membership and DOI prefix

Official join page: https://www.crossref.org/membership/
Official fee page: https://www.crossref.org/fees/ (verified 2026-12-30)
Schema version: 5.3.1
Status: PENDING_CROSSREF_MEMBERSHIP
Assigned prefix: none yet (null)
Staged deposit: plumbing/crossref/vol1-issue1-deposit.xml (placeholder batch ID, placeholder prefix 10.XXXXX, marked NOT_YET_DEPOSITED)

### Exact fee schedule from Crossref fee page (USD)

Annual membership fee tiers for organisations registering published content (based on higher of total annual publishing revenue or expenses):

| Total annual publishing revenue or expenses | Annual membership fee |
| --- | ---: |
| Under 1,000 USD | 200 USD |
| 1,000 USD to under 1 million USD | 275 USD |
| 1 million to under 5 million USD | 550 USD |
| 5 million to under 10 million USD | 1,650 USD |
| 10 million to under 25 million USD | 3,900 USD |
| 25 million to under 50 million USD | 8,300 USD |
| 50 million to under 100 million USD | 14,000 USD |
| 100 million to under 200 million USD | 22,000 USD |
| 200 million to under 500 million USD | 33,000 USD |
| Over 500 million USD | 50,000 USD |

Content registration fees:

- Journal article DOI, 2026: 1.00 USD per current record.
- Journal article DOI, from January 1, 2027: 0.95 USD per current record.
- Back-year journal article, 2026: 0.15 USD; from January 1, 2027: 0.00 USD.
- Peer review DOI: 0.25 USD in 2026; 0.20 USD from January 1, 2027.
- Membership fee does not include content registration; content fees are separate.
- Similarity Check is optional and costs 20 percent of the annual membership fee plus per-document charges.

JOVS projected cost at the lowest tier (under 1,000 USD revenue or expenses):

- 2026: 200 USD membership + 10 articles at 1.00 USD = 210 USD.
- From 2027: 200 USD membership + 10 articles at 0.95 USD = 209.50 USD.

### Copy-paste membership application dossier

- Member type: Direct member, publisher (not a sponsor, not a funder)
- Organization name: Journal of Open Verified Science (JOVS)
- Organization type: Independent open access journal publisher
- Country: United States
- Website: https://staccdotsol.github.io/jovs
- Repository: https://github.com/staccDOTsol/jovs
- Founding editor and contact: Jarett Dunn, @staccoverflow
- Publishing revenue or expenses tier (higher of the two): under 1,000 USD, annual fee 200 USD
- Content types to register: journal articles (JATS 1.3 XML metadata)
- Expected annual DOI volume: 10 to 25 articles
- Current issue: Volume 1, Issue 1, published 2026-12-30
- Content license: CC-BY-4.0
- Access model: Diamond Open Access, APC 0 USD
- Peer review model: AI-first cross-family adversarial review with named human Editor-of-Record accountability
- Policies: https://staccdotsol.github.io/jovs/policies/
- Requested DOI prefix: assign a real Crossref prefix on approval (currently null)
- Metadata contact email: use the monitored email supplied in the membership portal (not stored in this public repo)
- Billing contact email: use the monitored billing email supplied in the membership portal
- ISSN: pending e-ISSN assignment (global non-US-first dossier 1); add the assigned e-ISSN before final journal DOI deposit

### How to upload plumbing/crossref/vol1-issue1-deposit.xml

The staged XML is valid Crossref 5.3.1 structure with placeholder prefix 10.XXXXX and batch ID JOVS-NOT_YET_DEPOSITED-VOL1-ISSUE1-20261230. It must not be deposited as-is.

1. Wait for Crossref membership approval. Record the real DOI prefix in journal.config.json as doi_prefix and change doi_prefix_status.
2. Wait for the e-ISSN certificate from the chosen national centre or CIEPS Paris. Record the real ISSN in journal.config.json as issn and change issn_status.
3. Replace 10.XXXXX in plumbing/crossref/vol1-issue1-deposit.xml with the assigned prefix. Replace the batch ID with a unique real batch ID. Add the assigned e-ISSN to journal_metadata. Replace the depositor email with the monitored Crossref account email. Remove the NOT_YET_DEPOSITED comment markers.
4. Validate locally:

```sh
xmllint --noout plumbing/crossref/vol1-issue1-deposit.xml
python3 -c "import xml.etree.ElementTree as ET; ET.parse('plumbing/crossref/vol1-issue1-deposit.xml'); print('XML_OK')"
```

5. Upload through Crossref Metadata Manager (web) or the deposit endpoint with account credentials kept in environment variables, never committed:

```sh
export CROSSREF_LOGIN_ID='your_crossref_login'
export CROSSREF_LOGIN_PASSWD='your_crossref_password'
curl -sS -F 'operation=doMDUpload' \
  -F "login_id=${CROSSREF_LOGIN_ID}" \
  -F "login_passwd=${CROSSREF_LOGIN_PASSWD}" \
  -F 'fname=@plumbing/crossref/vol1-issue1-deposit.xml' \
  https://doi.crossref.org/servlet/deposit
```

6. Inspect the submission response for success or error counts. Confirm each DOI resolves at https://doi.org/<prefix>/jovs.2026.000N.
7. Only after successful registration, add the real DOI values to journal.config.json, article metadata, JATS XML, and the site. Until then, every article page shows DOI PENDING.

---

## Dossier 3: Zenodo GitHub Integration

Official portal: https://zenodo.org/account/settings/github/ (after signing in)
Status: PENDING_SIGNIN_GITHUB_TOGGLE
Release tag: v1.0.0
Minted DOI: none yet (null)

### Copy-paste steps

1. Sign in to Zenodo using the GitHub account that owns staccDOTsol. This is the one manual authentication step.
2. Open Zenodo GitHub settings. Find staccDOTsol/jovs in the repository list. Flip the toggle ON. One toggle enables archiving for every future GitHub release.
3. Confirm .zenodo.json on the default branch contains the v1.0.0 metadata already committed in this repository.
4. Create and publish the GitHub release with tag v1.0.0, title "JOVS v1.0.0: Volume 1, Issue 1", and release notes describing the 10 founding articles, JATS XML, API JSON, zero APC, CC-BY-4.0 content, MIT code, and 0 of 5 external board.
5. Wait for the Zenodo archive job. Copy the permanent Zenodo DOI that Zenodo mints.
6. Add the Zenodo DOI badge to README.md, record the DOI in journal.config.json under indexing.zenodo.doi, change status from PENDING_SIGNIN_GITHUB_TOGGLE to MINTED, and rebuild the site.
7. Never display a Zenodo DOI before Zenodo has actually minted it.

Release checklist:

- [x] .zenodo.json committed
- [x] LICENSE (MIT) and LICENSE-CONTENT (CC-BY-4.0) present
- [x] README.md, docs/, scripts/, worker/, plumbing/ committed
- [ ] Zenodo GitHub toggle enabled
- [ ] GitHub release v1.0.0 published
- [ ] Zenodo DOI minted and recorded

---

## Dossier 4: DOAJ Diamond Open Access

Official portal: https://doaj.org/apply/
Status: BLOCKED
Met: 10 research articles published in Volume 1, Issue 1.

### Criteria already supported

- Diamond Open Access, APC 0 USD, no submission or reading fees, no hidden fees.
- Open license CC-BY-4.0 for content and MIT for code.
- Public peer review policy with AI-first cross-family adversarial review and named human Editor-of-Record accountability.
- Public editorial board policy, ethics and conflict of interest policy, retraction policy, archiving policy.
- Machine-readable JATS 1.3 XML and JSON API for every article.
- Permanent article URLs and pinned artifact commits with SHA-256 manifests.
- 10 research articles published (meets the 10 article threshold stated for this docket).
- Public ISSN field pending: fill in assigned e-ISSN after filing dossier 1 with a national centre or CIEPS Paris.

### Remaining blockers (explicit)

- Independent external editorial board of at least 5 members: CURRENTLY 0 OF 5. No external member has been appointed or named. DOAJ requires a visible, independent editorial board. This is blocking.
- Non-endogeny across non-founder authors: CURRENTLY 0 NON-FOUNDER AUTHORS. All 10 articles are authored by founding editor Jarett Dunn (@staccoverflow). DOAJ assessment of research scope and author diversity is blocked until non-founder authors publish through independent review. This is blocking.
- Additional preparation: publish board member names, affiliations, and conflicts once real appointments exist; add the assigned e-ISSN; keep corrections and retraction process visible.

### Copy-paste application dossier fields

- Journal title: Journal of Open Verified Science
- Abbreviated title: JOVS
- Alternative title: none
- ISSN: pending e-ISSN filing (global non-US-first dossier 1; do not submit application until assigned)
- Publisher: Jarett Dunn, Founding Editor-in-Chief & Publisher
- Country: United States
- Journal URL: https://staccdotsol.github.io/jovs
- License: CC-BY-4.0
- APC / fee: 0 USD APC, no other fees
- Peer review: AI-first cross-family adversarial review with named human Editor-of-Record sign-off; published review transcripts
- Publication frequency: annual, continuous publication
- Language: English
- First published: 2026-12-30
- Number of research articles: 10
- Editorial board: founding editor Jarett Dunn; external board 0 of 5, recruitment open
- Archiving: GitHub repository and GitHub Pages; Zenodo GitHub integration pending
- Plagiarism and ethics: see policies/ethics-coi.md and policies/retraction.md
- Review process: see policies/peer-review.md
- AI disclosure: see policies/ai-authorship-review.md

DOAJ application command checklist: complete the e-ISSN filing (global non-US-first dossier 1) and seat at least 5 real external board members plus non-founder published authors first, then submit at https://doaj.org/apply/ . Do not claim board members who have not accepted.

---

## Dossier 5: Scopus

Official content page: https://www.elsevier.com/products/scopus/content
Status: BLOCKED
Current history: Volume 1, Issue 1 published 2026-12-30. One issue, zero complete years.

### Explicit requirements

- At least 1 year of publishing: not met (0 years at 2026-12-30).
- At least 2 issues: not met (1 issue at 2026-12-30).
- Standard selection expectations: independent editorial board, visible peer review, international diversity, consistent metadata, ISSN, persistent identifiers, clear licensing, cited content.

### Copy-paste dossier fields (prepare now, submit only when eligible)

- Title: Journal of Open Verified Science (JOVS)
- Publisher: Jarett Dunn (independent publisher)
- URL: https://staccdotsol.github.io/jovs
- ISSN: pending e-ISSN filing (global non-US-first dossier 1)
- First issue: Volume 1, Issue 1, 2026-12-30
- Issues published to date: 1
- Planned cadence: annual volume, continuous publication
- Scope: machine-checked proofs, formal verification, explicit counterexamples in mathematics and theoretical computer science
- Peer review: AI-first cross-family adversarial review with named human Editor-of-Record accountability
- Editorial board: founding editor Jarett Dunn; external board 0 of 5, recruitment open
- License: CC-BY-4.0 content, MIT code
- APC: 0 USD
- Archiving: GitHub plus Zenodo integration pending
- Eligibility date: not before 2 issues and at least 1 full year of publishing

---

## Dossier 6: PubMed Central (PMC)

Official PMC overview: https://pmc.ncbi.nlm.nih.gov/about/pubmedcentral/
Status: BLOCKED
Current history: Volume 1, Issue 1 published 2026-12-30. 0 biomedical articles. 0 years publisher history.

### Explicit requirements

- At least 25 final biomedical articles: not met (0 of 25).
- JATS XML: MET for all 10 current articles. Every article has article.xml in JATS 1.3 and passes xml.etree parse validation.
- 2 years of publisher history: not met (0 years at 2026-12-30).
- Assigned e-ISSN: pending global non-US-first filing in dossier 1.
- Peer review and ethics policies: public.
- Biomedical scope: current corpus is mathematical and formal verification, so 0 biomedical articles qualify until biomedical submissions are published.

### Copy-paste dossier fields (prepare now, submit only when eligible)

- Journal title: Journal of Open Verified Science (JOVS)
- Publisher: Jarett Dunn (independent publisher)
- URL: https://staccdotsol.github.io/jovs
- ISSN: pending e-ISSN filing (global non-US-first dossier 1)
- NLM title abbreviation requested: J Open Verif Sci
- First published: 2026-12-30
- Final biomedical articles: 0 (requirement: at least 25)
- JATS XML availability: all articles at https://staccdotsol.github.io/jovs/articles/<id>/article.xml
- Publisher history: 0 years (requirement: 2 years)
- Access model: open access, CC-BY-4.0, APC 0 USD
- Peer review: AI-first cross-family adversarial review with named human Editor-of-Record accountability
- Archiving: GitHub plus Zenodo integration pending
- Eligibility date: not before 25 final biomedical articles, JATS XML for all, assigned ISSN, and 2 years of publisher history

---

## Filing order recommendation

1. e-ISSN (global, non-US-first): free, start now. File ISSN Canada / Library and Archives Canada first (about 10 business days), then ISSN UK / British Library (about 2 weeks), then CIEPS Paris if no national centre applies, with US ISSN Center / LoC as fallback. Needed for Crossref, DOAJ, Scopus, and PMC.
2. Zenodo GitHub toggle and release v1.0.0: fast, free, mints a persistent archive DOI independent of Crossref.
3. Crossref Direct Membership: 200 USD annual fee plus 10.00 USD for 10 article DOIs in 2026; prefix required for journal DOIs.
4. External editorial board recruitment: seat at least 5 real independent members with public affiliations and conflicts. This unblocks DOAJ and strengthens Scopus and PMC.
5. Publish non-founder authors through the public submission and review process. This unblocks DOAJ non-endogeny and Scopus diversity.
6. Scopus after at least 1 year and 2 issues.
7. PMC after at least 25 final biomedical articles, JATS XML, and 2 years of publisher history.
