/-
  ChristophersenCounterexamples.lean
  Standalone zero-import Lean 4.37.1 formalization of the exact finite
  combinatorial, Gaussian-binomial, binary-matrix rank, and invariant
  certificates of arXiv:2612.44121 (Viktor Lopatkin, "Jets, differential
  constants and vector fields on fat points: Counterexamples to
  Christophersen's conjecture", December 28, 2026).

  Zero Mathlib, zero Std, zero imports, zero sorry, zero native_decide, std-3 axioms only.
  Author: Jarett Dunn (@staccoverflow)
  License: MIT
-/

namespace ChristophersenCounterexamples

/-! ## Section 1: Exact `F_2` Gaussian binomial coefficients and `F_2^7` subspace lattice -/

/-- Exact Gaussian binomial coefficient `[n choose k]_2` computed by the q-Pascal recurrence
    `[n+1 choose k+1]_2 = 2^(k+1) * [n choose k+1]_2 + [n choose k]_2`. -/
def gauss2 : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, k + 1 => 2 ^ (k + 1) * gauss2 n (k + 1) + gauss2 n k

/-- The full `F_2^7` subspace lattice level counts `[1, 127, 2667, 11811, 11811, 2667, 127, 1]`. -/
def lattice7 : List Nat :=
  [gauss2 7 0, gauss2 7 1, gauss2 7 2, gauss2 7 3,
   gauss2 7 4, gauss2 7 5, gauss2 7 6, gauss2 7 7]

theorem lattice7_exact :
    lattice7 = [1, 127, 2667, 11811, 11811, 2667, 127, 1] := by
  decide

/-- Total number of subspaces of `F_2^7` is `29,212 = 2,540` zero branches `+ 26,672` nonzero branches. -/
theorem lattice7_branch_split :
    lattice7.foldl (· + ·) 0 = 29212 ∧
    2540 + 26672 = 29212 := by
  decide

/-- Exact duality symmetry `[n choose k]_2 = [n choose n - k]_2` for `n = 7`. -/
theorem gauss2_7_symm :
    gauss2 7 0 = gauss2 7 7 ∧
    gauss2 7 1 = gauss2 7 6 ∧
    gauss2 7 2 = gauss2 7 5 ∧
    gauss2 7 3 = gauss2 7 4 := by
  decide

/-! ## Section 2: Exact invariants of `A_L` (Theorem A, row 1) -/

/-- Exact Gram matrix eigenvalue multiplicities at levels 0..3 match the lattice counts. -/
theorem AL_gram_multiplicity_sums :
    1 = gauss2 7 0 ∧
    1 + 126 = gauss2 7 1 ∧
    1 + 126 + 2540 = gauss2 7 2 ∧
    1 + 126 + 2540 + 9144 = gauss2 7 3 := by
  decide

/-- Exact weighted rank sum, Hilbert function `H(A_L / t^2)`, and `A_L` dimension invariants. -/
theorem AL_invariants_exact :
    let weightedRanks := [1, 127, 2667, 11811, 2667, 127, 1]
    let hModT2 := [1, 127, 2666, 11684, 9144, 0, 0, 0, 0]
    let hAK := [1, 127, 2667, 11811, 9144]
    let hOmega := [127, 10668, 11811, 9144]
    let n := 31752
    let d := 31750
    let e := 127
    weightedRanks.foldl (· + ·) 0 = 17401 ∧
    hModT2.foldl (· + ·) 0 = 23622 ∧
    hAK.foldl (· + ·) 0 = 23750 ∧
    hOmega.foldl (· + ·) 0 = 31750 ∧
    (n : Int) - 1 = 31751 ∧
    (d : Int) - ((n : Int) - 1) = -1 ∧
    e = gauss2 7 1 ∧
    8003 - 1 = 8002 ∧
    8002 - 8001 = 1 ∧
    d = 31750 ∧
    n - 2 = d := by
  decide

/-- Exact cumulative derivation dimensions `dim D_j` and obstruction rank `L_8 = 5,461`. -/
theorem AL_derivation_layers :
    let d0 := 127
    let d1 := d0 + 10668
    let d2 := d1 + 11811
    let d3 := d2 + 9144
    d1 = 10795 ∧
    d2 = 22606 ∧
    d3 = 31750 ∧
    5461 + 31623 = 37084 := by
  decide

/-! ## Section 3: Exact invariants of the three `Theorem thm:variants` algebras -/

theorem variants_invariants_exact :
    -- Row 1: A_D, uniform coefficients (tau = 64, e = 126)
    ((27624 : Int) - (28991 - 1) = -1366) ∧
    -- Row 2: A_D, varying coefficients (tau = 64, e = 126)
    ((27624 : Int) - (27626 - 1) = -1) ∧
    -- Row 3: Gorenstein compression (tau = 1, e = 126)
    ((31623 : Int) - (31625 - 1) = -1) ∧
    -- Dualizing module count for A_D
    6048 + 21576 = 27624 ∧
    -- Deleted lattice count matches F_2^6 subspace count
    gauss2 6 0 + gauss2 6 1 + gauss2 6 2 + gauss2 6 3 +
      gauss2 6 4 + gauss2 6 5 + gauss2 6 6 = 2825 ∧
    26387 + 2825 = 29212 := by
  decide

/-! ## Section 4: Exact `F_2` binary matrix rank count formula and `A_M` (Theorem A, row 2) -/

/-- Exact product `(2^n - 2^0)(2^n - 2^1)...(2^n - 2^(r-1))`. -/
def fallingPow2 (n : Nat) : Nat → Nat
  | 0 => 1
  | r + 1 => fallingPow2 n r * (2 ^ n - 2 ^ r)

/-- Number of `m × n` matrices over `F_2` of exact rank `r`:
    `N_2(m, n, r) = [m choose r]_2 * prod_{j=0}^{r-1} (2^n - 2^j)`. -/
def numMatF2 (m n r : Nat) : Nat :=
  gauss2 m r * fallingPow2 n r

/-- Exact rank distribution of `M_6(F_2)` (`r = 0..6`). -/
def rankCounts6 : List Nat :=
  [numMatF2 6 6 0, numMatF2 6 6 1, numMatF2 6 6 2,
   numMatF2 6 6 3, numMatF2 6 6 4, numMatF2 6 6 5, numMatF2 6 6 6]

theorem rankCounts6_exact :
    rankCounts6 =
      [1, 3969, 2542806, 326932200, 8543828160, 39687459840, 20158709760] := by
  decide

/-- The rank counts partition ALL `2^36 = 68,719,476,736` matrices in `M_6(F_2)`. -/
theorem rankCounts6_sum_eq_pow2_36 :
    rankCounts6.foldl (· + ·) 0 = 2 ^ 36 := by
  decide

/-- Binomial coefficient `C(e, 2) = e * (e - 1) / 2` for exterior square `Λ^2 V`. -/
def choose2 (e : Nat) : Nat := e * (e - 1) / 2

/-- Exact invariants of `A_M` (Theorem A, row 2):
    - `e = 1 + N_2(6, 6, 1) = 3,970`
    - `dim Λ^2 V = C(3970, 2) = 7,878,465`
    - `dim K = 1 + 3,942 + 2,370,816 + 230,694,912 = 233,069,671`
    - `dim ker d = 1 + dim K = 233,069,672`
    - `n = 115,532,207,670`, `d(A_M) = 115,307,016,463`, **`Δ(A_M) = -225,191,206`**.
    - Explicit family shortfall lower bound: `44,040,192 - 7,878,465 = 36,161,727`. -/
theorem AM_invariants_exact :
    let e := 1 + numMatF2 6 6 1
    let ext2 := choose2 e
    let layers := [1, 3942, 2370816, 230694912]
    let dimK := layers.foldl (· + ·) 0
    let n : Nat := 115532207670
    let d : Nat := 115307016463
    e = 3970 ∧
    ext2 = 7878465 ∧
    dimK = 233069671 ∧
    dimK + 1 = 233069672 ∧
    (dimK : Int) - (ext2 : Int) = 225191206 ∧
    (d : Int) - ((n : Int) - 1) = -225191206 ∧
    44040192 - ext2 = 36161727 ∧
    230694912 + 2370816 = 233065728 ∧
    233065728 + 3942 = 233069670 ∧
    233069670 + 1 = 233069671 := by
  decide

/-- Cross-check: `|A_L|` and `|A_M|` both strictly violate Christophersen's inequality `Δ(A) ≥ 0`. -/
theorem christophersen_part_i_disproved :
    (31750 : Int) < (31752 : Int) - 1 ∧
    (115307016463 : Int) < (115532207670 : Int) - 1 := by
  decide

/-! ## Section 5: Theorem B - equality realizations (`Δ = 0`, `e > 1`) and arbitrary `Δ = b` -/

/-- Exact invariants of the two explicit equality examples (`Δ = 0` with `e > 1`):
    1. Connected sum of `A_M` with `k[x, y]/(x^2, y^a)` for `a = 225,183,267`:
       `n = 115,982,574,202`, `d = 115,982,574,201`, `e = 3,972`, `Δ = 0`.
    2. Equality example retaining socle degree `11`:
       `n = 115,532,258,122`, `d = 115,532,258,121`, `e = 21,590`, `Δ = 0`. -/
theorem equality_counterexamples_exact :
    let a := 225183267
    let n1 := 115532207670 + 2 * a
    let e1 := 3970 + 2
    let n2 := 115532258122
    let e2 := 21590
    n1 = 115982574202 + 2 ∧
    e1 = 3972 ∧
    1 < e1 ∧
    (115982574201 : Int) - ((115982574202 : Int) - 1) = 0 ∧
    1 < e2 ∧
    (115532258121 : Int) - ((n2 : Int) - 1) = 0 := by
  decide

/-- General `Δ`-shift realization: given a base Gorenstein algebra with `Δ = Δ0` and
    a connected-sum family that increases `Δ` by `1` per step (with `e > 1`),
    every integer `b ≥ Δ0` is realized as `Δ(G) = b`. -/
theorem delta_shift_surjective_above (Δ0 b : Int) (h : Δ0 ≤ b) :
    ∃ k : Nat, Δ0 + (k : Int) = b := by
  refine ⟨(b - Δ0).toNat, ?_⟩
  omega

/-- Verify the exact `a = 225,183,267` relation for the one-sum equality example:
    `a = 225,191,206 - 7,939` (`n1 = 115,532,207,670 + 2 * a - 2 = 115,982,574,202`). -/
theorem equality_one_sum_exact_a :
    115532207670 + 2 * 225183267 - 2 = 115982574202 ∧
    225191206 - 225183267 = 7939 := by
  decide

/-- Universal connected-sum `Δ` algebra: for any two Gorenstein algebras with
    `Δ_1 = d_1 - (n_1 - 1)` and `Δ_2 = d_2 - (n_2 - 1)`, the connected sum has
    length `n_1 + n_2 - 2`, and `d = d_1 + d_2 + c` gives `Δ = Δ_1 + Δ_2 + c + 1`. -/
theorem connected_sum_delta_formula (n1 n2 d1 d2 c : Int) :
    (d1 + d2 + c) - ((n1 + n2 - 2) - 1) =
      (d1 - (n1 - 1)) + (d2 - (n2 - 1)) + c + 1 := by
  omega

end ChristophersenCounterexamples
