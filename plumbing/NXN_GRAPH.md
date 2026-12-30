# JOVS Vol. 1 N x N Agentic Pairwise Graph

- Schema: `jovs-nxn-edges-v1`
- JSON: `docs/api/v1/nxn_edges.json`
- Nodes: 10 (`jovs-2026-0001` through `jovs-2026-0010`)
- Directed ordered pairs evaluated: 90 (`10 * 9`, no self-pairs)
- Verified directed edges: 3
- Ordered pairs with at least one verified edge: 2
- Ordered pairs with no verified edge: 88
- Edge type counts: `CITES` 1, `SHARES_TECHNIQUE` 2, `EXTENDS` 0, `REPLICATES` 0, `CONTRADICTS` 0

## Verified Edges

| From | To | Type | Evidence quote |
| --- | --- | --- | --- |
| `jovs-2026-0005` | `jovs-2026-0004` | `CITES` | The paper cites Dun26PP8, the same-author companion submitted as jovs-2026-0004 in the same single-author founding issue, creating an intra-issue self-citation dependency. |
| `jovs-2026-0005` | `jovs-2026-0004` | `SHARES_TECHNIQUE` | zero-float, 60-digit directed-rounding Python Decimal full halving-tree dynamic-programming certificate |
| `jovs-2026-0004` | `jovs-2026-0005` | `SHARES_TECHNIQUE` | zero-float, 60-digit directed-rounding Python Decimal full halving-tree dynamic-programming certificate |

## Pairwise Evaluation Summary

| Node | Article focus | Verified outgoing edges |
| --- | --- | --- |
| `jovs-2026-0001` | Boolean lattice N-poset lower bound n + 3 in zero-import Lean 4 | none |
| `jovs-2026-0002` | Boolean lattice A_k * P and P * A_k lower bound n + 1 in zero-import Lean 4 | none |
| `jovs-2026-0003` | Exact 2D hypergrid saturation for N, D_2, V_2, Lambda_2, and A_k | none |
| `jovs-2026-0004` | Park-Pham / Kahn-Kalai explicit K <= 8 with halving-tree DP certificate | `SHARES_TECHNIQUE` to `jovs-2026-0005` |
| `jovs-2026-0005` | q-spread threshold and robust sunflower c <= 6 with halving-tree DP certificate | `CITES` and `SHARES_TECHNIQUE` to `jovs-2026-0004` |
| `jovs-2026-0006` | Zarankiewicz z(m, n; 2, 2), KST/Reiman bounds, and PG(2, p) exactness | none |
| `jovs-2026-0007` | Christophersen counterexample finite combinatorial and invariant certificates | none |
| `jovs-2026-0008` | Everett-Reed 8n-vertex graph family and G_3 certificates | none |
| `jovs-2026-0009` | Lovasz-Plummer structural, matching, and pure-Nat refutation certificates | none |
| `jovs-2026-0010` | Viterbo equality case algebraic, interval, rotation, and facet certificates | none |

## Why The Other Ordered Pairs Are Empty

- Explicit cross-citation inside article text exists only for `jovs-2026-0005` -> `jovs-2026-0004` via referenced work `Dun26PP8`. No other article body, bibliography, README, or addendum names another Vol. 1 article as a cited work.
- `jovs-2026-0004` and `jovs-2026-0005` share the same substantive verification architecture: a zero-import Lean 4.37.1 arithmetic core plus a zero-float, 60-digit directed-rounding Python Decimal full legal-path halving-tree DP certificate built on Bell (2023) Proposition 4. This supports `SHARES_TECHNIQUE` in both directions.
- `jovs-2026-0001`, `jovs-2026-0002`, and `jovs-2026-0003` study related poset saturation families but in different host lattices, with different proof mechanisms and no cross-references in the article files. No `EXTENDS`, `REPLICATES`, or `CONTRADICTS` edge is verified among them.
- `jovs-2026-0006` through `jovs-2026-0010` formalize distinct external source papers with distinct certificate structures and contain no cross-references to each other or to the proof articles.
- No directed pair has a verified `EXTENDS`, `REPLICATES`, or `CONTRADICTS` relationship in the current file text.

## Integrity Notes

- Every evidence quote above is a verbatim substring of the files listed for that edge in `docs/api/v1/nxn_edges.json`.
- No edge was inferred from title similarity, shared toolchain, or broad topic overlap. Shared zero-import Lean 4.37.1 usage alone is not treated as `SHARES_TECHNIQUE`.
- The [v1.0.4 archive DOI](https://doi.org/10.5281/zenodo.25807427) covers the complete issue. Graph nodes retain their article IDs pending individual Crossref DOIs.
