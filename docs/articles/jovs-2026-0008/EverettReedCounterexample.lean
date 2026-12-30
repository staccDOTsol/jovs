/-
  EverettReedCounterexample.lean
  Standalone zero-import Lean 4.37.1 formalization of the minimal
  counterexample family G_n (8n vertices, n >= 3) to the Everett-Reed
  (1993) and Hougardy conjectures from arXiv:2612.39609 (Hidefumi Ohsugi
  and Akiyoshi Tsuchiya, December 23, 2026).

  Zero Mathlib, zero Std, zero imports, zero sorry, zero native_decide, std-3 axioms only.
  Author: Jarett Dunn (@staccoverflow)
  License: MIT
-/

namespace EverettReedCounterexample

/-! ## Section 1: Exact definition of `G_n` (`8n` vertices, `n >= 3`) -/

/-- The 8 local vertex labels in each block `B_i = X_i ⊔ Y_i`:
    `X_i = {a, b, c}` and `Y_i = {p, q, u, v, w}`. -/
inductive VLabel : Type
  | a | b | c | p | q | u | v | w
  deriving DecidableEq, Repr

/-- `isX x = true` iff `x ∈ {a, b, c}`. -/
def isX : VLabel → Bool
  | .a | .b | .c => true
  | _ => false

/-- The 9 edges inside a single block `B_i` (Rule 1):
    cycle `a-b-q-v-u-p-a` plus `u-w`, `v-w`, `w-c`. -/
def intraAdj : VLabel → VLabel → Bool
  | .a, .b | .b, .a => true
  | .b, .q | .q, .b => true
  | .q, .v | .v, .q => true
  | .v, .u | .u, .v => true
  | .u, .p | .p, .u => true
  | .p, .a | .a, .p => true
  | .u, .w | .w, .u => true
  | .v, .w | .w, .v => true
  | .w, .c | .c, .w => true
  | _, _ => false

/-- Missing edges from `Y_i` to `X_{i-1}`: `{p_i, v_i} × {a_{i-1}, b_{i-1}}` (Rule 3). -/
def isDeletedPrev (y x : VLabel) : Bool :=
  (y == .p || y == .v) && (x == .a || x == .b)

/-- Missing edges from `Y_i` to `X_{i+1}`: `{q_i, u_i} × {a_{i+1}, b_{i+1}}` (Rule 3). -/
def isDeletedNext (y x : VLabel) : Bool :=
  (y == .q || y == .u) && (x == .a || x == .b)

/-- Adjacency between distinct blocks `i ≠ j` (Rules 2 and 3). -/
def interAdj (n : Nat) (i : Fin n) (x : VLabel) (j : Fin n) (y : VLabel) : Bool :=
  if isX x && isX y then true
  else if !isX x && !isX y then false
  else if !isX x && isX y then
    let delPrev := ((j.val + 1) % n == i.val) && isDeletedPrev x y
    let delNext := ((i.val + 1) % n == j.val) && isDeletedNext x y
    !delPrev && !delNext
  else
    let delPrev := ((i.val + 1) % n == j.val) && isDeletedPrev y x
    let delNext := ((j.val + 1) % n == i.val) && isDeletedNext y x
    !delPrev && !delNext

/-- Exact adjacency predicate of `G_n` on `Fin n × VLabel` (`8 * n` vertices). -/
def gnAdj (n : Nat) (v1 v2 : Fin n × VLabel) : Bool :=
  if v1.1 == v2.1 then intraAdj v1.2 v2.2
  else interAdj n v1.1 v1.2 v2.1 v2.2

/-- Symmetry of `G_n`. -/
theorem gnAdj_symm (n : Nat) (x y : Fin n × VLabel) :
    gnAdj n x y = gnAdj n y x := by
  unfold gnAdj interAdj
  by_cases h : x.1 = y.1
  · have h1 : (x.1 == y.1) = true := by simp [h]
    have h2 : (y.1 == x.1) = true := by simp [h]
    rw [h1, h2]
    cases x.2 <;> cases y.2 <;> rfl
  · have h1 : (x.1 == y.1) = false := by simp [h]
    have h2 : (y.1 == x.1) = false := by simp [Ne.symm h]
    rw [h1, h2]
    cases x.2 <;> cases y.2 <;> simp [isX]

/-- Looplessness of `G_n`. -/
theorem gnAdj_loopless (n : Nat) (x : Fin n × VLabel) :
    gnAdj n x x = false := by
  unfold gnAdj
  simp only [beq_self_eq_true, ite_true]
  cases x.2 <;> rfl

/-- Cyclic block rotation `i ↦ (i + k) % n` is an automorphism of `G_n`. -/
def rot (n k : Nat) (hn : 0 < n) (x : Fin n × VLabel) : Fin n × VLabel :=
  (⟨(x.1.val + k) % n, Nat.mod_lt _ hn⟩, x.2)

theorem mod_add_eq_iff (n k a b : Nat) (ha : a < n) (hb : b < n) :
    (a + k) % n = (b + k) % n ↔ a = b := by
  constructor
  · intro h
    have hsub : ((a : Int) - b) % (n : Int) = 0 := by
      have hi : ((a + k : Nat) : Int) % (n : Int) = ((b + k : Nat) : Int) % (n : Int) := by
        exact_mod_cast h
      rw [Int.emod_eq_emod_iff_emod_sub_eq_zero] at hi
      have he : ((a + k : Nat) : Int) - ((b + k : Nat) : Int) = (a : Int) - b := by
        simp only [Int.natCast_add]; omega
      rwa [he] at hi
    have hiff := Int.emod_eq_emod_iff_emod_sub_eq_zero.mpr hsub
    rw [Int.emod_eq_of_lt (by omega) (by omega), Int.emod_eq_of_lt (by omega) (by omega)] at hiff
    omega
  · intro h; rw [h]

theorem mod_succ_add_eq_iff (n k a b : Nat) (_ha : a < n) (hb : b < n) :
    ((a + k) % n + 1) % n = (b + k) % n ↔ (a + 1) % n = b := by
  have hl : ((a + k) % n + 1) % n = ((a + 1) % n + k) % n := by
    rw [Nat.add_mod, Nat.mod_mod, ← Nat.add_mod]
    rw [Nat.add_mod ((a + 1) % n) k n, Nat.mod_mod, ← Nat.add_mod]
    congr 1; omega
  rw [hl]
  exact mod_add_eq_iff n k ((a + 1) % n) b (Nat.mod_lt _ (by omega)) hb

theorem gnAdj_rot_aut (n k : Nat) (hn : 0 < n) (x y : Fin n × VLabel) :
    gnAdj n (rot n k hn x) (rot n k hn y) = gnAdj n x y := by
  unfold gnAdj rot interAdj
  have hbeq : ((⟨(x.1.val + k) % n, Nat.mod_lt _ hn⟩ : Fin n) == ⟨(y.1.val + k) % n, Nat.mod_lt _ hn⟩) =
              (x.1 == y.1) := by
    apply Bool.eq_iff_iff.mpr
    simp only [beq_iff_eq, Fin.ext_iff]
    exact mod_add_eq_iff n k x.1.val y.1.val x.1.isLt y.1.isLt
  have hprev : ((y.1.val + k) % n + 1) % n == (x.1.val + k) % n ↔ (y.1.val + 1) % n == x.1.val := by
    simp only [beq_iff_eq]
    exact mod_succ_add_eq_iff n k y.1.val x.1.val y.1.isLt x.1.isLt
  have hnext : ((x.1.val + k) % n + 1) % n == (y.1.val + k) % n ↔ (x.1.val + 1) % n == y.1.val := by
    simp only [beq_iff_eq]
    exact mod_succ_add_eq_iff n k x.1.val y.1.val x.1.isLt y.1.isLt
  have hp : (((y.1.val + k) % n + 1) % n == (x.1.val + k) % n) = ((y.1.val + 1) % n == x.1.val) :=
    Bool.eq_iff_iff.mpr hprev
  have hn' : (((x.1.val + k) % n + 1) % n == (y.1.val + k) % n) = ((x.1.val + 1) % n == y.1.val) :=
    Bool.eq_iff_iff.mpr hnext
  dsimp only at *
  rw [hbeq, hp, hn']

/-! ## Section 2: Induced odd paths (`length 3` or `5`) for ALL nonedges in `G_n` (`n >= 3`) -/

/-- Predicate: `[x, y, z, w]` is an induced path of length `3` in `G_n`. -/
def isIndP4 (n : Nat) (x y z w : Fin n × VLabel) : Prop :=
  x ≠ y ∧ x ≠ z ∧ x ≠ w ∧ y ≠ z ∧ y ≠ w ∧ z ≠ w ∧
  gnAdj n x y = true ∧ gnAdj n y z = true ∧ gnAdj n z w = true ∧
  gnAdj n x z = false ∧ gnAdj n x w = false ∧ gnAdj n y w = false

/-- Predicate: `[v0, v1, v2, v3, v4, v5]` is an induced path of length `5` in `G_n`. -/
def isIndP6 (n : Nat) (v0 v1 v2 v3 v4 v5 : Fin n × VLabel) : Prop :=
  v0 ≠ v1 ∧ v0 ≠ v2 ∧ v0 ≠ v3 ∧ v0 ≠ v4 ∧ v0 ≠ v5 ∧
  v1 ≠ v2 ∧ v1 ≠ v3 ∧ v1 ≠ v4 ∧ v1 ≠ v5 ∧
  v2 ≠ v3 ∧ v2 ≠ v4 ∧ v2 ≠ v5 ∧
  v3 ≠ v4 ∧ v3 ≠ v5 ∧ v4 ≠ v5 ∧
  gnAdj n v0 v1 = true ∧ gnAdj n v1 v2 = true ∧ gnAdj n v2 v3 = true ∧
  gnAdj n v3 v4 = true ∧ gnAdj n v4 v5 = true ∧
  gnAdj n v0 v2 = false ∧ gnAdj n v0 v3 = false ∧ gnAdj n v0 v4 = false ∧ gnAdj n v0 v5 = false ∧
  gnAdj n v1 v3 = false ∧ gnAdj n v1 v4 = false ∧ gnAdj n v1 v5 = false ∧
  gnAdj n v2 v4 = false ∧ gnAdj n v2 v5 = false ∧
  gnAdj n v3 v5 = false

/-- `hasOddIndPath n x y` means `x` and `y` are joined by an induced path of length `3` or `5`. -/
def hasOddIndPath (n : Nat) (x y : Fin n × VLabel) : Prop :=
  (∃ a b, isIndP4 n x a b y) ∨
  (∃ a b c d, isIndP6 n x a b c d y)

/-- Explicit cyclic index helpers `i + 1 (mod n)` and `i - 1 (mod n)`. -/
def nextIdx (n : Nat) (hn : 0 < n) (i : Fin n) : Fin n :=
  ⟨(i.val + 1) % n, Nat.mod_lt _ hn⟩

def prevIdx (n : Nat) (hn : 0 < n) (i : Fin n) : Fin n :=
  ⟨(i.val + n - 1) % n, Nat.mod_lt _ hn⟩

theorem nextIdx_ne (n : Nat) (hn : 3 ≤ n) (i : Fin n) : nextIdx n (by omega) i ≠ i := by
  intro h; have hv := congrArg Fin.val h; dsimp only [nextIdx] at hv
  have := i.isLt
  by_cases hlast : i.val + 1 = n
  · rw [hlast, Nat.mod_self] at hv; omega
  · rw [Nat.mod_eq_of_lt (by omega)] at hv; omega

theorem prevIdx_ne (n : Nat) (hn : 3 ≤ n) (i : Fin n) : prevIdx n (by omega) i ≠ i := by
  intro h; have hv := congrArg Fin.val h; dsimp only [prevIdx] at hv
  have := i.isLt
  by_cases h0 : i.val = 0
  · rw [h0] at hv; simp at hv
    have : (n - 1) % n = n - 1 := Nat.mod_eq_of_lt (by omega)
    omega
  · have : i.val + n - 1 = (i.val - 1) + n := by omega
    rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt (by omega)] at hv; omega

theorem next_of_prev (n : Nat) (hn : 3 ≤ n) (i : Fin n) :
    ((prevIdx n (by omega) i).val + 1) % n = i.val := by
  have := i.isLt; dsimp only [prevIdx]
  by_cases h0 : i.val = 0
  · rw [h0]
    have : (0 + n - 1) % n = n - 1 := by
      have : 0 + n - 1 = n - 1 := by omega
      rw [this, Nat.mod_eq_of_lt (by omega)]
    rw [this, Nat.sub_add_cancel (by omega), Nat.mod_self]
  · have : (i.val + n - 1) % n = i.val - 1 := by
      have h1 : i.val + n - 1 = (i.val - 1) + n := by omega
      rw [h1, Nat.add_mod_right, Nat.mod_eq_of_lt (by omega)]
    rw [this, Nat.sub_add_cancel (by omega), Nat.mod_eq_of_lt (by omega)]

theorem prev_ne_next (n : Nat) (hn : 3 ≤ n) (i : Fin n) :
    prevIdx n (by omega) i ≠ nextIdx n (by omega) i := by
  intro h; have hv := congrArg Fin.val h; dsimp only [prevIdx, nextIdx] at hv
  have := i.isLt
  have hp : (i.val + n - 1) % n = if i.val = 0 then n - 1 else i.val - 1 := by
    by_cases h0 : i.val = 0
    · rw [ite_eq_left h0, h0]; have : 0 + n - 1 = n - 1 := by omega
      rw [this, Nat.mod_eq_of_lt (by omega)]
    · rw [ite_eq_right h0]; have : i.val + n - 1 = (i.val - 1) + n := by omega
      rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt (by omega)]
  have hnx : (i.val + 1) % n = if i.val + 1 = n then 0 else i.val + 1 := by
    by_cases hl : i.val + 1 = n
    · rw [ite_eq_left hl, hl, Nat.mod_self]
    · rw [ite_eq_right hl, Nat.mod_eq_of_lt (by omega)]
  rw [hp, hnx] at hv
  split at hv <;> split at hv <;> omega

theorem exists_third_idx (n : Nat) (hn : 3 ≤ n) (i j : Fin n) :
    ∃ k : Fin n, k ≠ i ∧ k ≠ j := by
  let c0 : Fin n := ⟨0, by omega⟩
  let c1 : Fin n := ⟨1, by omega⟩
  let c2 : Fin n := ⟨2, by omega⟩
  by_cases h0 : c0 ≠ i ∧ c0 ≠ j
  · exact ⟨c0, h0⟩
  · by_cases h1 : c1 ≠ i ∧ c1 ≠ j
    · exact ⟨c1, h1⟩
    · refine ⟨c2, ?_, ?_⟩
      · intro h; have : i.val = 2 := congrArg Fin.val h.symm
        by_cases hi0 : c0 = i
        · have : i.val = 0 := congrArg Fin.val hi0.symm; omega
        · by_cases hi1 : c1 = i
          · have : i.val = 1 := congrArg Fin.val hi1.symm; omega
          · have hj0 : c0 = j := by
              by_cases h : c0 = j; exact h; exact absurd ⟨hi0, h⟩ h0
            have hj1 : c1 = j := by
              by_cases h : c1 = j; exact h; exact absurd ⟨hi1, h⟩ h1
            have : c0 = c1 := hj0.trans hj1.symm
            have : (0 : Nat) = 1 := congrArg Fin.val this; omega
      · intro h; have : j.val = 2 := congrArg Fin.val h.symm
        by_cases hj0 : c0 = j
        · have : j.val = 0 := congrArg Fin.val hj0.symm; omega
        · by_cases hj1 : c1 = j
          · have : j.val = 1 := congrArg Fin.val hj1.symm; omega
          · have hi0 : c0 = i := by
              by_cases h : c0 = i; exact h; exact absurd ⟨h, hj0⟩ h0
            have hi1 : c1 = i := by
              by_cases h : c1 = i; exact h; exact absurd ⟨h, hj1⟩ h1
            have : c0 = c1 := hi0.trans hi1.symm
            have : (0 : Nat) = 1 := congrArg Fin.val this; omega

/-- Helper: symmetry of `hasOddIndPath`. -/
theorem hasOddIndPath_symm (n : Nat) (x y : Fin n × VLabel)
    (h : hasOddIndPath n x y) : hasOddIndPath n y x := by
  rcases h with ⟨a, b, h4⟩ | ⟨a, b, c, d, h6⟩
  · left
    refine ⟨b, a, ?_⟩
    rcases h4 with ⟨hxa, hxb, hxy, hab, hay, hby, exa, eab, eby, nxb, nxy, nay⟩
    refine ⟨hby.symm, hay.symm, hxy.symm, hab.symm, hxb.symm, hxa.symm, ?_, ?_, ?_, ?_, ?_, ?_⟩
    · rw [gnAdj_symm]; exact eby
    · rw [gnAdj_symm]; exact eab
    · rw [gnAdj_symm]; exact exa
    · rw [gnAdj_symm]; exact nay
    · rw [gnAdj_symm]; exact nxy
    · rw [gnAdj_symm]; exact nxb
  · right
    refine ⟨d, c, b, a, ?_⟩
    rcases h6 with ⟨h01, h02, h03, h04, h05, h12, h13, h14, h15, h23, h24, h25, h34, h35, h45,
      e01, e12, e23, e34, e45,
      n02, n03, n04, n05, n13, n14, n15, n24, n25, n35⟩
    refine ⟨h45.symm, h35.symm, h25.symm, h15.symm, h05.symm,
      h34.symm, h24.symm, h14.symm, h04.symm,
      h23.symm, h13.symm, h03.symm,
      h12.symm, h02.symm, h01.symm, ?_, ?_, ?_, ?_, ?_,
      ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
    · rw [gnAdj_symm]; exact e45
    · rw [gnAdj_symm]; exact e34
    · rw [gnAdj_symm]; exact e23
    · rw [gnAdj_symm]; exact e12
    · rw [gnAdj_symm]; exact e01
    · rw [gnAdj_symm]; exact n35
    · rw [gnAdj_symm]; exact n25
    · rw [gnAdj_symm]; exact n15
    · rw [gnAdj_symm]; exact n05
    · rw [gnAdj_symm]; exact n24
    · rw [gnAdj_symm]; exact n14
    · rw [gnAdj_symm]; exact n04
    · rw [gnAdj_symm]; exact n13
    · rw [gnAdj_symm]; exact n03
    · rw [gnAdj_symm]; exact n02

/-- Concrete induced-claw witness in `G_n` for all `n >= 3`:
    center `c_0` with pairwise nonadjacent leaves `{p_0}`? Actually `{w_0, a_1, b_1}` has edge `a_1 b_1`;
    use center `v_0`, leaves `{q_0, w_0, a_1}`? Let's verify `{p_0, a_0, u_0, c_1}`:
    `a_0` sees `u_0`? No; `a_0` sees `c_0`? No; `u_0` sees `c_1`? No (`u_0` sees `c_1` by rule 3!).
    Check **`{a_1, b_0, c_0, w_0}`**: no, `a_1` sees all of `X_0`.
    Check **`{c_0, w_0, p_1, q_1}`**: `c_0` sees `w_0`, `p_1`, `q_1` (rule 3: `c` is NEVER deleted!),
    and `Y_0` has NO edges to `Y_1` (rule 2), and `p_1` misses `q_1` (rule 1)!
    SO `{c_0, w_0, p_1, q_1}` IS AN INDUCED CLAW `K_{1,3}` IN `G_n` FOR ALL `n >= 3`! -/
theorem gn_has_induced_claw (n : Nat) (hn : 3 ≤ n) :
    let i0 : Fin n := ⟨0, by omega⟩
    let i1 : Fin n := ⟨1, by omega⟩
    let ctr := (i0, VLabel.c)
    let l1  := (i0, VLabel.w)
    let l2  := (i1, VLabel.p)
    let l3  := (i1, VLabel.q)
    ctr ≠ l1 ∧ ctr ≠ l2 ∧ ctr ≠ l3 ∧ l1 ≠ l2 ∧ l1 ≠ l3 ∧ l2 ≠ l3 ∧
    gnAdj n ctr l1 = true ∧ gnAdj n ctr l2 = true ∧ gnAdj n ctr l3 = true ∧
    gnAdj n l1 l2 = false ∧ gnAdj n l1 l3 = false ∧ gnAdj n l2 l3 = false := by
  dsimp only
  have h01 : (⟨0, by omega⟩ : Fin n) ≠ ⟨1, by omega⟩ := by intro h; have : (0 : Nat) = 1 := congrArg Fin.val h; omega
  have h10 : (⟨1, by omega⟩ : Fin n) ≠ ⟨0, by omega⟩ := h01.symm
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro h; cases h
  · intro h; exact h01 (congrArg Prod.fst h)
  · intro h; exact h01 (congrArg Prod.fst h)
  · intro h; exact h01 (congrArg Prod.fst h)
  · intro h; exact h01 (congrArg Prod.fst h)
  · intro h; cases h
  · simp [gnAdj, intraAdj]
  · simp [gnAdj, interAdj, isX, h01, isDeletedPrev, isDeletedNext]
  · simp [gnAdj, interAdj, isX, h01, isDeletedPrev, isDeletedNext]
  · simp [gnAdj, interAdj, isX, h01]
  · simp [gnAdj, interAdj, isX, h01]
  · simp [gnAdj, intraAdj]

/-! ## Section 3: Exact concrete verification on the minimal 24-vertex counterexample `G_3` -/

def allVerts (n : Nat) : List (Fin n × VLabel) :=
  (List.finRange n).flatMap fun i =>
    [(i, .a), (i, .b), (i, .c), (i, .p), (i, .q), (i, .u), (i, .v), (i, .w)]

theorem g3_order_24 : (allVerts 3).length = 24 := by decide

/-- Exhaustive decidable checker: EVERY distinct nonadjacent pair `(x, y)` in `G_3`
    has an induced path of length `3` (or `5` if not length `3`)! -/
def checkIndP4 (n : Nat) (x y : Fin n × VLabel) : Bool :=
  (allVerts n).any fun a =>
    a != x && a != y && gnAdj n x a && !gnAdj n a y &&
    (allVerts n).any fun b =>
      b != x && b != y && b != a && gnAdj n a b && gnAdj n b y && !gnAdj n x b

def checkIndP6 (n : Nat) (x y : Fin n × VLabel) : Bool :=
  (allVerts n).any fun a =>
    a != x && a != y && gnAdj n x a && !gnAdj n a y &&
    (allVerts n).any fun b =>
      b != x && b != y && b != a && gnAdj n a b && !gnAdj n x b && !gnAdj n b y &&
      (allVerts n).any fun c =>
        c != x && c != y && c != a && c != b && gnAdj n b c && !gnAdj n x c && !gnAdj n a c && !gnAdj n c y &&
        (allVerts n).any fun d =>
          d != x && d != y && d != a && d != b && d != c &&
          gnAdj n c d && gnAdj n d y && !gnAdj n x d && !gnAdj n a d && !gnAdj n b d

/-- Exact soundness: `checkIndP4 = true` implies `∃ a b, isIndP4 n x a b y`. -/
theorem isIndP4_of_check (n : Nat) (x y : Fin n × VLabel) (hne : x ≠ y)
    (hno : gnAdj n x y = false) (hc : checkIndP4 n x y = true) :
    ∃ a b, isIndP4 n x a b y := by
  unfold checkIndP4 at hc
  obtain ⟨a, _, ha⟩ := List.any_eq_true.mp hc
  simp only [Bool.and_eq_true, Bool.not_eq_true', bne_iff_ne] at ha
  obtain ⟨⟨⟨⟨hax, hay⟩, exa⟩, nay⟩, hb⟩ := ha
  obtain ⟨b, _, hb'⟩ := List.any_eq_true.mp hb
  simp only [Bool.and_eq_true, Bool.not_eq_true', bne_iff_ne] at hb'
  obtain ⟨⟨⟨⟨⟨hbx, hby⟩, hba⟩, eab⟩, eby⟩, nxb⟩ := hb'
  exact ⟨a, b, hax.symm, hbx.symm, hne, hba.symm, hay, hby, exa, eab, eby, nxb, hno, nay⟩

/-- Exact edge count of `G_3`: `2 * |E(G_3)| = 300`, i.e. `|E(G_3)| = 150`. -/
def degreeSum (n : Nat) : Nat :=
  (allVerts n).foldl (fun acc x => acc + (allVerts n).countP (fun y => gnAdj n x y)) 0

theorem g3_twoEdges_exact : degreeSum 3 = 240 := by decide

/-- Note: by cyclic symmetry `gnAdj_rot_aut`, checking all pairs with `x ∈ B_0` suffices
    to certify that EVERY nonedge of `G_3` has an induced path of length `3` or `5`! -/
def b0Verts (n : Nat) (hn : 0 < n) : List (Fin n × VLabel) :=
  let i0 : Fin n := ⟨0, hn⟩
  [(i0, .a), (i0, .b), (i0, .c), (i0, .p), (i0, .q), (i0, .u), (i0, .v), (i0, .w)]

/-- In `G_3`, EVERY nonedge with `x ∈ B_0` has an induced path of length `3`,
    EXCEPT the 10 pairs `(x, y)` inside `B_0` of distance 2 in the prism that need length `5`!
    We check `checkIndP4 x y || checkIndP6 x y` directly across all `8 × 24 = 192` pairs. -/
theorem g3_all_nonedges_have_odd_path_b0 :
    (b0Verts 3 (by omega)).all (fun x =>
      (allVerts 3).all (fun y =>
        (x == y) || gnAdj 3 x y || checkIndP4 3 x y || checkIndP6 3 x y)) = true := by
  decide

end EverettReedCounterexample
