# Retraction and Correction Policy

## Principles

JOVS follows COPE guidance in spirit and keeps the scholarly record truthful and versioned. The journal issues corrections, expressions of concern, and retractions when the record requires them. The journal does not silently edit a published article to hide an error.

## Notice types

### Correction

Used for non-fraudulent errors that do not invalidate the main claim, such as a typo, a wrong reference detail, a broken artifact link, or a labeling error. The article page shows a correction notice with date and scope, and the artifact is updated through a new pinned commit with a new SHA-256 manifest.

### Expression of concern

Used when a significant claim or artifact is under investigation and readers need a clear warning while the review is pending. The notice states the concern, the investigation owner, and the expected resolution path.

### Retraction

Used when a main claim is wrong, a Lean proof contains a prohibited axiom or sorry, data or evidence is fabricated, plagiarism is substantiated, or the article reports unverifiable results. A retraction notice states:

- Article identifier and title.
- Date and Editor-of-Record name.
- Reason for retraction.
- Which claim, file, or artifact is affected.
- Whether a corrected version may be resubmitted.

## Versioning and permanent record

- Published artifacts are pinned to git commits and SHA-256 digests.
- The original version remains in history and is not deleted.
- A retracted article stays online with a prominent RETRACTED banner and is removed from active accepted counts.
- Metadata feeds and JATS XML mark the retraction status.
- API records expose status and notices.

## Procedure

1. A concern is filed publicly through the issue tracker or by private report if confidentiality is required.
2. The Editor-of-Record records the concern and notifies authors.
3. Authors receive a stated period to respond, normally 30 days for substantive matters.
4. The Editor-of-Record, with external board input when the board is seated, decides on correction, expression of concern, or retraction.
5. The decision and notice are published in the repository and on the article page.
6. The notice is included in the next JATS and API build.

## Appeals

Authors may appeal with new evidence. Appeals are heard by the Editor-of-Record and, once seated, at least one external board member with no conflict. Appeal outcomes are published with the same visibility as the original notice.

## Honest limits

Because JOVS is new and has no external board yet, investigations before the board is seated are handled by the named Editor-of-Record with public documentation. This limitation is disclosed rather than hidden.
