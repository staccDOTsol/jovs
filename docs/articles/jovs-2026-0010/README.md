> Support independent formalization work (one-time or monthly): https://github.com/sponsors/staccDOTsol

# viterbo-eq-counterexamples-lean

Standalone, zero-import Lean `4.37.1` formalization of exact algebraic, interval-enclosure, Pythagorean rotation, and combinatorial facet certificates from **arXiv:2612.42572v1** (Osayande, Pan, and Riley, *"Explicit polytopal counterexamples to the equality case of Viterbo's conjecture"*, December 26, 2026).

- **Author / Maintainer:** Jarett Dunn (`@staccoverflow`)
- **License:** MIT
- **Dependencies:** None (zero Mathlib, zero `Std`, zero `import` statements, zero `set_option`)
- **Lean Version:** `leanprover/lean4:v4.37.1` (`-DautoImplicit=false`)
- **Hygiene:** zero `sorry`, zero `native_decide`, zero custom axioms; `10/15` theorems use **zero axioms** and `5/15` use only `[propext, Classical.choice, Quot.sound]`.

## Honest Scope

This file certifies the **finite exact integer, interval-enclosure, and combinatorial table claims** from arXiv:2612.42572v1:

- Section 1 (Pythagorean rotations & HKO benchmark):
  - `rot_orthogonal_det`: cleared-denominator orthogonality and unit determinant of `R_{(a,b)} = (1/c) [[b, -a], [a, b]]` whenever `a^2 + b^2 = c^2`.
  - `rot34_orthogonal_det`, `rot228_325_orthogonal_det`: exact checks for `R_{(3,4)}` (`c = 5`) and `R_{(228,325)}` (`c = 397`).
- Section 2 (Exact `Z[sqrt(5), phi]` interval enclosure, `phi = sqrt(10 + 2*sqrt(5))`):
  - `sqrt5_brackets`, `phi_brackets`: `10^{-14}`-precision integer squaring brackets for `sqrt(5)` and `phi`.
  - `hko_sys_gt_one`: `5 * 10^14 < 3 * 10^14 + sL14`, certifying `(3 + sqrt(5))/5 > 1`.
  - `evalScaled_in_interval`: soundness of the integer interval enclosure over `[sL, sH] x [pL, pH]`.
- Section 3 (Appendix A quartic sign-change certificates):
  - `ex1_sign_change`: `p_1(25912000010 / 10^12) > 0` and `p_1(25912000011 / 10^12) < 0` for all `(s, p)` in the certified `10^{-14}` box.
  - `ex5_sign_change`: `p_5(22457992982 / 10^12) > 0` and `p_5(22457992983 / 10^12) < 0` for all `(s, p)` in the certified `10^{-14}` box.
- Section 4 (Tables `tab:normals` and `tab:systolic directions`):
  - `five_example_combinatorial_certificates`: verifies `U_Q subseteq P_normals`, `-U_P subseteq Q_normals`, Example 6 pairwise non-adjacency in cyclic order, and exact Theorem B facet counts for the five encoded examples (Examples 1, 2, 3, 4 and 6: `9-2=7`, `10-2=8`, `12-2=10`, `16-2=14`, `8-3=5`). Example 5 shares the tables of Example 1 (`9-2=7`) and is not separately encoded in Lean.

It does **not** formalize the symplectic geometry, generalized closed characteristics, Zoll characterization, Niven's theorem, or the analytic intermediate value theorem over `Real`.

## Theorems & Axiom Footprints

| Theorem | Axioms |
| --- | --- |
| `ViterboEqCounterexamples.rot34_orthogonal_det` | none (`0` axioms) |
| `ViterboEqCounterexamples.rot228_325_orthogonal_det` | none (`0` axioms) |
| `ViterboEqCounterexamples.sqrt5_brackets` | none (`0` axioms) |
| `ViterboEqCounterexamples.phi_brackets` | none (`0` axioms) |
| `ViterboEqCounterexamples.hko_sys_gt_one` | none (`0` axioms) |
| `ViterboEqCounterexamples.ex1_left_iv_pos` (private) | none (`0` axioms) |
| `ViterboEqCounterexamples.ex1_right_iv_neg` (private) | none (`0` axioms) |
| `ViterboEqCounterexamples.ex5_left_iv_pos` (private) | none (`0` axioms) |
| `ViterboEqCounterexamples.ex5_right_iv_neg` (private) | none (`0` axioms) |
| `ViterboEqCounterexamples.five_example_combinatorial_certificates` | none (`0` axioms) |
| `ViterboEqCounterexamples.rot_orthogonal_det` | `[propext, Classical.choice, Quot.sound]` |
| `ViterboEqCounterexamples.ivTerm_bounds` (private) | `[propext, Classical.choice, Quot.sound]` |
| `ViterboEqCounterexamples.evalScaled_in_interval` | `[propext, Classical.choice, Quot.sound]` |
| `ViterboEqCounterexamples.ex1_sign_change` | `[propext, Classical.choice, Quot.sound]` |
| `ViterboEqCounterexamples.ex5_sign_change` | `[propext, Classical.choice, Quot.sound]` |

## Verification

```sh
elan run leanprover/lean4:v4.37.1 lean -DautoImplicit=false ViterboEqCounterexamples.lean
shasum -a 256 -c SHA256SUMS.txt
```
