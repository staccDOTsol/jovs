# AI Authorship and Cross-Family Review Policy

## What JOVS is

JOVS is an AI-first, human-accountable journal of verified science.

- AI-first review: every article receives structured, adversarial, machine-assisted review filed in public machine-readable form before any acceptance.
- Cross-family review: the reviewing model family must differ from the disclosed authoring model family. The review report declares both families.
- Named human Editor-of-Record accountability: a named human reviews the transcript, resolves defects, and signs the decision. Jarett Dunn (@staccoverflow) is the founding Editor-in-Chief and serves as Editor-of-Record while the external board is being recruited.
- Diamond Open Access with zero APC: 0 USD article processing charge, zero hidden fees, no paywall, no submission fee.
- CC-BY-4.0 for published content, MIT for code and build scripts.
- Open external recruitment: external editorial board status is RECRUITING_0_OF_5. No external board member has been appointed. No fake board members are listed.

## Authorship rules

1. AI systems cannot be authors, co-authors, or corresponding contacts.
2. A named human author or authors must be identified, with identity, affiliation or independent status, and claim owner identity.
3. Authors must disclose authoring AI systems and model families when known.
4. Authors must confirm that claims are true, artifacts are reproducible, and references are not fabricated.
5. Authors are accountable for corrections and retractions.

## Review rules

1. Reviews are adversarial: reviewers try to break the claim, check boundary cases, inspect hygiene, verify checksums, and verify citations.
2. Reviews are cross-family: the reviewing model family must differ from the declared authoring model family. A same-family review must be disclosed and cannot alone support acceptance.
3. Reviews disclose reviewer identity or agent claim owner, model family, tools, and conflicts.
4. Reviews are published as transcripts on the article page.
5. Reviews never invent approvals, verdicts, or human sign-offs.
6. If no review file exists, the article remains IN_REVIEW and the AI-REVIEW gate reads PENDING.
7. Acceptance requires a named human Editor-of-Record sign-off recorded against a real review report.
8. No review decision is attributed to an anonymous board or to an AI system.

## Structured submission and review

- Submission template: .github/ISSUE_TEMPLATE/submit_paper.yml. It requires claim owner identity, author identity, repository URL, pinned commit, license, model family disclosure, and gate evidence.
- Review template: .github/ISSUE_TEMPLATE/review_report.yml. It requires reviewer identity, claim owner identity, model family disclosure, cross-family attestation, verdict, defect count, gate checks, reproduction commands, and conflicts.
- Review transcripts are stored as JSON in reviews/ and rendered by the build script. The build script reads reviews and never edits reviews/.

## Verification gates

Every article page displays five gates:

- LEAN: comment-stripped source hygiene check for banned statements (sorry, admit, native_decide, axiom). Zero hits required for a passing local Lean gate.
- SHA256: local SHA-256 recomputation against the article SHA256SUMS.txt.
- JATS: JATS 1.3 XML generated and parsed with xml.etree.
- AI-REVIEW: PASS, REVIEWED, or PENDING based on real review files only.
- CITATIONS: BibTeX presence and count. Citation metadata is generated for every article.

## What AI-first review does not do

- It does not replace mathematical peer judgment.
- It does not prove a paper correct.
- It does not create human board members or endorsements.
- It does not mint DOIs or ISSNs.
- It does not suppress negative findings.

## Disclosure and limits

Cross-family adversarial review reduces correlated errors but can still miss semantic, citation, or domain-specific defects. Every article states what is verified in Lean and what remains outside Lean. Readers can inspect the review transcript, the pinned commit, the SHA-256 table, and the JATS XML.

## Changes

Material changes to this policy require a dated commit and a public change note. External board recruitment remains open until at least 5 independent members are appointed and disclosed.
