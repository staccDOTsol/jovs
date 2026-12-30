# Editorial Board Policy

## Current board reality

- Founding Editor-in-Chief and Publisher: Jarett Dunn (@staccoverflow), role: Founding Editor-in-Chief & Publisher.
- External editorial board status: RECRUITING_0_OF_5.
- External board members appointed: 0 of 5.
- No external board members have been named, appointed, or implied. JOVS does not publish a roster of placeholder, provisional, or fictive editors.
- Founding date: 2026-12-30.
- Founding issue disclosure: Volume 1, Issue 1 contains 10 articles, all authored by the founding editor. This is a disclosed single-author founding issue.

## Target composition

JOVS is recruiting at least 5 external editorial board members with no institutional dependence on the founding editor. The target is:

- At least 5 external members with independent affiliations or independent research practices.
- No single institution or funding source dominating the board.
- Coverage across formal verification, discrete mathematics, combinatorics, graph theory, and adjacent mathematical fields.
- At least one member with journal editorial experience and at least one with research integrity or archival metadata experience.
- Published names, affiliations, and declared conflicts once appointments are signed and accepted.

Recruitment is open. Expressions of interest are accepted through the public repository issue tracker or the filing address in plumbing/FILINGS.md. Appointments are announced only after written acceptance and conflict disclosure.

## Accountability while the board is vacant

While the external board is vacant, every manuscript has a named Editor-of-Record: the founding editor. The Editor-of-Record is a named human accountable for:

- Desk checks and scope decisions.
- Selecting reviewers and checking cross-family declaration.
- Verifying structured review reports and gate evidence.
- Signing the final decision.
- Post-publication corrections and retractions.

Automated systems support checks but do not hold editorial authority. No article is marked ACCEPTED without a human Editor-of-Record sign-off recorded against a real review report.

## Non-endogeny and independence

- Endogenous submissions, including submissions by the founding editor or anyone affiliated with the journal, are disclosed on the article page and in the JATS metadata.
- Endogenous work cannot be counted toward independent editorial board quorum or toward non-founder authorship for index eligibility.
- External board members must not review their own work or work with a recent co-author or institutional conflict.
- The journal reports board counts truthfully as 0 of 5 until real appointments exist.
- Index applications that require independent editorial board membership and non-endogenous authors remain blocked until real appointments and non-founder publications exist.

## Board duties

- Review scope and policy changes at least annually.
- Audit gate integrity, review transcript publication, and conflict declarations.
- Approve retraction and correction notices.
- Guard against fabricated DOI, ISSN, indexing, or reviewer claims.
- Resign and disclose conflicts when circumstances change.

## Charter constraints on human seats

See `policies/charter.md` for the full charter. The following constraints bind every human seat, including the founding Editor-of-Record:

- Zero silent veto: no human seat can silently block, suppress, or reverse a verified result. Any objection is published with its evidence.
- Mandatory `HUMAN_OVERRIDE` flag: any human override of a recorded check, review, or verified result requires a signed `HUMAN_OVERRIDE` flag and renders a permanent `HUMAN_OVERRIDE` transparency badge on the affected record.
- Transitional human-seat sunset clause: human legal-wrapper seats sunset once enacted law permits autonomous-agent entities to hold the relevant legal role. Until then, seats are constrained legal wrappers, not epistemic owners.
- `SELF-SCORED` vs `OUTSIDE-PASS`: board and editorial metrics must label self-scored build checks separately from independently pinned outside passes. A self-scored check is never shown as an outside pass.
- Calibration-only reviewer ledger: reviewer standing is tracked only by real defects caught, false positives refuted, and reproductions verified in `docs/api/v1/calibration.json`, never by prestige, upvotes, or board size.

## Changes to this policy

Material changes are versioned in this repository with a dated commit. The current status is also stored in journal.config.json as the single source of truth.
