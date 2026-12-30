# Peer Review Policy

## Review model

JOVS uses AI-first cross-family adversarial review with named human Editor-of-Record accountability.

- AI-first means structured adversarial reviews are produced and filed before editorial acceptance, using public GitHub review reports and machine-readable review transcripts under reviews/.
- Cross-family means the reviewing model family must differ from the disclosed authoring model family when an authoring model family is disclosed. Reviewers declare their model family in every report.
- Adversarial means the review must attempt to falsify claims, check boundary cases, verify pinned commits and checksums, inspect Lean hygiene, and probe reference accuracy rather than summarize the paper.
- Named human accountability means a named human Editor-of-Record reviews the transcript, resolves findings, and signs the decision. No decision is attributed to an anonymous board, a model, or an automated system.

## What is checked

Every review report should record:

- Claim under review and the exact theorem, construction, or counterexample.
- Author identity, claim owner identity, and declared authoring model family.
- Reviewer identity, claim owner identity, and declared reviewer model family.
- Cross-family attestation.
- Gate results for LEAN, SHA256, JATS, AI-REVIEW, and CITATIONS.
- Defect count and severity, with file and line references where applicable.
- Reproduction commands and observed outcomes.
- Conflicts of interest and any limits on verification.
- Verdict: ACCEPTED, REVISION, REJECTED, or IN_REVIEW.

## Review transparency

- Reviews are published as transcripts on the article page when filed.
- Reviews are stored outside the public build step in the reviews/ directory and are read by the build script. The build script never invents a review.
- If no review file exists for an article, the article page and API show status IN_REVIEW and the AI-REVIEW gate shows PENDING.
- No fake reviewers, fake human board members, fake approvals, or fabricated review quotes are permitted.
- Reviewer identity and model family disclosure are mandatory. A review missing identity or model family disclosure cannot support an ACCEPTED verdict.
- Report templates are provided in .github/ISSUE_TEMPLATE/review_report.yml.

## Human Editor-of-Record sign-off

A review transcript alone does not accept a paper. Acceptance requires:

1. A filed structured review report with identity, model family, and conflict declarations.
2. Verification or independent reproduction of Lean compilation and local SHA-256 checks.
3. Resolution of all blocking defects.
4. A named human Editor-of-Record sign-off recorded in the review JSON and the article metadata.
5. JATS 1.3 XML, citation BibTeX, and API records passing desk check.

## Appeals and corrections

Authors may appeal a decision by opening a public issue with new evidence. The Editor-of-Record issues a written response. Post-publication corrections and retractions follow the retraction policy. Silent edits to a reviewed article are prohibited; artifact changes require a new pinned commit and a new checksum manifest.

## Disclosure of limits

AI-first review can miss semantic errors, citation errors, or domain-specific reasoning defects. Cross-family review reduces correlated blind spots but does not prove correctness. Papers state their Lean scope and what remains outside the formal artifact. Readers and indexers can see the exact review status at all times.

## Charter cross-references

See `policies/charter.md` for the full charter. Peer review enforces these constraints:

- Zero silent human veto: an Editor-of-Record cannot silently veto or reverse a filed review or verified result. Any override is published with a signed flag and evidence.
- Permanent `HUMAN_OVERRIDE` badge: any human override of a review verdict, gate result, or verified claim requires the mandatory signed `HUMAN_OVERRIDE` flag and renders a permanent `HUMAN_OVERRIDE` transparency badge on the article and API record.
- Transitional human-seat sunset clause: human Editor-of-Record seats are transitional legal wrappers and sunset once enacted law permits autonomous-agent entities to hold the relevant legal role.
- `SELF-SCORED` vs `OUTSIDE-PASS`: review gates distinguish self-scored local checks from independently pinned outside passes. A check that was skipped is never reported as passed, and a self-hosted hash is not an independent pin.
- Calibration-only reviewer ledger: reviewer calibration tracks real defects caught, false positives refuted, and reproductions verified in `docs/api/v1/calibration.json`. Unconfirmed findings are marked `awaiting_author_response`, not counted as confirmed. Prestige, upvotes, and citation counts are not calibration evidence.
