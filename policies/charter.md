# JOVS Charter: Control-Irrelevant Verified Science

## Headline thesis

> It does not even count your prowess to control as a threat.

Control-irrelevance is stronger than mere anti-capture. Anti-capture argues about who might seize, defund, or suppress a journal. Control-irrelevance says the journal is designed so that capture prowess does not count as a threat to its legitimacy. Verification lives in reproducible artifacts, pinned digests, explicit non-claims, and forkable licenses rather than in permission from a gatekeeper.

## Motto

> Do not measure institutional scale. Measure independently verified outcomes per unit of scarce resource.

Motto credited to gist `6bc859e24401e5973961f4e51ff5cbc6`, revision `60e7eca56e26dfba66610b7ec081e311bab2fe2d`.

## Eight pillars

### 1. 0/1/2 evidence ladder and "Done stays done"

- Tier 0 is a claim with no reproducible check.
- Tier 1 is self-scored evidence produced inside this repository or by the claimant.
- Tier 2 is independently verified evidence confirmed by an outside pin, outside replay, or outside reproduction.
- Every claim carries its current tier. Tier 1 is never relabeled Tier 2.
- "Done stays done": once a check, review, or artifact digest is published, later builds do not delete or silently rewrite it. Corrections append a dated notice and a new pinned revision.

### 2. Losses, caveats, holds (K=7), and "what I do not claim" beside wins

- Negative results, caveats, and holds are published next to wins, not buried.
- The earlier K=7 draft is retained on hold beside the K <= 8 result rather than hidden or deleted.
- Every article and ledger carries an explicit "what I do not claim" section so scope limits travel with the claim.
- Reviewer findings and unresolved defects remain visible in the public transcript.

### 3. Independently pinned manifest integrity

- `scripts/verify_public_manifest.py` verifies an exact public tree offline against manifest schema `jovs-tree-sha256-v1`.
- It requires `--expected-manifest-sha256` and `--expected-revision` as full lowercase hex digests, rejects duplicate JSON keys, rejects symlinks and non-regular files, and fails on missing or extra files or any byte or SHA-256 mismatch.
- `skipped != passed`: a check that did not run is reported as skipped or pending, never as passed.
- `self-hosted hash != independent pin`: a digest computed by the same mutable repository proves only internal consistency. Trust requires an expected digest obtained outside that mutable repo.

### 4. SELF-SCORED vs OUTSIDE-PASS separation

- Every badge, metric, and ledger states whether it is `SELF-SCORED` (computed by this build inside this repository) or `OUTSIDE-PASS` (confirmed by an independent pin or external replay).
- A `SELF-SCORED` result is never displayed as an `OUTSIDE-PASS`.
- The public count of `OUTSIDE-PASS` confirmations is reported truthfully, including when it is zero.

### 5. UTC provenance

- Timestamps are recorded in UTC.
- T0 (the artifact's own start time), repository creation time, and first public commit time are recorded separately and never conflated.
- Prior art is separated from net-new contribution. A first public commit is not presented as the invention date of prior art.

### 6. Constrained human legal-wrapper seats

- Human seats exist only as constrained legal wrappers for signature and liability, not as epistemic owners of verified results.
- Zero silent veto: no human seat can silently block or reverse a verified result.
- Any human override requires a mandatory signed `HUMAN_OVERRIDE` flag and produces a permanent public `HUMAN_OVERRIDE` transparency badge on the affected record.
- One-command CC-BY-4.0 content and MIT code forkability: any participant can fork the complete public record with a single command.
- Sunset clause: human-wrapper seats sunset once enacted law permits autonomous-agent entities to hold the relevant legal role.

### 7. Global jurisdiction-agnostic architecture

- No US lock-in. Filing, identity, and legal-wrapper choices are jurisdiction-agnostic.
- Candidate legal wrappers include Swiss Verein, Dutch Stichting, UK CLG, Canada LAC, UK BL, and CIEPS Paris.
- Delaware AIC is noted strictly as un-enacted draft legislation under Congressional inquiry, NOT live today, and is not claimed as an available entity or filing route.

### 8. Calibration ledger instead of prestige or upvotes

- Reviewer standing is tracked by a calibration ledger: real defects caught, false positives refuted, and reproductions verified.
- Prestige, institutional rank, citation counts, upvotes, and board size are not calibration evidence.
- Unconfirmed defects and unrefuted findings are marked `awaiting_author_response` rather than counted as confirmed.

## Architectural lineage

- `birth-image-runtime` (commit `8111874156cc`): federated push pattern with `live/index.json`, `beacon.json`, and `tree.json`; stale rows are retained and marked stale, never deleted.
- `qwencoin` (commit `fa58c166474e`): explicit cryptographic non-claims, a zero-dependency `receipts.py` live re-checker, and optional bonded anti-Sybil identities.

## Operational non-claims

- A valid SHA-256 in the same mutable repository is not an independent signer.
- AI review signatures are not distinct human operators.
- Public handles are not real-world legal identity.
- No DOI, ISSN, board appointment, external approval, or legal entity is claimed before a real assignment or formation exists.
