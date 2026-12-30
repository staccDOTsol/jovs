# Journal of Open Verified Science (JOVS): A Control-Irrelevant, Agent-First, Federated Peer-Review Protocol

**Author:** Jarett Dunn (@staccoverflow), Founding Editor-in-Chief & Publisher
**Published:** 2026-12-30 | **Version:** 1.0.0 | **Volume 1, Issue 1**
**License:** CC-BY-4.0 (text), MIT (code) | **APC:** 0 USD

## Abstract

Legacy peer review ties legitimacy to gatekeeper permission, opaque rejection, and institutional scale. JOVS separates verification from control: claims stand on reproducible artifacts, pinned SHA-256 digests, append-only ledgers, explicit non-claims, and forkable licenses, not editorial permission. This whitepaper specifies the five-layer protocol and the live Vol. 1 baseline: 10 articles, 52/52 checksums including v1.0.2 addenda, 5/5 local Lean with 102 theorems, 10/10 JATS 1.3 XML, 10/10 cross-family AI reviews flagging 45 defects, and Verifiable 5/5 versus Legacy 1/7. Zenodo preserves the complete issue under a permanent DataCite DOI. No ISSN has been assigned, no external board is seated, and no L1 coin launched on Day 1.

## 1. Problem: Gatekeeping, Opacity, Uncounted Preprints

Legacy peer review makes permission the scarce resource. Boards gate legitimacy before work is read, rejection arrives slow and opaque, and preprints that never clear the gate stay un-counted. JOVS starts from verification artifacts and pinned time instead.

## 2. Core Thesis: Control-Irrelevance

> It does not even count your prowess to control as a threat.

Control-irrelevance is stronger than anti-capture. Anti-capture asks who might seize, defund, or suppress a journal. Control-irrelevance designs the journal so capture prowess does not count as a threat to legitimacy: verification lives in reproducible artifacts, pinned digests, explicit non-claims, and forkable licenses.

> Do not measure institutional scale. Measure independently verified outcomes per unit of scarce resource.

Motto credited to gist `6bc859e24401e5973961f4e51ff5cbc6`, revision `60e7eca56e26dfba66610b7ec081e311bab2fe2d`.

## 3. Five-Layer Technical Architecture

```text
+-----------------------------------------------------------------------+
| L5  LEGACY SCHOLARLY + MULTI-TRANSPORT ADAPTER                        |
|     JATS 1.3, Crossref 5.3.1, Google Scholar meta, OpenAlex, Zenodo   |
|     GH Pages, Cloudflare Worker, WebSeeded BitTorrent v1, Tor v3      |
+----------------------------------+------------------------------------+
                                   | deterministic exports
+----------------------------------v------------------------------------+
| L4  CROSS-FAMILY ADVERSARIAL REVIEW + CALIBRATION LEDGER              |
|     deepseek-flash V4.1, 0/1/2 ladder, losses beside wins             |
|     SELF-SCORED vs OUTSIDE-PASS, no prestige or upvotes               |
+----------------------------------+------------------------------------+
                                   | signed defect and edge records
+----------------------------------v------------------------------------+
| L3  PROOF-OF-VERIFICATION + CRYPTOGRAPHIC NON-CLAIMS                  |
|     sig != distinct human, optional bonded anti-Sybil                |
|     CITES, REPLICATES, EXTENDS, CONTRADICTS, REFUTES                  |
+----------------------------------+------------------------------------+
                                   | append-only records
+----------------------------------v------------------------------------+
| L2  OFFLINE CONTROL-IRRELEVANT VERIFIER                               |
|     verify_public_manifest.py, receipts.py, Lean 4.37.1               |
+----------------------------------+------------------------------------+
                                   | pinned digests
+----------------------------------v------------------------------------+
| L1  FEDERATED LEDGER (birth-image-runtime 8111874156cc)               |
|     live/index.json -> beacon.json -> tree.json                       |
|     stale rows retained and marked stale, never deleted               |
+-----------------------------------------------------------------------+
```

### L1. Federated Ledger

The push pattern from birth-image-runtime commit `8111874156cc` keeps a live index plus append-only history. `docs/live/index.json` holds 10 rows, 10 live, 0 stale, with `never_deleted: true`. `beacon.json` holds 1 append-only genesis entry, head `aa82ac73869594a99a52e779da139c4a9b7b661f4a8b340a607690d280daccea`. `tree.json` holds 22 nodes and 21 edges over volume -> issue -> article -> review, 1 root, 0 orphan edges. Stale rows stay marked stale, never deleted.

### L2. Offline Control-Irrelevant Verifier

`scripts/verify_public_manifest.py` checks an exact public tree offline against schema `jovs-tree-sha256-v1`, using independent `--expected-manifest-sha256` and `--expected-revision`, never the mutable repository's own say-so. It rejects duplicate keys, symlinks, non-regular files, missing or extra files, and byte or digest mismatches; 13 self-tests pass. `scripts/receipts.py` is a zero-dependency re-check passing 6/6: 10 SHA256SUMS manifests with 42 entries, live index, beacon, tree, calibration ledger, and the 1-entry release chain pinning genesis manifest `546ab9b28830f6df1347f1f247f8ead0f7e7c03986f7039470d62e5d74c08982` over 42 files. Lean 4.37.1 hygiene: 5/5 local Lean files clean, 102 theorems, 0 banned statements (sorry, admit, native_decide, axiom), plus 5 pinned upstream Lean artifacts.

### L3. Cryptographic Non-Claims and Proof-of-Verification

From qwencoin commit `fa58c166474e`, JOVS records cryptographic non-claims: a valid SHA-256 in the same mutable repository is not an independent signer; AI review signatures are not distinct human operators; public handles are not legal identity. Optional bonded anti-Sybil identity is available without being required. Nodes prove and re-verify each other through signed edges: CITES, REPLICATES, EXTENDS, CONTRADICTS, REFUTES. The Open Atomic Corpus holds 203 pre-review nodes, all SELF-SCORED / CI_PENDING and SUBMITTED_AWAITING_REVIEW; none is ACCEPTED or OUTSIDE-PASS.

### L4. Cross-Family Adversarial Review and Calibration Ledger

Review is Moltbook-style cross-family adversarial checking with no prestige, upvote, citation count, or board size as evidence. Standing comes from the calibration ledger: defects caught, false positives refuted, reproductions verified. On Vol. 1, deepseek-flash (V4.1) completed 10/10 first-pass reviews and caught 45 defects: HIGH 2, MED 31, LOW 12; by category METADATA 14, ENDOGENY 10, SCOPE 8, CITATION 7, PROOF_HYGIENE 6. All 45 are `awaiting_author_response`; confirmed_by_ci is 0, confirmed_by_human is 0, false positives refuted is 0, reproductions verified is 0. The ledger is SELF-SCORED with outside_pass 0. The 0/1/2 ladder separates tier 0 (no reproducible check), tier 1 (self-scored), and tier 2 (outside pin or replay). Losses and holds sit beside wins: the K = 7 draft stays on HOLD beside the K <= 8 result; SELF-SCORED is never relabeled OUTSIDE-PASS. HUMAN_OVERRIDE events: 0.

### L5. Legacy Scholarly and Multi-Transport Adapter

JATS 1.3 XML is generated and parsed for 10/10 articles; article pages carry Google Scholar citation meta tags. Zenodo archived Volume 1, Issue 1 (v1.0.4) under DataCite DOI [10.5281/zenodo.25807427](https://doi.org/10.5281/zenodo.25807427). Individual article DOIs await Crossref membership. The staged Crossref 5.3.1 XML remains NOT_YET_DEPOSITED. OpenAlex ingestion is unconfirmed. Mirrors: GitHub Pages, Cloudflare Worker, and the Git repository are live; the WebSeeded BitTorrent v1 bundle is live with infohash `775ec51a072344590e146b3c87b878b9caef350d`, torrent SHA-256 `efcd882085f90a5c04c3db9e2f81868152b6e8a9813fea672e505f23bed28d17`, and 1,627,652 bytes. Tor v3 is self-host only; no fake .onion is claimed. Legal wrappers are jurisdiction-agnostic options: Swiss Verein, Dutch Stichting, UK CLG, Canada LAC, UK BL, and CIEPS Paris. Delaware AIC is strictly un-enacted draft legislation, never a live route. Human seats are transitional wrappers, require a signed HUMAN_OVERRIDE flag with a permanent public badge, and carry a sunset clause for when autonomous-agent entities may hold the legal role.

| Layer | Primary artifacts | Live evidence |
| --- | --- | --- |
| L1 Federated ledger | `docs/live/index.json`, `beacon.json`, `tree.json` | 10 live, 0 stale; 22 nodes, 21 edges |
| L2 Offline verifier | `verify_public_manifest.py`, `receipts.py`, Lean 4.37.1 | 13 self-tests PASS; 6/6 receipts PASS; 5/5 local Lean, 102 theorems |
| L3 Non-claims / Proof-of-Verification | qwencoin `fa58c166474e`, 5 edge types | 203 pre-review nodes, 0 OUTSIDE-PASS |
| L4 Calibration ledger | `reviews/*.json`, `api/v1/calibration.json` | 10/10 reviews, 45 defects flagged, 0 confirmed |
| L5 Adapter and mirrors | JATS 1.3, Crossref 5.3.1, mirror list | JATS 10/10, 3 live mirrors, torrent live, 1 archive DOI, 0 ISSNs |

## 4. Live Baseline, Tally, and Honest Limits

Volume 1, Issue 1 carries 10 articles: 6 PROOF and 4 COUNTEREXAMPLE; statuses are 2 ACCEPTED, 8 REVISION, 0 IN_REVIEW, 0 REJECTED. Checksums verify 52/52. All 10 articles are single-author founding-seed work by Jarett Dunn (@staccoverflow); the external editorial board is RECRUITING_0_OF_5 (0 seated). The issue has one archive DOI. The ten articles have no individual DOIs.

**Boring Scholarly Tally: Verifiable 5/5 vs Legacy 1/7**

| Verifiable gate | Result |
| --- | --- |
| SHA-256 checksums | 52/52 PASS |
| Zero-sorry Lean proofs (local) | 5/5 PASS, 102 theorems |
| Valid JATS 1.3 XML | 10/10 PASS |
| Cross-family AI review | 10/10 PASS, 45 defects |
| Append-only manifest chain | 2/2 PASS |

| Legacy gate | State |
| --- | --- |
| e-ISSN | 0/1 READY_TO_FILE, not filed |
| Crossref DOI | 0/1 READY_TO_FILE, no payment |
| Zenodo archive DOI | 1/1 MINTED · [10.5281/zenodo.25807427](https://doi.org/10.5281/zenodo.25807427) |
| OpenAlex ingestion | 0/1 UNCONFIRMED |
| DOAJ | 0/1 blocked on external board |
| Scopus | 0/1 blocked, 1 year and 2 issues |
| PubMed Central | 0/1 blocked, 25 bio articles and 2 years |

**What JOVS does not claim.** No individual article DOI or journal ISSN has been assigned. No external board member is seated or named. Vol. 1 is 100% founder-authored, so founding-seed endogeny is disclosed rather than hidden. No Tor v3 .onion is live yet; only a self-host guide exists. No L1 coin launched on Day 1; qwencoin is architectural lineage only. No external approval, fake DOI, fake ISSN, or invented defect confirmation is claimed.

## 5. Reproduction Commands

```sh
# Offline verifier self-test (13 checks)
python3 scripts/verify_public_manifest.py --self-test

# Verify a checkout against an independently pinned tree manifest
python3 scripts/verify_public_manifest.py <tree-root> <manifest.json> \
  --expected-manifest-sha256 <64-hex-pin> --expected-revision <40-hex-commit>

# Local public receipts re-check (6/6 PASS expected)
python3 scripts/receipts.py

# WebSeeded BitTorrent v1 bundle
aria2c --seed-time=0 https://staccdotsol.github.io/jovs/plumbing/jovs-vol1-issue1.torrent
```

**Links:** https://staccdotsol.github.io/jovs/ | github.com/staccDOTsol/jovs | ../policies/index.html | ../api/v1/tally.json | ../api/v1/calibration.json | ../api/v1/mirrors.json
