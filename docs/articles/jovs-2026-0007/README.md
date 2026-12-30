# christophersen-counterexamples-lean

Standalone, zero-import Lean `4.37.1` formalization of the exact finite combinatorial, Gaussian-binomial, `F_2` binary-matrix rank, and invariant certificates of `arXiv:2612.44121` (Viktor Lopatkin, *"Jets, differential constants and vector fields on fat points: Counterexamples to Christophersen's conjecture"*, December 28, 2026).

- Zero Mathlib, zero `Std`, zero imports (`0` imports total).
- Zero `sorry`, zero `native_decide`, zero `set_option`, zero custom axioms.
- Compiles cleanly with `lean -DautoImplicit=false ChristophersenCounterexamples.lean` (`0` errors, `0` warnings).
- `15/15` theorems depend strictly on `[propext, Classical.choice, Quot.sound]` or fewer (**`13/15` depend on zero axioms**).

## What Is Proved (`ChristophersenCounterexamples.lean`)

| Section | Theorems | Axioms | Summary |
| --- | --- | --- | --- |
| 1. `F_2^7` lattice | `lattice7_exact`, `lattice7_branch_split`, `gauss2_7_symm` | `3` zero-axiom | Exact Gaussian binomial counts `[1, 127, 2667, 11811, 11811, 2667, 127, 1]` totaling `29,212 = 2,540 + 26,672`, and duality symmetry. |
| 2. `A_L` (Thm A row 1) | `AL_gram_multiplicity_sums`, `AL_invariants_exact`, `AL_derivation_layers` | `3` zero-axiom | Gram multiplicities, `H(A_L / t^2)` length `23,622`, `n = 31,752`, `d = 31,750`, `Delta = -1`, `8,002 - 8,001 = 1`, `L_8 = 5,461`. |
| 3. Variants | `variants_invariants_exact` | `1` zero-axiom | Exact invariants for uniform `A_D` (`Delta = -1,366`), varying `A_D` (`Delta = -1`), Gorenstein compression (`Delta = -1`), and `F_2^6` lattice count `2,825`. |
| 4. `M_6(F_2)` & `A_M` | `rankCounts6_exact`, `rankCounts6_sum_eq_pow2_36`, `AM_invariants_exact`, `christophersen_part_i_disproved` | `4` zero-axiom | Exact `M_6(F_2)` rank counts summing to `2^36`, `e = 3,970`, `C(e, 2) = 7,878,465`, `n = 115,532,207,670`, `d = 115,307,016,463`, `Delta = -225,191,206`. |
| 5. Equality & Thm B | `equality_counterexamples_exact`, `equality_one_sum_exact_a`, `delta_shift_surjective_above`, `connected_sum_delta_formula` | `2` zero-axiom, `2` std-3 | Exact `Delta = 0` realizations (`e = 3,972` and `e = 21,590`), exact `a = 225,183,267`, and connected-sum `Delta`-shift algebra. |

## Honest Scope

This file certifies the exact finite `q`-binomial lattice counts (`F_2^7` `29,212` and `F_2^6` `2,825`), exact `M_6(F_2)` binary-matrix rank counts summing to `2^36`, exact invariant identities for all five counterexamples and both equality cases (`Delta = -1, -1366, -225,191,206, 0`), and connected-sum `Delta`-shift arithmetic. The commutative-algebraic derivation and jet-rank proofs themselves remain outside Lean.

## Verification

```sh
lean --version
# Lean (version 4.37.1, ...)

lean -DautoImplicit=false ChristophersenCounterexamples.lean
shasum -a 256 -c SHA256SUMS.txt
```

## Author

Jarett Dunn (`@staccoverflow`). Licensed under the MIT License.
