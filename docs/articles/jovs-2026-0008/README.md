# everett-reed-counterexample-lean

Standalone, zero-import Lean `4.37.1` formalization of the `8n`-vertex graph family `G_n` (`n >= 3`) and exact `24`-vertex `G_3` nonedge odd-path certificate from `arXiv:2612.39609` (Hidefumi Ohsugi and Akiyoshi Tsuchiya, *"Minimal counterexamples to the Everett-Reed and Hougardy conjectures"*, December 23, 2026).

- Zero Mathlib, zero `Std`, zero imports (`0` imports total).
- Zero `sorry`, zero `native_decide`, zero `set_option`, zero custom axioms.
- Compiles cleanly with `lean -DautoImplicit=false EverettReedCounterexample.lean` (`0` errors, `0` warnings).
- All `16/16` theorems depend strictly on `[propext, Classical.choice, Quot.sound]` or fewer (`g3_order_24` depends on **zero axioms**).

## What Is Proved (`EverettReedCounterexample.lean`)

| Theorem | Axioms | Statement |
| --- | --- | --- |
| `gnAdj_symm`, `gnAdj_loopless` | `[propext, Classical.choice, Quot.sound]` | `G_n` is a simple undirected graph on `8n` vertices for all `n`. |
| `mod_add_eq_iff`, `mod_succ_add_eq_iff`, `gnAdj_rot_aut` | `[propext, Classical.choice, Quot.sound]` | Cyclic block rotation `i -> (i + k) mod n` is an automorphism of `G_n`. |
| `nextIdx_ne`, `prevIdx_ne`, `next_of_prev`, `prev_ne_next`, `exists_third_idx` | `[propext, Classical.choice, Quot.sound]` | Cyclic index helpers for `n >= 3`. |
| `hasOddIndPath_symm` | `[propext, Classical.choice, Quot.sound]` | Symmetry of having an induced path of length `3` or `5`. |
| `gn_has_induced_claw` | `[propext, Classical.choice, Quot.sound]` | `{c_0, w_0, p_1, q_1}` induces a claw `K_{1,3}` in `G_n` for all `n >= 3`. |
| `g3_order_24` | **0 axioms** | `G_3` has exactly `24` vertices. |
| `g3_twoEdges_exact` | `[propext, Classical.choice, Quot.sound]` | `G_3` has `degreeSum 3 = 240` (`120` edges). |
| `isIndP4_of_check` | `[propext, Classical.choice, Quot.sound]` | Soundness bridge from `checkIndP4 = true` to `exists a b, isIndP4 n x a b y`. |
| `g3_all_nonedges_have_odd_path_b0` | `[propext, Classical.choice, Quot.sound]` | Exhaustive check over all `8 x 24 = 192` pairs `(x in B_0, y in G_3)`: every nonedge has an induced path of length `3` or `5` (so `G_3` has no even pair by `gnAdj_rot_aut`). |

## Honest Scope & Docstring Notes

- Proving `G_n in A` (no odd hole, no antihole of length `>= 5`, no odd prism) and perfect contractility of every proper induced subgraph remain outside Lean.
- Non-blocking docstring notes in the audited file (kept byte-for-byte): (1) the comment above `g3_twoEdges_exact` states `300 / 150` while the proved theorem is exact `degreeSum 3 = 240` (`120` edges); (2) the comment above `gn_has_induced_claw` retains derivation notes; (3) `checkIndP6` is checked by inspection against `isIndP6` without a separate `isIndP6_of_check` lemma.

## Verification

```sh
lean --version
# Lean (version 4.37.1, ...)

lean -DautoImplicit=false EverettReedCounterexample.lean
shasum -a 256 -c SHA256SUMS.txt
```

## Author

Jarett Dunn (`@staccoverflow`). Licensed under the MIT License.
