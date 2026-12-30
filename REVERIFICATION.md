# JOVS Vol. 1 Issue 1 v1.0.2 Reverification Ledger

This is an append-only public record added for v1.0.2. Original files under `reviews/` are never modified.

- **Reviews reverified:** 10
- **Defects reconciled:** 45
- **Per-article addenda:** 10
- **Original review records mutated:** false
- **Machine-readable ledger:** `reverification/vol1-issue1.json`
- **Published API:** `docs/api/v1/reverification.json`
- **Published page:** `docs/reverification/index.html`

## Status summary

| Reverification status | Defects |
| --- | ---: |
| FIXED_VERIFIED | 3 |
| RECONCILED_IN_ADDENDUM | 40 |
| VERIFIED_PRESENT | 2 |

## Per-article reconciliation

| Article | Original verdict | Defects | Addendum |
| --- | --- | ---: | --- |
| jovs-2026-0001 | MINOR_REVISION | 3 | `docs/articles/jovs-2026-0001/ADDENDUM.md` |
| jovs-2026-0002 | MINOR_REVISION | 4 | `docs/articles/jovs-2026-0002/ADDENDUM.md` |
| jovs-2026-0003 | MINOR_REVISION | 3 | `docs/articles/jovs-2026-0003/ADDENDUM.md` |
| jovs-2026-0004 | ACCEPT_WITH_NOTES | 6 | `docs/articles/jovs-2026-0004/ADDENDUM.md` |
| jovs-2026-0005 | MINOR_REVISION | 5 | `docs/articles/jovs-2026-0005/ADDENDUM.md` |
| jovs-2026-0006 | MINOR_REVISION | 4 | `docs/articles/jovs-2026-0006/ADDENDUM.md` |
| jovs-2026-0007 | ACCEPT_WITH_NOTES | 4 | `docs/articles/jovs-2026-0007/ADDENDUM.md` |
| jovs-2026-0008 | MINOR_REVISION | 6 | `docs/articles/jovs-2026-0008/ADDENDUM.md` |
| jovs-2026-0009 | MINOR_REVISION | 5 | `docs/articles/jovs-2026-0009/ADDENDUM.md` |
| jovs-2026-0010 | MINOR_REVISION | 5 | `docs/articles/jovs-2026-0010/ADDENDUM.md` |

## Verification notes

- `jovs-2026-0008`: stale edge-count docstring corrected to 240 degree sum and 120 edges, verified with local Lean 4.37.1.
- `jovs-2026-0009`: unused binder `hr` renamed to `_hr`, verified with local Lean 4.37.1 with 0 errors and 0 warnings.
- `jovs-2026-0010`: `all6_combinatorial_certificates` renamed to `five_example_combinatorial_certificates`, verified with local Lean 4.37.1.
- Every defect record carries a `review_node_id` that points to a real `review` node in `docs/tree.json`.
- Original review JSON records were not edited. Their verdicts and counts remain as filed.
