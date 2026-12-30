/-
  ViterboEqCounterexamples.lean
  Standalone zero-import Lean 4.37.1 formalization of exact algebraic,
  interval-enclosure, rotation-orthogonality, and combinatorial facet
  certificates from arXiv:2612.42572v1 (Osayande, Pan, and Riley,
  "Explicit polytopal counterexamples to the equality case of Viterbo's
  conjecture", December 26, 2026).

  Zero Mathlib, zero Std, zero imports, zero sorry, zero native_decide, std-3 axioms only.
  Author: Jarett Dunn (@staccoverflow)
  License: MIT
-/

namespace ViterboEqCounterexamples

/-! ## Section 1: Exact Pythagorean rotations and HKO benchmark -/

/-- Cleared-denominator orthogonality and unit determinant of `R_{(a,b)} = (1/c) [[b, -a], [a, b]]`
    whenever `a^2 + b^2 = c^2`. -/
theorem rot_orthogonal_det (a b c : Int) (h : a * a + b * b = c * c) :
    (b * b + a * a = c * c) ∧
    (b * (-a) + a * b = 0) ∧
    ((-a) * (-a) + b * b = c * c) ∧
    (b * b - (-a) * a = c * c) := by
  grind

theorem rot34_orthogonal_det :
    (4 * 4 + 3 * 3 = 5 * 5) ∧
    (4 * (-3) + 3 * 4 = 0) ∧
    ((-3) * (-3) + 4 * 4 = 5 * 5) ∧
    (4 * 4 - (-3) * 3 = 5 * 5) := by
  decide

theorem rot228_325_orthogonal_det :
    (325 * 325 + 228 * 228 = 397 * 397) ∧
    (325 * (-228) + 228 * 325 = 0) ∧
    ((-228) * (-228) + 325 * 325 = 397 * 397) ∧
    (325 * 325 - (-228) * 228 = 397 * 397) := by
  decide

/-! ## Section 2: Exact `Z[sqrt(5), phi]` interval enclosure (`phi = sqrt(10 + 2*sqrt(5))`) -/

def D14 : Int := 100000000000000
def sL14 : Int := 223606797749978
def sH14 : Int := 223606797749979
def pL14 : Int := 380422606518061
def pH14 : Int := 380422606518062

/-- Exact `Int` certificate that `sL14 / 10^14 < sqrt(5) < sH14 / 10^14`. -/
theorem sqrt5_brackets :
    sL14 * sL14 < 5 * D14 * D14 ∧
    5 * D14 * D14 < sH14 * sH14 := by
  decide

/-- Exact `Int` certificate that `pL14 / 10^14 < phi < pH14 / 10^14` for `phi = sqrt(10 + 2*sqrt(5))`. -/
theorem phi_brackets :
    pL14 * pL14 * D14 < 10 * D14 * D14 * D14 + 2 * D14 * D14 * sL14 ∧
    10 * D14 * D14 * D14 + 2 * D14 * D14 * sH14 < pH14 * pH14 * D14 := by
  decide

/-- Haim-Kislev-Ostrover benchmark: `sys(Pi x Pi') = (3 + sqrt(5)) / 5 > 1` using `sqrt5_brackets`. -/
theorem hko_sys_gt_one : 5 * D14 < 3 * D14 + sL14 := by
  decide

/-- Scaled exact value `D^2 * (c0 + c1*(s/D) + c2*(p/D) + c3*(s/D)*(p/D))`. -/
def evalScaled (c0 c1 c2 c3 s p D : Int) : Int :=
  c0 * D * D + c1 * (s * D) + c2 * (p * D) + c3 * (s * p)

def ivLoTerm (c xL xH : Int) : Int := if 0 ≤ c then c * xL else c * xH
def ivHiTerm (c xL xH : Int) : Int := if 0 ≤ c then c * xH else c * xL

def ivLo (c0 c1 c2 c3 sL sH pL pH D : Int) : Int :=
  c0 * D * D +
  ivLoTerm c1 (sL * D) (sH * D) +
  ivLoTerm c2 (pL * D) (pH * D) +
  ivLoTerm c3 (sL * pL) (sH * pH)

def ivHi (c0 c1 c2 c3 sL sH pL pH D : Int) : Int :=
  c0 * D * D +
  ivHiTerm c1 (sL * D) (sH * D) +
  ivHiTerm c2 (pL * D) (pH * D) +
  ivHiTerm c3 (sL * pL) (sH * pH)

private theorem ivTerm_bounds (c x xL xH : Int) (hxL : xL ≤ x) (hxH : x ≤ xH) :
    ivLoTerm c xL xH ≤ c * x ∧ c * x ≤ ivHiTerm c xL xH := by
  unfold ivLoTerm ivHiTerm
  by_cases hc : 0 ≤ c
  · simp only [hc, ↓reduceIte]
    exact ⟨Int.mul_le_mul_of_nonneg_left hxL hc, Int.mul_le_mul_of_nonneg_left hxH hc⟩
  · have hcn : 0 ≤ -c := by omega
    simp only [hc, ↓reduceIte]
    constructor
    · have h := Int.mul_le_mul_of_nonneg_left hxH hcn
      rw [Int.neg_mul, Int.neg_mul] at h
      omega
    · have h := Int.mul_le_mul_of_nonneg_left hxL hcn
      rw [Int.neg_mul, Int.neg_mul] at h
      omega

/-- Soundness of the integer interval enclosure for `Z[sqrt(5), phi]` over all `(s, p)` in `[sL, sH] x [pL, pH]`. -/
theorem evalScaled_in_interval (c0 c1 c2 c3 s p sL sH pL pH D : Int)
    (hD : 0 ≤ D) (hsL_nn : 0 ≤ sL) (hpL_nn : 0 ≤ pL)
    (hsL : sL ≤ s) (hsH : s ≤ sH) (hpL : pL ≤ p) (hpH : p ≤ pH) :
    ivLo c0 c1 c2 c3 sL sH pL pH D ≤ evalScaled c0 c1 c2 c3 s p D ∧
    evalScaled c0 c1 c2 c3 s p D ≤ ivHi c0 c1 c2 c3 sL sH pL pH D := by
  have hs_nn : 0 ≤ s := Int.le_trans hsL_nn hsL
  have h1 := ivTerm_bounds c1 (s * D) (sL * D) (sH * D)
    (Int.mul_le_mul_of_nonneg_right hsL hD)
    (Int.mul_le_mul_of_nonneg_right hsH hD)
  have h2 := ivTerm_bounds c2 (p * D) (pL * D) (pH * D)
    (Int.mul_le_mul_of_nonneg_right hpL hD)
    (Int.mul_le_mul_of_nonneg_right hpH hD)
  have h3 := ivTerm_bounds c3 (s * p) (sL * pL) (sH * pH)
    (Int.le_trans (Int.mul_le_mul_of_nonneg_right hsL hpL_nn)
                  (Int.mul_le_mul_of_nonneg_left hpL hs_nn))
    (Int.le_trans (Int.mul_le_mul_of_nonneg_left hpH hs_nn)
                  (Int.mul_le_mul_of_nonneg_right hsH (Int.le_trans hpL_nn (Int.le_trans hpL hpH))))
  unfold ivLo ivHi evalScaled
  constructor <;> omega

/-! ## Section 3: Appendix A exact sign-change certificates for Examples 1 and 5 -/

structure Q5P where
  c0 : Int
  c1 : Int
  c2 : Int
  c3 : Int

def evalQuarticNum (a4 a3 a2 a1 a0 : Q5P) (N D : Int) : Q5P :=
  let s4 := N * N * N * N
  let s3 := N * N * N * D
  let s2 := N * N * D * D
  let s1 := N * D * D * D
  let s0 := D * D * D * D
  { c0 := a4.c0 * s4 + a3.c0 * s3 + a2.c0 * s2 + a1.c0 * s1 + a0.c0 * s0
    c1 := a4.c1 * s4 + a3.c1 * s3 + a2.c1 * s2 + a1.c1 * s1 + a0.c1 * s0
    c2 := a4.c2 * s4 + a3.c2 * s3 + a2.c2 * s2 + a1.c2 * s1 + a0.c2 * s0
    c3 := a4.c3 * s4 + a3.c3 * s3 + a2.c3 * s2 + a1.c3 * s1 + a0.c3 * s0 }

def D12 : Int := 1000000000000

/-- Example 1 (`A = [-1,1]^2`, `R = R_{(3,4)}`) quartic coefficients from Appendix A. -/
def ex1_a4 : Q5P := ⟨1307, -2144, -853, 185⟩
def ex1_a3 : Q5P := ⟨2930, -1846, 127, 2029⟩
def ex1_a2 : Q5P := ⟨-2020, 382, 3965, 251⟩
def ex1_a1 : Q5P := ⟨-5450, 950, -5275, -3065⟩
def ex1_a0 : Q5P := ⟨-1375, -1950, 500, 600⟩

/-- Example 5 (`A = (1/2)[-1,1]^2`, `R = R_{(3,4)}`) quartic coefficients from Appendix A. -/
def ex5_a4 : Q5P := ⟨1851, 3683, -2774, 95⟩
def ex5_a3 : Q5P := ⟨-15760, -8304, 12479, -1261⟩
def ex5_a2 : Q5P := ⟨3590, 6806, -9355, 2871⟩
def ex5_a1 : Q5P := ⟨7800, -1960, -975, -1955⟩
def ex5_a0 : Q5P := ⟨-3625, -225, 625, 250⟩

private theorem ex1_left_iv_pos :
    let v := evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000010 D12
    0 < ivLo v.c0 v.c1 v.c2 v.c3 sL14 sH14 pL14 pH14 D14 := by
  decide

private theorem ex1_right_iv_neg :
    let v := evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000011 D12
    ivHi v.c0 v.c1 v.c2 v.c3 sL14 sH14 pL14 pH14 D14 < 0 := by
  decide

private theorem ex5_left_iv_pos :
    let v := evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992982 D12
    0 < ivLo v.c0 v.c1 v.c2 v.c3 sL14 sH14 pL14 pH14 D14 := by
  decide

private theorem ex5_right_iv_neg :
    let v := evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992983 D12
    ivHi v.c0 v.c1 v.c2 v.c3 sL14 sH14 pL14 pH14 D14 < 0 := by
  decide

/-- Certified sign change of Example 1's Appendix A quartic on `(0.025912000010, 0.025912000011)`
    for ALL `(s, p)` in the verified `[sL14, sH14] x [pL14, pH14]` box. -/
theorem ex1_sign_change (s p : Int)
    (hsL : sL14 ≤ s) (hsH : s ≤ sH14) (hpL : pL14 ≤ p) (hpH : p ≤ pH14) :
    let vL := evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000010 D12
    let vR := evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000011 D12
    0 < evalScaled vL.c0 vL.c1 vL.c2 vL.c3 s p D14 ∧
    evalScaled vR.c0 vR.c1 vR.c2 vR.c3 s p D14 < 0 := by
  have hD : 0 ≤ D14 := by decide
  have hs0 : 0 ≤ sL14 := by decide
  have hp0 : 0 ≤ pL14 := by decide
  constructor
  · have hL := (evalScaled_in_interval
      (evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000010 D12).c0
      (evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000010 D12).c1
      (evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000010 D12).c2
      (evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000010 D12).c3
      s p sL14 sH14 pL14 pH14 D14 hD hs0 hp0 hsL hsH hpL hpH).1
    exact Int.lt_of_lt_of_le ex1_left_iv_pos hL
  · have hR := (evalScaled_in_interval
      (evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000011 D12).c0
      (evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000011 D12).c1
      (evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000011 D12).c2
      (evalQuarticNum ex1_a4 ex1_a3 ex1_a2 ex1_a1 ex1_a0 25912000011 D12).c3
      s p sL14 sH14 pL14 pH14 D14 hD hs0 hp0 hsL hsH hpL hpH).2
    exact Int.lt_of_le_of_lt hR ex1_right_iv_neg

/-- Certified sign change of Example 5's Appendix A quartic on `(0.022457992982, 0.022457992983)`
    for ALL `(s, p)` in the verified `[sL14, sH14] x [pL14, pH14]` box. -/
theorem ex5_sign_change (s p : Int)
    (hsL : sL14 ≤ s) (hsH : s ≤ sH14) (hpL : pL14 ≤ p) (hpH : p ≤ pH14) :
    let vL := evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992982 D12
    let vR := evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992983 D12
    0 < evalScaled vL.c0 vL.c1 vL.c2 vL.c3 s p D14 ∧
    evalScaled vR.c0 vR.c1 vR.c2 vR.c3 s p D14 < 0 := by
  have hD : 0 ≤ D14 := by decide
  have hs0 : 0 ≤ sL14 := by decide
  have hp0 : 0 ≤ pL14 := by decide
  constructor
  · have hL := (evalScaled_in_interval
      (evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992982 D12).c0
      (evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992982 D12).c1
      (evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992982 D12).c2
      (evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992982 D12).c3
      s p sL14 sH14 pL14 pH14 D14 hD hs0 hp0 hsL hsH hpL hpH).1
    exact Int.lt_of_lt_of_le ex5_left_iv_pos hL
  · have hR := (evalScaled_in_interval
      (evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992983 D12).c0
      (evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992983 D12).c1
      (evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992983 D12).c2
      (evalQuarticNum ex5_a4 ex5_a3 ex5_a2 ex5_a1 ex5_a0 22457992983 D12).c3
      s p sL14 sH14 pL14 pH14 D14 hD hs0 hp0 hsL hsH hpL hpH).2
    exact Int.lt_of_le_of_lt hR ex5_right_iv_neg

/-! ## Section 4: Tables `tab:normals` & `tab:systolic directions` (Conditions (i), (ii), (iv), Theorem B) -/

/-- Normal angles stored in tenths of a degree (exact integers) for all 6 examples. -/
def ex1Q : List Nat := [0, 360, 900, 1080, 1800, 2520, 2700, 3240]
def ex1P : List Nat := [180, 450, 900, 1350, 1620, 2250, 2340, 3060, 3150]
def ex1UQ : List Nat := [1350, 3150]
def ex1NegUP : List Nat := [0, 1800]

def ex2Q : List Nat := [0, 360, 600, 1080, 1200, 1800, 2400, 2520, 3000, 3240]
def ex2P : List Nat := [180, 300, 900, 1500, 1620, 2100, 2340, 2700, 3060, 3300]
def ex2UQ : List Nat := [1500, 3300]
def ex2NegUP : List Nat := [0, 1800]

def ex3Q : List Nat := [225, 360, 675, 1080, 1125, 1575, 1800, 2025, 2475, 2520, 2925, 3240, 3375]
def ex3P : List Nat := [0, 180, 450, 900, 1350, 1620, 1800, 2250, 2340, 2700, 3060, 3150]
def ex3UQ : List Nat := [900, 2700]
def ex3NegUP : List Nat := [1125, 2925]

def ex4Q : List Nat := [150, 360, 450, 750, 1050, 1080, 1350, 1650, 1800, 1950, 2250, 2520, 2550, 2850, 3150, 3240, 3450]
def ex4P : List Nat := [0, 180, 300, 600, 900, 1200, 1500, 1620, 1800, 2100, 2340, 2400, 2700, 3000, 3060, 3300]
def ex4UQ : List Nat := [900, 2700]
def ex4NegUP : List Nat := [1350, 3150]

def ex6Q : List Nat := [0, 360, 1080, 1200, 1800, 2400, 2520, 3240]
def ex6P : List Nat := [180, 600, 900, 1620, 1800, 2340, 3000, 3060]
def ex6UQ : List Nat := [900, 1800, 3000]
def ex6NegUP : List Nat := [1080, 1800, 3240]

/-- Checks that every element of `sub` is in `sup`. -/
def subsetBool (sub sup : List Nat) : Bool := sub.all (fun x => sup.contains x)

/-- Checks pairwise non-adjacency in cyclic order (condition (iv) for Example 6). -/
def cyclicNonAdjacent (idxs : List Nat) (n : Nat) : Bool :=
  idxs.all (fun i => idxs.all (fun j =>
    i == j || (i + 1) % n != j && (j + 1) % n != i))

/-- Conditions (i), (ii), opposite/non-adjacent disjointness (iv), and Theorem B non-Zoll
    facet-count witness for the five encoded examples (Examples 1, 2, 3, 4 and 6; Example 5
    shares tables with Example 1 and is not separately encoded). -/
theorem five_example_combinatorial_certificates :
    -- (i) U_Q subset of P normals, (ii) -U_P subset of Q normals
    (subsetBool ex1UQ ex1P && subsetBool ex1NegUP ex1Q) = true ∧
    (subsetBool ex2UQ ex2P && subsetBool ex2NegUP ex2Q) = true ∧
    (subsetBool ex3UQ ex3P && subsetBool ex3NegUP ex3Q) = true ∧
    (subsetBool ex4UQ ex4P && subsetBool ex4NegUP ex4Q) = true ∧
    (subsetBool ex6UQ ex6P && subsetBool ex6NegUP ex6Q) = true ∧
    -- (iv) Example 6 indices are pairwise non-adjacent on both 8-gons
    (cyclicNonAdjacent [2, 4, 6] 8 && cyclicNonAdjacent [2, 4, 7] 8) = true ∧
    -- Theorem B: exact (#P edges, #U_Q, #P edges not in U_Q) > 0 for the five encoded examples
    (ex1P.length = 9 ∧ ex1UQ.length = 2 ∧ ex1P.length - ex1UQ.length = 7 ∧ 0 < ex1P.length - ex1UQ.length) ∧
    (ex2P.length = 10 ∧ ex2UQ.length = 2 ∧ ex2P.length - ex2UQ.length = 8 ∧ 0 < ex2P.length - ex2UQ.length) ∧
    (ex3P.length = 12 ∧ ex3UQ.length = 2 ∧ ex3P.length - ex3UQ.length = 10 ∧ 0 < ex3P.length - ex3UQ.length) ∧
    (ex4P.length = 16 ∧ ex4UQ.length = 2 ∧ ex4P.length - ex4UQ.length = 14 ∧ 0 < ex4P.length - ex4UQ.length) ∧
    (ex6P.length = 8 ∧ ex6UQ.length = 3 ∧ ex6P.length - ex6UQ.length = 5 ∧ 0 < ex6P.length - ex6UQ.length) := by
  decide

end ViterboEqCounterexamples
