import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-!
# S-Metric Solutions to Rhoades' Discontinuity Problem and the Fixed-Circle Problem (ARXM-30093)

This file formalizes the mathematical claims, exact counterexamples, and repaired solution
associated with Özgür and Taş, *A New Solution to the Rhoades' Open Problem with an Application*
(arXiv:1910.12304v1):

1. **Part I (`MzS` and Section 2 of arXiv:1910.12304v1)**:
   - Formalizes `SMetricSpace` and proves the symmetry and 2-Lipschitz triangle inequalities of
     Sedghi–Shobe–Aliouche.
   - Proves fixed-point existence and uniqueness (`thm1_fixed_point`) for Özgür–Taş's Theorem 2.1
     when `φ 0 = 0` is supplied and the Jachymski Cauchy step is repaired non-circularly, together
     with its metric specialization Theorem 2.5 (`thm4_metric_fixed_point_and_continuity`).
   - Proves that without `φ 0 = 0`, Theorem 2.1 fails in existence, uniqueness, and continuity
     equivalence (`thm1_fails_without_phi_zero`).
   - Proves the continuity obstruction (`thm1_forces_continuity`): under `φ 0 = 0` (or `0 < a ∨ 0 < c`),
     every mapping satisfying Theorem 2.1 obeys `S(Tx, Tx, u) ≤ K * S(x, x, u)` with `K < 2`, hence
     is automatically continuous at its fixed point `u` and satisfies `M_z^S(x, u) → 0`. Thus `M_z^S`
     fails to allow discontinuity at the fixed point; Example 2.2 on `{0, 2, 4, 8}` is continuous
     (since `4` is isolated) and violates `(i)` when extended to `ℝ` (`example2_2_discrete_vs_real`).
   - Disproves Theorem 2.4 (`thm3_power_iff_false`) outright on `ℝ` even with `φ 0 = 0` and `a > 0`.

2. **Part II (Genuine S-Metric Solution to Rhoades' Open Problem)**:
   - Replaces `M_z^S` with the unscaled Pant–Rhoades S-metric control `M_Rhoades` (coefficient `1` on
     `S(x, x, Tx)` and `S(y, y, Ty)`, and `1/3` on the mixed diagonal sum), proves `∃! u, T u = u`
     together with the genuine discontinuity equivalence
     `(¬ SContinuousAt M T u) ↔ ¬ STendstoZeroAt M (fun x => M_Rhoades M T x u) u`
     (`rhoades_S_metric_solution`), and constructs an explicit discontinuous witness on the
     non-discrete complete space `[0, 2]` (`rhoades_discontinuous_witness`).

3. **Part III (Fixed-Circle and Fixed-Disc Application, Section 3 of arXiv:1910.12304v1)**:
   - Proves Theorem 3.2 (`fixed_circle_theorem`), Corollary 3.3 (`fixed_disc_theorem`), and
     verifies Example 3.4 (`example3_4_fixed_circle_and_disc`).
-/

namespace RhoadesSMetric

noncomputable section

/-! ## 1. S-Metric Spaces, Convergence, Completeness, and Real Models -/

/-- Sedghi–Shobe–Aliouche S-metric space. -/
structure SMetricSpace (X : Type*) where
  S : X → X → X → ℝ
  nonneg : ∀ x y z, 0 ≤ S x y z
  zero_iff : ∀ x y z, S x y z = 0 ↔ x = y ∧ y = z
  tri : ∀ x y z a, S x y z ≤ S x x a + S y y a + S z z a

namespace SMetricSpace

variable {X : Type*} (M : SMetricSpace X)

lemma diag_self (x : X) : M.S x x x = 0 :=
  (M.zero_iff x x x).mpr ⟨rfl, rfl⟩

lemma symm_diag (x y : X) : M.S x x y = M.S y y x := by
  have h1 : M.S x x y ≤ M.S x x x + M.S x x x + M.S y y x := M.tri x x y x
  have h2 : M.S y y x ≤ M.S y y y + M.S y y y + M.S x x y := M.tri y y x y
  rw [M.diag_self x] at h1
  rw [M.diag_self y] at h2
  linarith

lemma tri_diag (x y z : X) : M.S x x z ≤ 2 * M.S x x y + M.S y y z := by
  have h := M.tri x x z y
  rw [M.symm_diag z y] at h
  linarith

lemma abs_sub_diag_le (x y z : X) : |M.S z z x - M.S z z y| ≤ 2 * M.S x x y := by
  rw [abs_sub_le_iff]
  constructor
  · have h1 : M.S x x z ≤ 2 * M.S x x y + M.S y y z := M.tri_diag x y z
    rw [M.symm_diag x z, M.symm_diag y z] at h1
    linarith
  · have h2 : M.S y y z ≤ 2 * M.S y y x + M.S x x z := M.tri_diag y x z
    rw [M.symm_diag y z, M.symm_diag y x, M.symm_diag x z] at h2
    linarith

lemma eq_of_diag_zero {x y : X} (h : M.S x x y = 0) : x = y :=
  ((M.zero_iff x x y).mp h).2

lemma diag_pos_of_ne {x y : X} (h : x ≠ y) : 0 < M.S x x y :=
  lt_of_le_of_ne (M.nonneg x x y) (fun h0 => h (M.eq_of_diag_zero h0.symm))

end SMetricSpace

/-- Sequence convergence in an S-metric space. -/
def SConvergesTo {X : Type*} (M : SMetricSpace X) (seq : ℕ → X) (u : X) : Prop :=
  ∀ ε > 0, ∃ N : ℕ, ∀ n ≥ N, M.S (seq n) (seq n) u < ε

/-- Cauchy sequences in an S-metric space. -/
def SIsCauchy {X : Type*} (M : SMetricSpace X) (seq : ℕ → X) : Prop :=
  ∀ ε > 0, ∃ N : ℕ, ∀ m ≥ N, ∀ n ≥ N, M.S (seq m) (seq m) (seq n) < ε

/-- Completeness of an S-metric space. -/
def SComplete {X : Type*} (M : SMetricSpace X) : Prop :=
  ∀ seq : ℕ → X, SIsCauchy M seq → ∃ u : X, SConvergesTo M seq u

/-- S-metric continuity of `T` at `u`. -/
def SContinuousAt {X : Type*} (M : SMetricSpace X) (T : X → X) (u : X) : Prop :=
  ∀ ε > 0, ∃ δ > 0, ∀ x : X, M.S x x u < δ → M.S (T x) (T x) (T u) < ε

/-- Punctured limit `lim_{x → u} f x = 0` in an S-metric space. -/
def STendstoZeroAt {X : Type*} (M : SMetricSpace X) (f : X → ℝ) (u : X) : Prop :=
  ∀ ε > 0, ∃ δ > 0, ∀ x : X, 0 < M.S x x u → M.S x x u < δ → |f x| < ε

/-- Orbit sequence `n ↦ T^[n] x₀`. -/
def orb {X : Type*} (T : X → X) (x₀ : X) : ℕ → X
  | 0 => x₀
  | n + 1 => T (orb T x₀ n)

lemma orb_succ {X : Type*} (T : X → X) (x₀ : X) (n : ℕ) :
    orb T x₀ (n + 1) = T (orb T x₀ n) := rfl

lemma antitone_le_of_step {α : ℕ → ℝ} (hstep : ∀ n, α (n + 1) ≤ α n) :
    ∀ m n, m ≤ n → α n ≤ α m := by
  intro m n hmn
  induction n with
  | zero =>
    have hm : m = 0 := Nat.eq_zero_of_le_zero hmn
    subst hm; exact le_rfl
  | succ k ih =>
    rcases Nat.eq_or_lt_of_le hmn with rfl | hlt
    · exact le_rfl
    · exact le_trans (hstep k) (ih (Nat.lt_succ_iff.mp hlt))

lemma antitone_sInf_props {α : ℕ → ℝ} (hnn : ∀ n, 0 ≤ α n) (hstep : ∀ n, α (n + 1) ≤ α n) :
    0 ≤ sInf (Set.range α) ∧ (∀ n, sInf (Set.range α) ≤ α n) ∧
      ∀ δ > 0, ∃ N : ℕ, ∀ n ≥ N, α n < sInf (Set.range α) + δ := by
  have hbdd : BddBelow (Set.range α) := ⟨0, fun y hy => by rcases hy with ⟨n, rfl⟩; exact hnn n⟩
  have hL_nn : 0 ≤ sInf (Set.range α) :=
    le_csInf (Set.range_nonempty α) (fun y hy => by rcases hy with ⟨n, rfl⟩; exact hnn n)
  have hL_le : ∀ n, sInf (Set.range α) ≤ α n := fun n => csInf_le hbdd ⟨n, rfl⟩
  have hlim : ∀ δ > 0, ∃ N : ℕ, ∀ n ≥ N, α n < sInf (Set.range α) + δ := by
    intro δ hδ
    obtain ⟨y, ⟨N, rfl⟩, hy⟩ := Real.lt_sInf_add_pos (Set.range_nonempty α) hδ
    exact ⟨N, fun n hn => lt_of_le_of_lt (antitone_le_of_step hstep N n hn) hy⟩
  exact ⟨hL_nn, hL_le, hlim⟩

/-- Shared non-circular Jachymski Cauchy argument for any S-metric control bounded by
`max S(x,x,y) (max (max S(x,x,Tx) S(y,y,Ty)) ((1/3)*(S(x,x,Ty)+S(y,y,Tx))))`. -/
lemma jachymski_cauchy_of_step_zero {X : Type*} (M : SMetricSpace X) (T : X → X)
    (Mctrl : X → X → ℝ) (φ : ℝ → ℝ)
    (hφ0 : φ 0 = 0) (hφ_lt : ∀ t > 0, φ t < t)
    (hM_nn : ∀ x y, 0 ≤ Mctrl x y)
    (hM_ub : ∀ x y, Mctrl x y ≤
      max (M.S x x y) (max (max (M.S x x (T x)) (M.S y y (T y)))
        ((1 / 3) * (M.S x x (T y) + M.S y y (T x)))))
    (hi : ∀ x y, M.S (T x) (T x) (T y) ≤ φ (Mctrl x y))
    (hii : ∀ ε > 0, ∃ δ > 0, ∀ x y, ε < Mctrl x y → Mctrl x y < ε + δ →
      M.S (T x) (T x) (T y) ≤ ε)
    (x₀ : X)
    (hα0 : ∀ δ > 0, ∃ k : ℕ, ∀ n ≥ k,
      M.S (orb T x₀ n) (orb T x₀ n) (orb T x₀ (n + 1)) < δ) :
    SIsCauchy M (orb T x₀) := by
  intro ε hε
  let seq := orb T x₀
  let α : ℕ → ℝ := fun n => M.S (seq n) (seq n) (seq (n + 1))
  let ε' : ℝ := ε / 6
  have hε' : 0 < ε' := div_pos hε (by norm_num)
  obtain ⟨δ₀, hδ₀, hδ₀_prop⟩ := hii ε' hε'
  let δ : ℝ := min δ₀ (ε' / 2)
  have hδ : 0 < δ := lt_min hδ₀ (by dsimp only [ε']; linarith)
  have hδ_le_δ₀ : δ ≤ δ₀ := min_le_left _ _
  have hδ_le_half : δ ≤ ε' / 2 := min_le_right _ _
  obtain ⟨k, hk⟩ := hα0 (δ / 4) (by linarith)
  have hind : ∀ n : ℕ, M.S (seq k) (seq k) (seq (k + n)) < ε' + δ / 2 := by
    intro n
    induction n with
    | zero =>
      rw [add_zero, M.diag_self]
      linarith
    | succ m ih =>
      let D := M.S (seq (k + 1)) (seq (k + 1)) (seq (k + m + 1))
      have hD_le : D ≤ ε' := by
        by_contra hnot
        have hD_gt : ε' < D := lt_of_not_ge hnot
        let A := M.S (seq k) (seq k) (seq (k + m))
        let B := max (α k) (α (k + m))
        let C := (1 / 3) * (M.S (seq k) (seq k) (seq (k + m + 1)) +
          M.S (seq (k + m)) (seq (k + m)) (seq (k + 1)))
        have hM_pos : 0 < Mctrl (seq k) (seq (k + m)) := by
          by_contra hM0
          have hM_eq0 : Mctrl (seq k) (seq (k + m)) = 0 :=
            le_antisymm (le_of_not_gt hM0) (hM_nn _ _)
          have hle0 : D ≤ φ 0 := by
            have h1 := hi (seq k) (seq (k + m))
            rw [hM_eq0] at h1
            exact h1
          rw [hφ0] at hle0
          linarith
        have hD_lt_M : D < Mctrl (seq k) (seq (k + m)) :=
          lt_of_le_of_lt (hi (seq k) (seq (k + m))) (hφ_lt _ hM_pos)
        have hM_le_max : Mctrl (seq k) (seq (k + m)) ≤ max A (max B C) := by
          simpa [A, B, C, α, seq, orb_succ] using hM_ub (seq k) (seq (k + m))
        have hB_lt : B < ε' := by
          have hk1 : α k < δ / 4 := hk k le_rfl
          have hk2 : α (k + m) < δ / 4 := hk (k + m) (Nat.le_add_right k m)
          have hk1' : α k < ε' := by linarith
          have hk2' : α (k + m) < ε' := by linarith
          exact max_lt hk1' hk2'
        have hC_lt_D : C < D := by
          have htri1 : M.S (seq k) (seq k) (seq (k + m + 1)) ≤ 2 * α k + D :=
            M.tri_diag (seq k) (seq (k + 1)) (seq (k + m + 1))
          have htri2 : M.S (seq (k + m)) (seq (k + m)) (seq (k + 1)) ≤ 2 * α k + A := by
            rw [M.symm_diag (seq (k + m)) (seq (k + 1))]
            have h0 := M.tri_diag (seq (k + 1)) (seq k) (seq (k + m))
            rw [M.symm_diag (seq (k + 1)) (seq k)] at h0
            exact h0
          have hk1 : α k < δ / 4 := hk k le_rfl
          have hA_lt : A < ε' + δ / 2 := ih
          have hC_ub : C ≤ (1 / 3) * (4 * α k + D + A) := by
            dsimp only [C]
            linarith
          by_contra hle_DC
          have hDC : D ≤ C := le_of_not_gt hle_DC
          linarith
        have hBC_lt : max B C < D := max_lt (lt_trans hB_lt hD_gt) hC_lt_D
        have hA_gt : D < A := by
          by_contra hle
          have hle' : A ≤ D := le_of_not_gt hle
          have hmax_le : max A (max B C) ≤ D := max_le hle' hBC_lt.le
          linarith
        have hmax_eq_A : max A (max B C) = A := max_eq_left (le_trans hBC_lt.le hA_gt.le)
        have hM_lt_upper : Mctrl (seq k) (seq (k + m)) < ε' + δ₀ := by
          rw [hmax_eq_A] at hM_le_max
          have hA_lt : A < ε' + δ / 2 := ih
          linarith
        have hM_gt_ε' : ε' < Mctrl (seq k) (seq (k + m)) := lt_trans hD_gt hD_lt_M
        have hD_fin := hδ₀_prop (seq k) (seq (k + m)) hM_gt_ε' hM_lt_upper
        change D ≤ ε' at hD_fin
        linarith
      have htri : M.S (seq k) (seq k) (seq (k + m + 1)) ≤ 2 * α k + D :=
        M.tri_diag (seq k) (seq (k + 1)) (seq (k + m + 1))
      have hk1 : α k < δ / 4 := hk k le_rfl
      change M.S (seq k) (seq k) (seq (k + (m + 1))) < ε' + δ / 2
      have hidx : k + (m + 1) = k + m + 1 := by omega
      rw [hidx]
      linarith
  refine ⟨k, fun p hp q hq => ?_⟩
  obtain ⟨np, rfl⟩ := Nat.exists_eq_add_of_le hp
  obtain ⟨nq, rfl⟩ := Nat.exists_eq_add_of_le hq
  have hp_lt := hind np
  have hq_lt := hind nq
  have htri : M.S (seq (k + np)) (seq (k + np)) (seq (k + nq)) ≤
      2 * M.S (seq (k + np)) (seq (k + np)) (seq k) + M.S (seq k) (seq k) (seq (k + nq)) :=
    M.tri_diag _ _ _
  rw [M.symm_diag (seq (k + np)) (seq k)] at htri
  dsimp only [seq] at htri hp_lt hq_lt
  have hsum : 2 * M.S (orb T x₀ k) (orb T x₀ k) (orb T x₀ (k + np)) +
      M.S (orb T x₀ k) (orb T x₀ k) (orb T x₀ (k + nq)) < 3 * (ε' + δ / 2) := by
    linarith
  have hbound : 3 * (ε' + δ / 2) ≤ ε := by
    dsimp only [ε'] at hδ_le_half ⊢
    linarith
  exact lt_of_le_of_lt htri (lt_of_lt_of_le hsum hbound)

/-- Standard non-metric-generated S-metric on `ℝ` from Example 1.4 (`arXiv:1910.12304v1`). -/
def realSMetricSpace : SMetricSpace ℝ where
  S x y z := |x - z| + |x + z - 2 * y|
  nonneg x y z := add_nonneg (abs_nonneg _) (abs_nonneg _)
  zero_iff x y z := by
    constructor
    · intro h
      have ha : |x - z| = 0 := by linarith [abs_nonneg (x - z), abs_nonneg (x + z - 2 * y)]
      have hb : |x + z - 2 * y| = 0 := by linarith [abs_nonneg (x - z), abs_nonneg (x + z - 2 * y)]
      have hxz : x = z := sub_eq_zero.mp (abs_eq_zero.mp ha)
      have hxy : x + z - 2 * y = 0 := abs_eq_zero.mp hb
      exact ⟨by linarith, by linarith⟩
    · rintro ⟨rfl, rfl⟩
      ring_nf; norm_num
  tri x y z a := by
    have h1 : |x - z| ≤ |x - a| + |z - a| := by
      calc
        |x - z| = |(x - a) - (z - a)| := by ring_nf
        _ ≤ |x - a| + |z - a| := abs_sub _ _
    have h2 : |x + z - 2 * y| ≤ |x - a| + |z - a| + 2 * |y - a| := by
      have hid : x + z - 2 * y = (x - a) + (z - a) - 2 * (y - a) := by ring
      rw [hid]
      calc
        |(x - a) + (z - a) - 2 * (y - a)|
          ≤ |(x - a) + (z - a)| + |2 * (y - a)| := abs_sub _ _
        _ ≤ (|x - a| + |z - a|) + |2 * (y - a)| := add_le_add (abs_add_le _ _) le_rfl
        _ = |x - a| + |z - a| + 2 * |y - a| := by rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
    have hxx : |x - a| + |x + a - 2 * x| = 2 * |x - a| := by
      have : x + a - 2 * x = -(x - a) := by ring
      rw [this, abs_neg]; ring
    have hyy : |y - a| + |y + a - 2 * y| = 2 * |y - a| := by
      have : y + a - 2 * y = -(y - a) := by ring
      rw [this, abs_neg]; ring
    have hzz : |z - a| + |z + a - 2 * z| = 2 * |z - a| := by
      have : z + a - 2 * z = -(z - a) := by ring
      rw [this, abs_neg]; ring
    linarith

lemma realSMetric_diag (x z : ℝ) : realSMetricSpace.S x x z = 2 * |x - z| := by
  change |x - z| + |x + z - 2 * x| = 2 * |x - z|
  have : x + z - 2 * x = -(x - z) := by ring
  rw [this, abs_neg]; ring

lemma realSMetric_cauchy_limit (seq : ℕ → ℝ) (hC : SIsCauchy realSMetricSpace seq) :
    ∃ u : ℝ, SConvergesTo realSMetricSpace seq u ∧
      ∀ a b : ℝ, (∀ n, a ≤ seq n ∧ seq n ≤ b) → a ≤ u ∧ u ≤ b := by
  obtain ⟨N₀, hN₀⟩ := hC 2 (by norm_num)
  have hbd_N₀ : ∀ n ≥ N₀, seq N₀ - 1 ≤ seq n ∧ seq n ≤ seq N₀ + 1 := by
    intro n hn
    have h := hN₀ n hn N₀ le_rfl
    rw [realSMetric_diag] at h
    have habs : |seq n - seq N₀| < 1 := by linarith
    rw [abs_sub_lt_iff] at habs
    exact ⟨by linarith, by linarith⟩
  let B : ℕ → ℝ := fun j => sInf (Set.range (fun m : ℕ => seq (N₀ + j + m)))
  have hB_bdd : ∀ j, BddBelow (Set.range (fun m : ℕ => seq (N₀ + j + m))) := fun j =>
    ⟨seq N₀ - 1, fun y hy => by
      rcases hy with ⟨m, rfl⟩
      exact (hbd_N₀ (N₀ + j + m) (by omega)).1⟩
  have hB_le : ∀ j, B j ≤ seq N₀ + 1 := fun j => by
    have hmem : seq (N₀ + j + 0) ∈ Set.range (fun m : ℕ => seq (N₀ + j + m)) := ⟨0, rfl⟩
    exact le_trans (csInf_le (hB_bdd j) hmem) (hbd_N₀ (N₀ + j + 0) (by omega)).2
  have hB_mono : ∀ {j₁ j₂ : ℕ}, j₁ ≤ j₂ → B j₁ ≤ B j₂ := by
    intro j₁ j₂ hj
    refine le_csInf (Set.range_nonempty _) fun y hy => ?_
    rcases hy with ⟨m, rfl⟩
    dsimp only
    have hm' : N₀ + j₂ + m = N₀ + j₁ + (j₂ - j₁ + m) := by omega
    rw [hm']
    exact csInf_le (hB_bdd j₁) ⟨j₂ - j₁ + m, rfl⟩
  let u : ℝ := sSup (Set.range B)
  have hu_bdd : BddAbove (Set.range B) :=
    ⟨seq N₀ + 1, fun y hy => by rcases hy with ⟨j, rfl⟩; exact hB_le j⟩
  have hconv : SConvergesTo realSMetricSpace seq u := by
    intro ε hε
    obtain ⟨N₁, hN₁⟩ := hC (ε / 2) (by linarith)
    let N := max N₀ N₁
    refine ⟨N, fun n hn => ?_⟩
    let j₀ := N - N₀
    have hNj₀ : N₀ + j₀ = N := by omega
    have hn_N₁ : n ≥ N₁ := le_trans (le_max_right N₀ N₁) hn
    have htail : ∀ m : ℕ, seq n - ε / 4 ≤ seq (N₀ + j₀ + m) ∧ seq (N₀ + j₀ + m) ≤ seq n + ε / 4 := by
      intro m
      have hm_N₁ : N₀ + j₀ + m ≥ N₁ := by omega
      have hc := hN₁ n hn_N₁ (N₀ + j₀ + m) hm_N₁
      rw [realSMetric_diag] at hc
      have habs : |seq n - seq (N₀ + j₀ + m)| < ε / 4 := by linarith
      rw [abs_sub_lt_iff] at habs
      exact ⟨by linarith, by linarith⟩
    have hBj₀_ge : seq n - ε / 4 ≤ B j₀ :=
      le_csInf (Set.range_nonempty _) fun y hy => by rcases hy with ⟨m, rfl⟩; exact (htail m).1
    have hu_ge : seq n - ε / 4 ≤ u := le_trans hBj₀_ge (le_csSup hu_bdd ⟨j₀, rfl⟩)
    have hB_all_le : ∀ j : ℕ, B j ≤ seq n + ε / 4 := by
      intro j
      let j' := max j j₀
      have h1 : B j ≤ B j' := hB_mono (le_max_left j j₀)
      have h2 : B j' ≤ seq (N₀ + j' + 0) := csInf_le (hB_bdd j') ⟨0, rfl⟩
      have hj'_N₁ : N₀ + j' + 0 ≥ N₁ := by omega
      have hc := hN₁ n hn_N₁ (N₀ + j' + 0) hj'_N₁
      rw [realSMetric_diag] at hc
      have habs : |seq n - seq (N₀ + j' + 0)| < ε / 4 := by linarith
      rw [abs_sub_lt_iff] at habs
      linarith
    have hu_le : u ≤ seq n + ε / 4 :=
      csSup_le (Set.range_nonempty _) fun y hy => by rcases hy with ⟨j, rfl⟩; exact hB_all_le j
    rw [realSMetric_diag]
    have habs : |seq n - u| ≤ ε / 4 := abs_sub_le_iff.mpr ⟨by linarith, by linarith⟩
    linarith
  have hab : ∀ a b : ℝ, (∀ n, a ≤ seq n ∧ seq n ≤ b) → a ≤ u ∧ u ≤ b := by
    intro a b hseq
    have hBa : a ≤ B 0 :=
      le_csInf (Set.range_nonempty _) fun y hy => by rcases hy with ⟨m, rfl⟩; exact (hseq _).1
    have hBb : ∀ j, B j ≤ b := fun j =>
      le_trans (csInf_le (hB_bdd j) ⟨0, rfl⟩) (hseq _).2
    exact ⟨le_trans hBa (le_csSup hu_bdd ⟨0, rfl⟩),
      csSup_le (Set.range_nonempty _) fun y hy => by rcases hy with ⟨j, rfl⟩; exact hBb j⟩
  exact ⟨u, hconv, hab⟩

lemma realSMetric_complete : SComplete realSMetricSpace := by
  intro seq hC
  obtain ⟨u, hconv, _⟩ := realSMetric_cauchy_limit seq hC
  exact ⟨u, hconv⟩

/-- Induced S-metric on a subtype `{x : X // P x}`. -/
def subtypeSMetric {X : Type*} (M : SMetricSpace X) (P : X → Prop) : SMetricSpace {x : X // P x} where
  S x y z := M.S x.1 y.1 z.1
  nonneg x y z := M.nonneg x.1 y.1 z.1
  zero_iff x y z := by
    rw [M.zero_iff]
    constructor
    · rintro ⟨h1, h2⟩; exact ⟨Subtype.ext h1, Subtype.ext h2⟩
    · rintro ⟨rfl, rfl⟩; exact ⟨rfl, rfl⟩
  tri x y z a := M.tri x.1 y.1 z.1 a.1

lemma icc02SMetric_complete : SComplete (subtypeSMetric realSMetricSpace (fun x => 0 ≤ x ∧ x ≤ 2)) := by
  intro seq hC
  obtain ⟨u, hconv, hab⟩ := realSMetric_cauchy_limit (fun n => (seq n).1) hC
  exact ⟨⟨u, hab 0 2 (fun n => (seq n).2)⟩, hconv⟩

/-! ## 2. Audit of Özgür–Taş's `MzS` Condition (Section 2 of arXiv:1910.12304v1) -/

/-- The Zamfirescu-inspired S-metric contractive expression `M_z^S` from `arXiv:1910.12304v1`. -/
def MzS {X : Type*} (M : SMetricSpace X) (T : X → X) (a b c : ℝ) (x y : X) : ℝ :=
  max (a * M.S x x y)
    (max ((b / 2) * (M.S x x (T x) + M.S y y (T y)))
         ((c / 2) * (M.S x x (T y) + M.S y y (T x))))

lemma MzS_nonneg {X : Type*} (M : SMetricSpace X) (T : X → X) {a b c : ℝ}
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (x y : X) : 0 ≤ MzS M T a b c x y := by
  unfold MzS
  have _ := hb; have _ := hc
  exact le_trans (mul_nonneg ha (M.nonneg x x y)) (le_max_left _ _)

lemma MzS_le_ctrl {X : Type*} (M : SMetricSpace X) (T : X → X) {a b c : ℝ}
    (ha : 0 ≤ a ∧ a < 1) (hb : 0 ≤ b ∧ b < 1) (hc : 0 ≤ c ∧ c ≤ 1 / 2) (x y : X) :
    MzS M T a b c x y ≤
      max (M.S x x y) (max (max (M.S x x (T x)) (M.S y y (T y)))
        ((1 / 3) * (M.S x x (T y) + M.S y y (T x)))) := by
  unfold MzS
  have h1 : a * M.S x x y ≤ M.S x x y := by nlinarith [M.nonneg x x y]
  have h2 : (b / 2) * (M.S x x (T x) + M.S y y (T y)) ≤
      max (M.S x x (T x)) (M.S y y (T y)) := by
    have hx := M.nonneg x x (T x)
    have hy := M.nonneg y y (T y)
    have hm1 : M.S x x (T x) ≤ max (M.S x x (T x)) (M.S y y (T y)) := le_max_left _ _
    have hm2 : M.S y y (T y) ≤ max (M.S x x (T x)) (M.S y y (T y)) := le_max_right _ _
    nlinarith [hb.1, hb.2]
  have h3 : (c / 2) * (M.S x x (T y) + M.S y y (T x)) ≤
      (1 / 3) * (M.S x x (T y) + M.S y y (T x)) := by
    have hs := add_nonneg (M.nonneg x x (T y)) (M.nonneg y y (T x))
    nlinarith [hc.1, hc.2]
  exact max_le (le_trans h1 (le_max_left _ _))
    (max_le (le_trans h2 (le_trans (le_max_left _ _) (le_max_right _ _)))
      (le_trans h3 (le_trans (le_max_right _ _) (le_max_right _ _))))

/-- **Theorem 2.1 (Repaired Existence & Uniqueness)**:
Supplying `φ 0 = 0` and repairing the Jachymski Cauchy step yields a unique fixed point under
Conditions `(i)` and `(ii)` of Theorem 2.1 in any nonempty complete S-metric space. -/
theorem thm1_fixed_point {X : Type*} [Nonempty X] (M : SMetricSpace X) (hcomp : SComplete M)
    (T : X → X) {a b c : ℝ} (ha : 0 ≤ a ∧ a < 1) (hb : 0 ≤ b ∧ b < 1) (hc : 0 ≤ c ∧ c ≤ 1 / 2)
    (φ : ℝ → ℝ) (hφ0 : φ 0 = 0) (_hφ_nn : ∀ t ≥ 0, 0 ≤ φ t) (hφ_lt : ∀ t > 0, φ t < t)
    (hi : ∀ x y, M.S (T x) (T x) (T y) ≤ φ (MzS M T a b c x y))
    (hii : ∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS M T a b c x y → MzS M T a b c x y < ε + δ →
      M.S (T x) (T x) (T y) ≤ ε) :
    ∃! u : X, T u = u := by
  have hS_lt_MzS : ∀ x y, 0 < MzS M T a b c x y → M.S (T x) (T x) (T y) < MzS M T a b c x y :=
    fun x y hpos => lt_of_le_of_lt (hi x y) (hφ_lt _ hpos)
  have hS_le_MzS : ∀ x y, M.S (T x) (T x) (T y) ≤ MzS M T a b c x y := by
    intro x y
    rcases eq_or_lt_of_le (MzS_nonneg M T ha.1 hb.1 hc.1 x y) with h0 | hpos
    · have hle : M.S (T x) (T x) (T y) ≤ φ 0 := by
        have h1 := hi x y
        rw [← h0] at h1
        exact h1
      rw [hφ0] at hle
      linarith
    · exact (hS_lt_MzS x y hpos).le
  have hunique : ∀ u v, T u = u → T v = v → u = v := by
    intro u v hu hv
    by_contra hne
    have hD_pos : 0 < M.S u u v := M.diag_pos_of_ne hne
    have hM_eq : MzS M T a b c u v = max a c * M.S u u v := by
      unfold MzS
      rw [hu, hv, M.diag_self u, M.diag_self v, add_zero, mul_zero, M.symm_diag v u]
      have hc2 : (c / 2) * (M.S u u v + M.S u u v) = c * M.S u u v := by ring
      rw [hc2, max_eq_right (mul_nonneg hc.1 hD_pos.le), ← max_mul_of_nonneg _ _ hD_pos.le]
    have hle : M.S u u v ≤ φ (max a c * M.S u u v) := by
      have h1 := hi u v
      rw [hu, hv, hM_eq] at h1
      exact h1
    rcases eq_or_lt_of_le (le_max_iff.mpr (Or.inl ha.1) : 0 ≤ max a c) with h0 | hmac
    · rw [← h0, zero_mul, hφ0] at hle
      linarith
    · have hlt := lt_of_le_of_lt hle (hφ_lt _ (mul_pos hmac hD_pos))
      have hmax_lt : max a c < 1 := max_lt ha.2 (by linarith [hc.2])
      nlinarith
  have hex : ∃ u : X, T u = u := by
    obtain ⟨x₀⟩ := ‹Nonempty X›
    let seq : ℕ → X := orb T x₀
    let α : ℕ → ℝ := fun n => M.S (seq n) (seq n) (seq (n + 1))
    by_cases hhit : ∃ n : ℕ, T (seq n) = seq n
    · obtain ⟨n, hn⟩ := hhit
      exact ⟨seq n, hn⟩
    · push Not at hhit
      have hα_pos : ∀ n, 0 < α n := fun n => M.diag_pos_of_ne (fun h => hhit n h.symm)
      have hα_dec : ∀ n, α (n + 1) < α n := by
        intro n
        have hstep_pos : 0 < α n := hα_pos n
        rcases eq_or_lt_of_le (MzS_nonneg M T ha.1 hb.1 hc.1 (seq n) (seq (n + 1))) with h0 | hMpos
        · have hle : α (n + 1) ≤ φ 0 := by
            have h1 := hi (seq n) (seq (n + 1))
            rw [← h0] at h1
            exact h1
          rw [hφ0] at hle
          linarith
        · have hlt : α (n + 1) < MzS M T a b c (seq n) (seq (n + 1)) := by
            simpa [α, seq, orb_succ] using hS_lt_MzS (seq n) (seq (n + 1)) hMpos
          have htri : M.S (seq n) (seq n) (seq (n + 2)) ≤ 2 * α n + α (n + 1) :=
            M.tri_diag (seq n) (seq (n + 1)) (seq (n + 2))
          have hself : M.S (seq (n + 1)) (seq (n + 1)) (seq (n + 1)) = 0 := M.diag_self _
          unfold MzS at hlt
          dsimp only [seq] at hlt
          simp only [← orb_succ T x₀] at hlt
          change α (n + 1) < max (a * α n)
            (max ((b / 2) * (α n + α (n + 1)))
              ((c / 2) * (M.S (seq n) (seq n) (seq (n + 2)) +
                M.S (seq (n + 1)) (seq (n + 1)) (seq (n + 1))))) at hlt
          rw [hself, add_zero] at hlt
          rcases lt_max_iff.mp hlt with h1 | h2
          · nlinarith [ha.1, ha.2]
          · rcases lt_max_iff.mp h2 with h2a | h2b
            · have hnn : 0 ≤ α (n + 1) := (hα_pos (n + 1)).le
              nlinarith [hb.1, hb.2]
            · have hnn : 0 ≤ α (n + 1) := (hα_pos (n + 1)).le
              have hcb : (c / 2) * M.S (seq n) (seq n) (seq (n + 2)) ≤
                  (c / 2) * (2 * α n + α (n + 1)) :=
                mul_le_mul_of_nonneg_left htri (by linarith [hc.1])
              nlinarith [hc.1, hc.2]
      have hα_nn : ∀ n, 0 ≤ α n := fun n => (hα_pos n).le
      have hα_dec_le : ∀ n, α (n + 1) ≤ α n := fun n => (hα_dec n).le
      let L := sInf (Set.range α)
      obtain ⟨hL_nn, hL_le, hL_lim⟩ := antitone_sInf_props hα_nn hα_dec_le
      have hL0 : L = 0 := by
        by_contra hL_ne
        have hL_pos : 0 < L := lt_of_le_of_ne hL_nn (Ne.symm hL_ne)
        obtain ⟨δ, hδ, hδ_prop⟩ := hii L hL_pos
        obtain ⟨k, hk⟩ := hL_lim δ hδ
        have hαk : α k < L + δ := hk k le_rfl
        have htri : M.S (seq k) (seq k) (seq (k + 2)) ≤ 2 * α k + α (k + 1) :=
          M.tri_diag (seq k) (seq (k + 1)) (seq (k + 2))
        have hM_le : MzS M T a b c (seq k) (seq (k + 1)) < L + δ := by
          unfold MzS
          dsimp only [seq]
          simp only [← orb_succ T x₀]
          rw [M.diag_self (seq (k + 1)), add_zero]
          have h1 : a * α k < L + δ := by nlinarith [ha.1, ha.2, hα_pos k]
          have h2 : (b / 2) * (α k + α (k + 1)) < L + δ := by
            have := hα_dec k
            nlinarith [hb.1, hb.2, hα_pos (k + 1)]
          have h3 : (c / 2) * M.S (seq k) (seq k) (seq (k + 2)) < L + δ := by
            have := hα_dec k
            have hnn3 : (c / 2) * M.S (seq k) (seq k) (seq (k + 2)) ≤
                (c / 2) * (2 * α k + α (k + 1)) :=
              mul_le_mul_of_nonneg_left htri (by linarith [hc.1])
            nlinarith [hc.1, hc.2, hα_pos (k + 1)]
          exact max_lt h1 (max_lt h2 h3)
        have hle_L : α (k + 1) ≤ L := by
          have hM_ge : α (k + 1) ≤ MzS M T a b c (seq k) (seq (k + 1)) := by
            simpa [α, seq, orb_succ] using hS_le_MzS (seq k) (seq (k + 1))
          rcases le_or_gt (MzS M T a b c (seq k) (seq (k + 1))) L with hle | hgt
          · exact le_trans hM_ge hle
          · simpa [α, seq, orb_succ] using hδ_prop (seq k) (seq (k + 1)) hgt hM_le
        have hbad : α (k + 2) < L := lt_of_lt_of_le (hα_dec (k + 1)) hle_L
        linarith [hL_le (k + 2)]
      have hα0 : ∀ δ > 0, ∃ k : ℕ, ∀ n ≥ k, α n < δ := by
        intro δ hδ
        have h := hL_lim δ hδ
        change ∃ k, ∀ n ≥ k, α n < L + δ at h
        simpa [hL0] using h
      have hCauchy : SIsCauchy M seq :=
        jachymski_cauchy_of_step_zero M T (MzS M T a b c) φ hφ0 hφ_lt
          (MzS_nonneg M T ha.1 hb.1 hc.1) (MzS_le_ctrl M T ha hb hc) hi hii x₀ hα0
      obtain ⟨u, hu_conv⟩ := hcomp seq hCauchy
      refine ⟨u, ?_⟩
      by_contra hne
      have hD_pos : 0 < M.S (T u) (T u) u := M.diag_pos_of_ne hne
      let D := M.S (T u) (T u) u
      have hD_symm : M.S u u (T u) = D := M.symm_diag u (T u)
      obtain ⟨N, hN⟩ := hu_conv (D / 10) (by linarith)
      have hNu : M.S (seq N) (seq N) u < D / 10 := hN N le_rfl
      have hN1u : M.S (seq (N + 1)) (seq (N + 1)) u < D / 10 := hN (N + 1) (Nat.le_succ N)
      have hαN : α N < 3 * (D / 10) := by
        have htri := M.tri_diag (seq N) u (seq (N + 1))
        rw [M.symm_diag u (seq (N + 1))] at htri
        change α N ≤ 2 * M.S (seq N) (seq N) u + M.S (seq (N + 1)) (seq (N + 1)) u at htri
        linarith
      have hSN_Tu : M.S (seq N) (seq N) (T u) < 2 * (D / 10) + D := by
        have htri := M.tri_diag (seq N) u (T u)
        rw [hD_symm] at htri
        linarith
      have hSTu_lower : 8 * (D / 10) < M.S (T u) (T u) (T (seq N)) := by
        have hsub := M.abs_sub_diag_le (seq (N + 1)) u (T u)
        rw [abs_sub_le_iff] at hsub
        have h1 : M.S (T u) (T u) u - M.S (T u) (T u) (seq (N + 1)) ≤ 2 * M.S (seq (N + 1)) (seq (N + 1)) u :=
          hsub.2
        change D - M.S (T u) (T u) (T (seq N)) ≤ 2 * M.S (seq (N + 1)) (seq (N + 1)) u at h1
        linarith
      have hM_upper : MzS M T a b c u (seq N) ≤ 65 * (D / 100) := by
        unfold MzS
        change max (a * M.S u u (seq N))
          (max ((b / 2) * (M.S u u (T u) + α N))
               ((c / 2) * (M.S u u (seq (N + 1)) + M.S (seq N) (seq N) (T u)))) ≤ 65 * (D / 100)
        rw [M.symm_diag u (seq N), M.symm_diag u (seq (N + 1)), hD_symm]
        have hm1 : a * M.S (seq N) (seq N) u ≤ 65 * (D / 100) := by
          have := M.nonneg (seq N) (seq N) u
          nlinarith [ha.1, ha.2]
        have hm2 : (b / 2) * (D + α N) ≤ 65 * (D / 100) := by
          have := hα_nn N
          nlinarith [hb.1, hb.2]
        have hm3 : (c / 2) * (M.S (seq (N + 1)) (seq (N + 1)) u + M.S (seq N) (seq N) (T u)) ≤
            65 * (D / 100) := by
          have hnn1 := M.nonneg (seq (N + 1)) (seq (N + 1)) u
          have hnn2 := M.nonneg (seq N) (seq N) (T u)
          nlinarith [hc.1, hc.2]
        exact max_le hm1 (max_le hm2 hm3)
      have hle_M := hS_le_MzS u (seq N)
      linarith
  obtain ⟨u, hu⟩ := hex
  exact ⟨u, hu, fun v hv => hunique v u hv hu⟩

/-- **Structural Obstruction to Özgür–Taş's Theorem 2.1**:
Assuming `φ 0 = 0` (or `0 < a ∨ 0 < c`), Condition `(i)` of Theorem 2.1 forces the Lipschitz bound
`S(Tx, Tx, u) ≤ K * S(x, x, u)` with `K < 2` at any fixed point `u`. Hence `T` is *automatically
continuous* at `u` and `M_z^S(x, u) → 0` always holds. -/
theorem thm1_forces_continuity {X : Type*} (M : SMetricSpace X) (T : X → X) {a b c : ℝ}
    (ha : 0 ≤ a ∧ a < 1) (hb : 0 ≤ b ∧ b < 1) (hc : 0 ≤ c ∧ c ≤ 1 / 2)
    (φ : ℝ → ℝ) (hφ_lt : ∀ t > 0, φ t < t) (h0_or : φ 0 = 0 ∨ 0 < a ∨ 0 < c)
    (hi : ∀ x y, M.S (T x) (T x) (T y) ≤ φ (MzS M T a b c x y))
    {u : X} (hu : T u = u) :
    (∃ K : ℝ, 0 ≤ K ∧ K < 2 ∧ ∀ x : X, M.S (T x) (T x) u ≤ K * M.S x x u) ∧
      SContinuousAt M T u ∧ STendstoZeroAt M (fun x => MzS M T a b c x u) u := by
  let K : ℝ := max a (max (2 * b / (2 - b)) (c / (2 - c)))
  have hb_den : 0 < 2 - b := by linarith [hb.2]
  have hc_den : 0 < 2 - c := by linarith [hc.2]
  have hK_nn : 0 ≤ K := le_trans ha.1 (le_max_left _ _)
  have hb_lt2 : 2 * b / (2 - b) < 2 := by
    rw [div_lt_iff₀ hb_den]
    linarith [hb.2]
  have hc_lt2 : c / (2 - c) < 2 := by
    rw [div_lt_iff₀ hc_den]
    linarith [hc.2]
  have hK_lt2 : K < 2 := max_lt (by linarith [ha.2]) (max_lt hb_lt2 hc_lt2)
  have hbound : ∀ x : X, M.S (T x) (T x) u ≤ K * M.S x x u := by
    intro x
    let r := M.S x x u
    let y := M.S (T x) (T x) u
    have hr_nn : 0 ≤ r := M.nonneg _ _ _
    have hy_nn : 0 ≤ y := M.nonneg _ _ _
    rcases eq_or_lt_of_le (MzS_nonneg M T ha.1 hb.1 hc.1 x u) with hM0 | hMpos
    · rcases h0_or with hφ0 | ha0 | hc0
      · have hle : y ≤ φ 0 := by
          have h1 := hi x u
          rw [hu, ← hM0] at h1
          exact h1
        rw [hφ0] at hle
        exact le_trans hle (mul_nonneg hK_nn hr_nn)
      · have har : a * r ≤ 0 := by
          have h1 : a * r ≤ MzS M T a b c x u := le_max_left _ _
          linarith
        have hr0 : r = 0 := by nlinarith
        have hxu : x = u := M.eq_of_diag_zero hr0
        subst hxu
        simp only [hu, M.diag_self]
        exact mul_nonneg hK_nn (le_refl 0)
      · have hcr : (c / 2) * (r + y) ≤ 0 := by
          have h1 : (c / 2) * (M.S x x (T u) + M.S u u (T x)) ≤ MzS M T a b c x u :=
            le_trans (le_max_right _ _) (le_max_right _ _)
          rw [hu, M.symm_diag u (T x)] at h1
          linarith
        have hy0 : y = 0 := by nlinarith
        change y ≤ K * r
        rw [hy0]
        exact mul_nonneg hK_nn hr_nn
    · have hlt : y < MzS M T a b c x u := by
        have h1 := hi x u
        rw [hu] at h1
        exact lt_of_le_of_lt h1 (hφ_lt _ hMpos)
      unfold MzS at hlt
      rw [hu, M.diag_self u, add_zero, M.symm_diag u (T x)] at hlt
      rcases lt_max_iff.mp hlt with h1 | h2
      · have haK : a ≤ K := le_max_left _ _
        exact le_trans h1.le (mul_le_mul_of_nonneg_right haK hr_nn)
      · rcases lt_max_iff.mp h2 with h2a | h2b
        · have htri : M.S x x (T x) ≤ 2 * r + y := by
            have := M.tri_diag x u (T x)
            rw [M.symm_diag u (T x)] at this
            exact this
          have h2b_lt : (2 - b) * y < 2 * b * r := by
            have : y < (b / 2) * (2 * r + y) :=
              lt_of_lt_of_le h2a (mul_le_mul_of_nonneg_left htri (by linarith [hb.1]))
            linarith
          have hy_lt_div : y < (2 * b / (2 - b)) * r := by
            rw [← mul_div_right_comm]
            exact (lt_div_iff₀ hb_den).mpr (by linarith)
          have hbK : 2 * b / (2 - b) ≤ K := le_trans (le_max_left _ _) (le_max_right _ _)
          exact le_trans hy_lt_div.le (mul_le_mul_of_nonneg_right hbK hr_nn)
        · have h2c_lt : (2 - c) * y < c * r := by linarith
          have hy_lt_div : y < (c / (2 - c)) * r := by
            rw [← mul_div_right_comm]
            exact (lt_div_iff₀ hc_den).mpr (by linarith)
          have hcK : c / (2 - c) ≤ K := le_trans (le_max_right _ _) (le_max_right _ _)
          exact le_trans hy_lt_div.le (mul_le_mul_of_nonneg_right hcK hr_nn)
  have hcont : SContinuousAt M T u := by
    intro ε hε
    refine ⟨ε / 2, by linarith, fun x hx => ?_⟩
    rw [hu]
    have h1 := hbound x
    have hnn := M.nonneg x x u
    nlinarith
  have hMzS_zero : STendstoZeroAt M (fun x => MzS M T a b c x u) u := by
    intro ε hε
    refine ⟨ε / 2, by linarith, fun x _ hx => ?_⟩
    have hM_nn := MzS_nonneg M T ha.1 hb.1 hc.1 x u
    have htri : M.S x x (T x) ≤ 2 * M.S x x u + M.S (T x) (T x) u := by
      have := M.tri_diag x u (T x)
      rw [M.symm_diag u (T x)] at this
      exact this
    have hb_x : M.S (T x) (T x) u ≤ 2 * M.S x x u := by
      have := hbound x
      have hnn := M.nonneg x x u
      nlinarith
    have hM_ub : MzS M T a b c x u ≤ 2 * M.S x x u := by
      unfold MzS
      rw [hu, M.diag_self u, add_zero, M.symm_diag u (T x)]
      have hnn := M.nonneg x x u
      have hm1 : a * M.S x x u ≤ 2 * M.S x x u := by nlinarith [ha.1, ha.2]
      have hm2 : (b / 2) * M.S x x (T x) ≤ 2 * M.S x x u := by nlinarith [hb.1, hb.2]
      have hm3 : (c / 2) * (M.S x x u + M.S (T x) (T x) u) ≤ 2 * M.S x x u := by
        nlinarith [hc.1, hc.2]
      exact max_le hm1 (max_le hm2 hm3)
    rw [abs_of_nonneg hM_nn]
    linarith
  exact ⟨⟨K, hK_nn, hK_lt2, hbound⟩, hcont, hMzS_zero⟩

/-- **Necessity of `φ 0 = 0` in Theorem 2.1**:
If `φ : ℝ → ℝ` only satisfies `0 ≤ φ t` and `∀ t > 0, φ t < t` (with `φ 0` unconstrained), then
with `a = b = c = 0` (allowed by `a, b ∈ [0, 1), c ∈ [0, 1/2]`):
(1) fixed-point existence fails (`Bool`, `T = not`);
(2) fixed-point uniqueness fails (`Bool`, `T = id`);
(3) the continuity equivalence fails on `(ℝ, realSMetricSpace)`. -/
theorem thm1_fails_without_phi_zero :
    let φ : ℝ → ℝ := fun t => if t ≤ 0 then 4 else t / 2
    (∀ t ≥ 0, 0 ≤ φ t) ∧ (∀ t > 0, φ t < t) ∧
    (∃ (X : Type) (_ : Nonempty X) (M : SMetricSpace X) (T : X → X),
      SComplete M ∧
      (∀ x y, M.S (T x) (T x) (T y) ≤ φ (MzS M T 0 0 0 x y)) ∧
      (∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS M T 0 0 0 x y → MzS M T 0 0 0 x y < ε + δ →
        M.S (T x) (T x) (T y) ≤ ε) ∧
      (¬ ∃ u : X, T u = u)) ∧
    (∃ (X : Type) (_ : Nonempty X) (M : SMetricSpace X) (T : X → X),
      SComplete M ∧
      (∀ x y, M.S (T x) (T x) (T y) ≤ φ (MzS M T 0 0 0 x y)) ∧
      (∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS M T 0 0 0 x y → MzS M T 0 0 0 x y < ε + δ →
        M.S (T x) (T x) (T y) ≤ ε) ∧
      (∃ u v : X, u ≠ v ∧ T u = u ∧ T v = v)) ∧
    (∃ T : ℝ → ℝ,
      (∀ x y, realSMetricSpace.S (T x) (T x) (T y) ≤ φ (MzS realSMetricSpace T 0 0 0 x y)) ∧
      (∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS realSMetricSpace T 0 0 0 x y →
        MzS realSMetricSpace T 0 0 0 x y < ε + δ → realSMetricSpace.S (T x) (T x) (T y) ≤ ε) ∧
      (∃! u : ℝ, T u = u) ∧
      ¬ SContinuousAt realSMetricSpace T 0 ∧
      STendstoZeroAt realSMetricSpace (fun x => MzS realSMetricSpace T 0 0 0 x 0) 0) := by
  intro φ
  have hφ_nn : ∀ t ≥ 0, 0 ≤ φ t := fun t _ => by dsimp only [φ]; split_ifs <;> linarith
  have hφ_lt : ∀ t > 0, φ t < t := fun t ht => by
    dsimp only [φ]
    rw [if_neg (not_le_of_gt ht)]
    linarith
  let discS : SMetricSpace Bool :=
    { S := fun x y z => if x = y ∧ y = z then 0 else 1
      nonneg := fun x y z => by split_ifs <;> norm_num
      zero_iff := fun x y z => by split_ifs with h <;> simp [h]
      tri := fun x y z a => by
        by_cases hxyz : x = y ∧ y = z
        · rcases hxyz with ⟨rfl, rfl⟩
          simp only [and_self, ↓reduceIte]
          split_ifs <;> norm_num
        · have hne : ¬ (x = a ∧ y = a ∧ z = a) := fun ⟨hx, hy, hz⟩ =>
            hxyz ⟨hx.trans hy.symm, hy.trans hz.symm⟩
          simp only [if_neg hxyz]
          by_cases hxa : x = a
          · by_cases hya : y = a
            · have hza : z ≠ a := fun h => hne ⟨hxa, hya, h⟩
              simp [hxa, hya, hza]
            · simp [hya]
              split_ifs <;> norm_num
          · simp [hxa]
            split_ifs <;> norm_num }
  have hdisc_comp : SComplete discS := by
    intro seq hC
    obtain ⟨N, hN⟩ := hC (1 / 2) (by norm_num)
    refine ⟨seq N, fun ε hε => ⟨N, fun n hn => ?_⟩⟩
    have h := hN n hn N le_rfl
    have heq : seq n = seq N := by
      by_contra hne
      have : discS.S (seq n) (seq n) (seq N) = 1 := by simp [discS, hne]
      linarith
    rw [heq, discS.diag_self]
    exact hε
  have hex_fail : ∃ (X : Type) (_ : Nonempty X) (M : SMetricSpace X) (T : X → X),
      SComplete M ∧
      (∀ x y, M.S (T x) (T x) (T y) ≤ φ (MzS M T 0 0 0 x y)) ∧
      (∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS M T 0 0 0 x y → MzS M T 0 0 0 x y < ε + δ →
        M.S (T x) (T x) (T y) ≤ ε) ∧
      (¬ ∃ u : X, T u = u) := by
    refine ⟨Bool, ⟨false⟩, discS, Bool.not, hdisc_comp, ?_, ?_, ?_⟩
    · intro x y
      simp only [MzS, zero_mul, zero_div, max_self, φ, le_refl, ↓reduceIte]
      dsimp only [discS]
      split_ifs <;> norm_num
    · intro ε _
      refine ⟨1, one_pos, fun x y h1 _ => ?_⟩
      simp [MzS] at h1
      linarith
    · rintro ⟨u, hu⟩
      cases u <;> simp at hu
  have huniq_fail : ∃ (X : Type) (_ : Nonempty X) (M : SMetricSpace X) (T : X → X),
      SComplete M ∧
      (∀ x y, M.S (T x) (T x) (T y) ≤ φ (MzS M T 0 0 0 x y)) ∧
      (∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS M T 0 0 0 x y → MzS M T 0 0 0 x y < ε + δ →
        M.S (T x) (T x) (T y) ≤ ε) ∧
      (∃ u v : X, u ≠ v ∧ T u = u ∧ T v = v) := by
    refine ⟨Bool, ⟨false⟩, discS, id, hdisc_comp, ?_, ?_, ⟨false, true, by decide, rfl, rfl⟩⟩
    · intro x y
      simp only [MzS, zero_mul, zero_div, max_self, φ, le_refl, ↓reduceIte]
      dsimp only [discS]
      split_ifs <;> norm_num
    · intro ε _
      refine ⟨1, one_pos, fun x y h1 _ => ?_⟩
      simp [MzS] at h1
      linarith
  have hiff_fail : ∃ T : ℝ → ℝ,
      (∀ x y, realSMetricSpace.S (T x) (T x) (T y) ≤ φ (MzS realSMetricSpace T 0 0 0 x y)) ∧
      (∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS realSMetricSpace T 0 0 0 x y →
        MzS realSMetricSpace T 0 0 0 x y < ε + δ → realSMetricSpace.S (T x) (T x) (T y) ≤ ε) ∧
      (∃! u : ℝ, T u = u) ∧
      ¬ SContinuousAt realSMetricSpace T 0 ∧
      STendstoZeroAt realSMetricSpace (fun x => MzS realSMetricSpace T 0 0 0 x 0) 0 := by
    let T : ℝ → ℝ := fun x => if x = 0 then 0 else if x < 0 then 1 else -1
    refine ⟨T, ?_, ?_, ⟨0, by simp [T], ?_⟩, ?_, ?_⟩
    · intro x y
      simp only [MzS, zero_mul, zero_div, max_self, φ, le_refl, ↓reduceIte]
      rw [realSMetric_diag]
      dsimp only [T]
      split_ifs <;> norm_num
    · intro ε _
      refine ⟨1, one_pos, fun x y h1 _ => ?_⟩
      simp [MzS] at h1
      linarith
    · intro y hy
      dsimp only [T] at hy
      split_ifs at hy with h0 hneg
      · exact h0
      · linarith
      · have hpos : 0 < y := lt_of_le_of_ne (le_of_not_gt hneg) (Ne.symm h0)
        linarith
    · intro hcont
      obtain ⟨δ, hδ, hx⟩ := hcont 1 one_pos
      have hx0 : δ / 4 ≠ 0 := by linarith
      have hxpos : 0 < δ / 4 := by linarith
      have hx_dist : realSMetricSpace.S (δ / 4) (δ / 4) 0 < δ := by
        rw [realSMetric_diag, sub_zero, abs_of_pos hxpos]
        linarith
      have hbad := hx (δ / 4) hx_dist
      rw [realSMetric_diag] at hbad
      have hTx : T (δ / 4) = -1 := by
        dsimp only [T]
        rw [if_neg hx0, if_neg (not_lt_of_gt hxpos)]
      have hT0 : T 0 = 0 := by simp [T]
      rw [hTx, hT0] at hbad
      norm_num at hbad
    · intro ε hε
      refine ⟨1, one_pos, fun x _ _ => ?_⟩
      simpa [MzS] using hε
  exact ⟨hφ_nn, hφ_lt, hex_fail, huniq_fail, hiff_fail⟩

/-- **Verification of Example 2.2 in arXiv:1910.12304v1**:
On the finite discrete set `X = {0, 2, 4, 8}`, `T` satisfies Theorem 2.1 with `u = 4`, yet `4` is an
isolated point so `T` is continuous at `4`. Extending `T x = if x ≤ 4 then 4 else 2` to `ℝ` violates
Condition `(i)` at `x = 9/2, y = 4`. -/
theorem example2_2_discrete_vs_real :
    let P : ℝ → Prop := fun x => x = 0 ∨ x = 2 ∨ x = 4 ∨ x = 8
    let Mdisc := subtypeSMetric realSMetricSpace P
    let Tdisc : {x : ℝ // P x} → {x : ℝ // P x} :=
      fun x => if x.1 ≤ 4 then ⟨4, Or.inr (Or.inr (Or.inl rfl))⟩
               else ⟨2, Or.inr (Or.inl rfl)⟩
    let φ : ℝ → ℝ := fun t => if t < 6 then t / 2 else 5
    (φ 0 = 0 ∧ (∀ t > 0, φ t < t)) ∧
    (∀ x y, Mdisc.S (Tdisc x) (Tdisc x) (Tdisc y) ≤ φ (MzS Mdisc Tdisc (3 / 4) 0 0 x y)) ∧
    SContinuousAt Mdisc Tdisc ⟨4, Or.inr (Or.inr (Or.inl rfl))⟩ ∧
    (let Treal : ℝ → ℝ := fun x => if x ≤ 4 then 4 else 2
     realSMetricSpace.S (Treal (9 / 2)) (Treal (9 / 2)) (Treal 4) >
       MzS realSMetricSpace Treal (3 / 4) 0 0 (9 / 2) 4) := by
  intro P Mdisc Tdisc φ
  have hφ : φ 0 = 0 ∧ (∀ t > 0, φ t < t) := by
    refine ⟨by simp [φ], fun t ht => ?_⟩
    dsimp only [φ]
    split_ifs <;> linarith
  have hcond : ∀ x y, Mdisc.S (Tdisc x) (Tdisc x) (Tdisc y) ≤ φ (MzS Mdisc Tdisc (3 / 4) 0 0 x y) := by
    intro ⟨x, hx⟩ ⟨y, hy⟩
    unfold MzS
    change realSMetricSpace.S (Tdisc ⟨x, hx⟩).1 (Tdisc ⟨x, hx⟩).1 (Tdisc ⟨y, hy⟩).1 ≤
      φ (max ((3 / 4) * realSMetricSpace.S x x y)
        (max ((0 / 2) * _) ((0 / 2) * _)))
    simp only [zero_div, zero_mul, max_self, realSMetric_diag]
    rw [max_eq_left (mul_nonneg (by norm_num) (mul_nonneg (by norm_num) (abs_nonneg _)))]
    rcases hx with rfl | rfl | rfl | rfl <;> rcases hy with rfl | rfl | rfl | rfl <;>
      norm_num [Tdisc, φ]
  have hcont : SContinuousAt Mdisc Tdisc ⟨4, Or.inr (Or.inr (Or.inl rfl))⟩ := by
    intro ε hε
    refine ⟨1, one_pos, fun ⟨x, hx⟩ hdist => ?_⟩
    change realSMetricSpace.S x x 4 < 1 at hdist
    rw [realSMetric_diag] at hdist
    have hx4 : x = 4 := by
      rcases hx with rfl | rfl | rfl | rfl
      · norm_num at hdist
      · norm_num at hdist
      · rfl
      · norm_num at hdist
    subst hx4
    simpa [Mdisc.diag_self] using hε
  have hfail_real :
      let Treal : ℝ → ℝ := fun x => if x ≤ 4 then 4 else 2
      realSMetricSpace.S (Treal (9 / 2)) (Treal (9 / 2)) (Treal 4) >
        MzS realSMetricSpace Treal (3 / 4) 0 0 (9 / 2) 4 := by
    intro Treal
    unfold MzS
    simp only [realSMetric_diag]
    norm_num [Treal]
  exact ⟨hφ, hcond, hcont, hfail_real⟩

/-- The power contractive expression `M_z^{S*}` from Theorem 2.4 (`arXiv:1910.12304v1`). -/
def MzS_power {X : Type*} (M : SMetricSpace X) (T : X → X) (m : ℕ) (a b c : ℝ) (x y : X) : ℝ :=
  MzS M (T^[m]) a b c x y

/-- **Disproof of Theorem 2.4 (`arXiv:1910.12304v1`)**:
With `m = 2`, `X = ℝ`, `a = 3/4 > 0`, `b = c = 0`, `φ t = t / 2` (satisfying `φ 0 = 0`), and
`T x = if 0 < x ∧ x < 1 then 1 else 0`, we have `T^[2] ≡ 0`. Thus all hypotheses of Theorem 2.4
hold, `u = 0` is the unique fixed point of `T`, and `lim_{x → 0} M_z^{S*}(x, 0) = 0`, YET `T` is
discontinuous at `0`, refuting the stated equivalence in Theorem 2.4. -/
theorem thm3_power_iff_false :
    let T : ℝ → ℝ := fun x => if 0 < x ∧ x < 1 then 1 else 0
    let φ : ℝ → ℝ := fun t => t / 2
    (φ 0 = 0 ∧ ∀ t > 0, φ t < t) ∧
    (∀ x y, realSMetricSpace.S (T^[2] x) (T^[2] x) (T^[2] y) ≤
      φ (MzS_power realSMetricSpace T 2 (3 / 4) 0 0 x y)) ∧
    (∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS_power realSMetricSpace T 2 (3 / 4) 0 0 x y →
      MzS_power realSMetricSpace T 2 (3 / 4) 0 0 x y < ε + δ →
      realSMetricSpace.S (T^[2] x) (T^[2] x) (T^[2] y) ≤ ε) ∧
    (∃! u : ℝ, T u = u) ∧
    STendstoZeroAt realSMetricSpace (fun x => MzS_power realSMetricSpace T 2 (3 / 4) 0 0 x 0) 0 ∧
    ¬ SContinuousAt realSMetricSpace T 0 := by
  intro T φ
  have hT2 : ∀ x : ℝ, T^[2] x = 0 := by
    intro x
    change T (T x) = 0
    dsimp only [T]
    split_ifs <;> linarith
  refine ⟨⟨by norm_num, fun t ht => by dsimp only [φ]; linarith⟩, ?_, ?_, ⟨0, by norm_num [T], ?_⟩, ?_, ?_⟩
  · intro x y
    rw [hT2 x, hT2 y, realSMetricSpace.diag_self]
    have hm : 0 ≤ MzS_power realSMetricSpace T 2 (3 / 4) 0 0 x y :=
      MzS_nonneg realSMetricSpace (T^[2]) (by norm_num) le_rfl le_rfl x y
    dsimp only [φ]
    linarith
  · intro ε hε
    refine ⟨1, one_pos, fun x y _ _ => ?_⟩
    rw [hT2 x, hT2 y, realSMetricSpace.diag_self]
    exact hε.le
  · intro y hy
    dsimp only [T] at hy
    split_ifs at hy <;> linarith
  · intro ε hε
    refine ⟨2 * ε / 3, by linarith, fun x _ hx => ?_⟩
    have hm : MzS_power realSMetricSpace T 2 (3 / 4) 0 0 x 0 =
        (3 / 4) * realSMetricSpace.S x x 0 := by
      unfold MzS_power MzS
      rw [hT2 x, hT2 0]
      simp only [realSMetric_diag]
      have h1 : 0 ≤ (3 / 4 : ℝ) * (2 * |x - 0|) := by positivity
      have h2 : (0 / 2 : ℝ) * (2 * |x - 0| + 2 * |0 - 0|) = 0 := by ring
      rw [h2, max_self, max_eq_left h1]
    have hnn : 0 ≤ MzS_power realSMetricSpace T 2 (3 / 4) 0 0 x 0 := by
      rw [hm]; exact mul_nonneg (by norm_num) (realSMetricSpace.nonneg x x 0)
    rw [abs_of_nonneg hnn, hm]
    rw [realSMetric_diag] at hx ⊢
    linarith
  · intro hcont
    obtain ⟨δ, hδ, hx⟩ := hcont 1 one_pos
    let x := min (δ / 4) (1 / 2)
    have hx_pos : 0 < x := lt_min (by linarith) (by norm_num)
    have hx_lt1 : x < 1 := lt_of_le_of_lt (min_le_right _ _) (by norm_num)
    have hx_lt_δ : realSMetricSpace.S x x 0 < δ := by
      rw [realSMetric_diag, sub_zero, abs_of_pos hx_pos]
      have : x ≤ δ / 4 := min_le_left _ _
      linarith
    have hbad := hx x hx_lt_δ
    rw [realSMetric_diag] at hbad
    have hTx : T x = 1 := by simp [T, hx_pos, hx_lt1]
    have hT0 : T 0 = 0 := by simp [T]
    rw [hTx, hT0] at hbad
    norm_num at hbad

/-- Lightweight metric space for Theorem 2.5 (`arXiv:1910.12304v1`). -/
structure SimpleMetric (X : Type*) where
  d : X → X → ℝ
  nonneg : ∀ x y, 0 ≤ d x y
  zero_iff : ∀ x y, d x y = 0 ↔ x = y
  symm : ∀ x y, d x y = d y x
  tri : ∀ x y z, d x z ≤ d x y + d y z

def SimpleMetric.Complete {X : Type*} (D : SimpleMetric X) : Prop :=
  ∀ seq : ℕ → X, (∀ ε > 0, ∃ N : ℕ, ∀ m ≥ N, ∀ n ≥ N, D.d (seq m) (seq n) < ε) →
    ∃ u : X, ∀ ε > 0, ∃ N : ℕ, ∀ n ≥ N, D.d (seq n) u < ε

def SimpleMetric.ContinuousAt {X : Type*} (D : SimpleMetric X) (T : X → X) (u : X) : Prop :=
  ∀ ε > 0, ∃ δ > 0, ∀ x : X, D.d x u < δ → D.d (T x) (T u) < ε

def SimpleMetric.toSMetric {X : Type*} (D : SimpleMetric X) : SMetricSpace X where
  S x y z := D.d x z + D.d y z
  nonneg x y z := add_nonneg (D.nonneg x z) (D.nonneg y z)
  zero_iff x y z := by
    constructor
    · intro h
      have h1 : D.d x z = 0 := by linarith [D.nonneg x z, D.nonneg y z]
      have h2 : D.d y z = 0 := by linarith [D.nonneg x z, D.nonneg y z]
      rw [D.zero_iff] at h1 h2
      exact ⟨h1.trans h2.symm, h2⟩
    · rintro ⟨rfl, rfl⟩
      simp [(D.zero_iff _ _).mpr rfl]
  tri x y z a := by
    have h1 := D.tri x a z
    have h2 := D.tri y a z
    rw [D.symm a z] at h1 h2
    linarith [D.nonneg x a, D.nonneg y a]

def MzMetric {X : Type*} (D : SimpleMetric X) (T : X → X) (a b c : ℝ) (x y : X) : ℝ :=
  max (a * D.d x y)
    (max ((b / 2) * (D.d x (T x) + D.d y (T y)))
         ((c / 2) * (D.d x (T y) + D.d y (T x))))

/-- **Theorem 2.5 (Metric Specialization)**:
Deduced directly from `thm1_fixed_point` and `thm1_forces_continuity` via `D.toSMetric`;
like Theorem 2.1, it yields a unique fixed point and forces continuity at `u` when `φ 0 = 0`. -/
theorem thm4_metric_fixed_point_and_continuity {X : Type*} [Nonempty X] (D : SimpleMetric X)
    (hcomp : D.Complete) (T : X → X) {a b c : ℝ}
    (ha : 0 ≤ a ∧ a < 1) (hb : 0 ≤ b ∧ b < 1) (hc : 0 ≤ c ∧ c ≤ 1 / 2)
    (φ : ℝ → ℝ) (hφ0 : φ 0 = 0) (hφ_nn : ∀ t ≥ 0, 0 ≤ φ t) (hφ_lt : ∀ t > 0, φ t < t)
    (hi : ∀ x y, D.d (T x) (T y) ≤ φ (MzMetric D T a b c x y))
    (hii : ∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzMetric D T a b c x y →
      MzMetric D T a b c x y < ε + δ → D.d (T x) (T y) ≤ ε) :
    ∃! u : X, T u = u ∧ D.ContinuousAt T u := by
  let S := D.toSMetric
  have hS_diag : ∀ p q, S.S p p q = 2 * D.d p q := fun p q => by
    change D.d p q + D.d p q = 2 * D.d p q; ring
  have hS_comp : SComplete S := by
    intro seq hC
    have hC' : ∀ ε > 0, ∃ N : ℕ, ∀ m ≥ N, ∀ n ≥ N, D.d (seq m) (seq n) < ε := by
      intro ε hε
      obtain ⟨N, hN⟩ := hC (2 * ε) (by linarith)
      exact ⟨N, fun m hm n hn => by have := hN m hm n hn; rw [hS_diag] at this; linarith⟩
    obtain ⟨u, hu⟩ := hcomp seq hC'
    refine ⟨u, fun ε hε => ?_⟩
    obtain ⟨N, hN⟩ := hu (ε / 2) (by linarith)
    exact ⟨N, fun n hn => by rw [hS_diag]; linarith [hN n hn]⟩
  have hMz_eq : ∀ x y, MzS S T a b c x y = 2 * MzMetric D T a b c x y := by
    intro x y
    unfold MzS MzMetric
    rw [hS_diag x y, hS_diag x (T x), hS_diag y (T y), hS_diag x (T y), hS_diag y (T x)]
    have ha' : a * (2 * D.d x y) = 2 * (a * D.d x y) := by ring
    have hb' : (b / 2) * (2 * D.d x (T x) + 2 * D.d y (T y)) =
        2 * ((b / 2) * (D.d x (T x) + D.d y (T y))) := by ring
    have hc' : (c / 2) * (2 * D.d x (T y) + 2 * D.d y (T x)) =
        2 * ((c / 2) * (D.d x (T y) + D.d y (T x))) := by ring
    rw [ha', hb', hc', mul_max_of_nonneg _ _ (by norm_num), mul_max_of_nonneg _ _ (by norm_num)]
  let φS : ℝ → ℝ := fun t => 2 * φ (t / 2)
  have hφS0 : φS 0 = 0 := by simp [φS, hφ0]
  have hφS_nn : ∀ t ≥ 0, 0 ≤ φS t := fun t ht => mul_nonneg (by norm_num) (hφ_nn _ (by linarith))
  have hφS_lt : ∀ t > 0, φS t < t := fun t ht => by
    have := hφ_lt (t / 2) (by linarith)
    dsimp only [φS]
    linarith
  have hiS : ∀ x y, S.S (T x) (T x) (T y) ≤ φS (MzS S T a b c x y) := by
    intro x y
    rw [hS_diag, hMz_eq]
    dsimp only [φS]
    have hdiv : 2 * MzMetric D T a b c x y / 2 = MzMetric D T a b c x y := by ring
    rw [hdiv]
    linarith [hi x y]
  have hiiS : ∀ ε > 0, ∃ δ > 0, ∀ x y, ε < MzS S T a b c x y → MzS S T a b c x y < ε + δ →
      S.S (T x) (T x) (T y) ≤ ε := by
    intro ε hε
    obtain ⟨δ, hδ, hprop⟩ := hii (ε / 2) (by linarith)
    refine ⟨2 * δ, by linarith, fun x y h1 h2 => ?_⟩
    rw [hMz_eq] at h1 h2
    rw [hS_diag]
    linarith [hprop x y (by linarith) (by linarith)]
  obtain ⟨u, hu, hunique⟩ := thm1_fixed_point S hS_comp T ha hb hc φS hφS0 hφS_nn hφS_lt hiS hiiS
  have hcontS := (thm1_forces_continuity S T ha hb hc φS hφS_lt (Or.inl hφS0) hiS hu).2.1
  have hcontD : D.ContinuousAt T u := by
    intro ε hε
    obtain ⟨δ, hδ, hprop⟩ := hcontS (2 * ε) (by linarith)
    refine ⟨δ / 2, by linarith, fun x hx => ?_⟩
    have h1 := hprop x (by rw [hS_diag]; linarith)
    rw [hS_diag] at h1
    linarith
  exact ⟨u, ⟨hu, hcontD⟩, fun v ⟨hv, _⟩ => hunique v hv⟩

/-! ## 3. Genuine Solution to Rhoades' Open Problem in S-Metric Spaces -/

/-- The unscaled Pant–Rhoades S-metric contractive expression, allowing fixed-point discontinuity. -/
def M_Rhoades {X : Type*} (M : SMetricSpace X) (T : X → X) (x y : X) : ℝ :=
  max (M.S x x y)
    (max (max (M.S x x (T x)) (M.S y y (T y)))
         ((1 / 3) * (M.S x x (T y) + M.S y y (T x))))

lemma M_Rhoades_nonneg {X : Type*} (M : SMetricSpace X) (T : X → X) (x y : X) :
    0 ≤ M_Rhoades M T x y :=
  le_trans (M.nonneg x x y) (le_max_left _ _)

/-- **Part II Main Theorem (Rhoades' Open Problem in S-Metric Spaces)**:
Using `M_Rhoades`, every self-mapping on a nonempty complete S-metric space satisfying `(i)` and `(ii)`
has a unique fixed point `u`, and `T` is discontinuous at `u` if and only if `M_Rhoades M T x u`
fails to tend to `0` as `x → u`. -/
theorem rhoades_S_metric_solution {X : Type*} [Nonempty X] (M : SMetricSpace X)
    (hcomp : SComplete M) (T : X → X) (φ : ℝ → ℝ)
    (hφ0 : φ 0 = 0) (_hφ_nn : ∀ t ≥ 0, 0 ≤ φ t) (hφ_lt : ∀ t > 0, φ t < t)
    (hi : ∀ x y, M.S (T x) (T x) (T y) ≤ φ (M_Rhoades M T x y))
    (hii : ∀ ε > 0, ∃ δ > 0, ∀ x y, ε < M_Rhoades M T x y → M_Rhoades M T x y < ε + δ →
      M.S (T x) (T x) (T y) ≤ ε) :
    ∃! u : X, T u = u ∧
      ((¬ SContinuousAt M T u) ↔ ¬ STendstoZeroAt M (fun x => M_Rhoades M T x u) u) := by
  have hS_lt : ∀ x y, 0 < M_Rhoades M T x y → M.S (T x) (T x) (T y) < M_Rhoades M T x y :=
    fun x y hpos => lt_of_le_of_lt (hi x y) (hφ_lt _ hpos)
  have hS_le : ∀ x y, M.S (T x) (T x) (T y) ≤ M_Rhoades M T x y := by
    intro x y
    rcases eq_or_lt_of_le (M_Rhoades_nonneg M T x y) with h0 | hpos
    · have hle : M.S (T x) (T x) (T y) ≤ φ 0 := by
        have h1 := hi x y
        rw [← h0] at h1
        exact h1
      rw [hφ0] at hle
      linarith
    · exact (hS_lt x y hpos).le
  have hunique : ∀ u v, T u = u → T v = v → u = v := by
    intro u v hu hv
    by_contra hne
    have hD_pos : 0 < M.S u u v := M.diag_pos_of_ne hne
    have hM_eq : M_Rhoades M T u v = M.S u u v := by
      unfold M_Rhoades
      rw [hu, hv, M.diag_self u, M.diag_self v, M.symm_diag v u, max_self]
      have hmax1 : max (0 : ℝ) ((1 / 3) * (M.S u u v + M.S u u v)) = (2 / 3) * M.S u u v := by
        rw [max_eq_right (by linarith)]
        ring
      rw [hmax1]
      exact max_eq_left (by linarith)
    have hle : M.S u u v ≤ φ (M.S u u v) := by
      have h1 := hi u v
      rw [hu, hv, hM_eq] at h1
      exact h1
    linarith [hφ_lt _ hD_pos]
  have hex : ∃ u : X, T u = u := by
    obtain ⟨x₀⟩ := ‹Nonempty X›
    let seq := orb T x₀
    let α : ℕ → ℝ := fun n => M.S (seq n) (seq n) (seq (n + 1))
    by_cases hhit : ∃ n : ℕ, T (seq n) = seq n
    · obtain ⟨n, hn⟩ := hhit
      exact ⟨seq n, hn⟩
    · push Not at hhit
      have hα_pos : ∀ n, 0 < α n := fun n => M.diag_pos_of_ne (fun h => hhit n h.symm)
      have hα_dec : ∀ n, α (n + 1) < α n := by
        intro n
        have hstep_pos : 0 < α n := hα_pos n
        have hMpos : 0 < M_Rhoades M T (seq n) (seq (n + 1)) := by
          have : α n ≤ M_Rhoades M T (seq n) (seq (n + 1)) := by
            unfold M_Rhoades
            exact le_max_left _ _
          linarith
        have hlt : α (n + 1) < M_Rhoades M T (seq n) (seq (n + 1)) := by
          simpa [α, seq, orb_succ] using hS_lt (seq n) (seq (n + 1)) hMpos
        have htri : M.S (seq n) (seq n) (seq (n + 2)) ≤ 2 * α n + α (n + 1) :=
          M.tri_diag (seq n) (seq (n + 1)) (seq (n + 2))
        unfold M_Rhoades at hlt
        dsimp only [seq] at hlt
        simp only [← orb_succ T x₀] at hlt
        change α (n + 1) < max (α n) (max (max (α n) (α (n + 1)))
          ((1 / 3) * (M.S (seq n) (seq n) (seq (n + 2)) +
            M.S (seq (n + 1)) (seq (n + 1)) (seq (n + 1))))) at hlt
        rw [M.diag_self (seq (n + 1)), add_zero] at hlt
        rcases lt_max_iff.mp hlt with h1 | h2
        · exact h1
        · rcases lt_max_iff.mp h2 with h2a | h2b
          · rcases lt_max_iff.mp h2a with h2a1 | h2a2
            · exact h2a1
            · linarith
          · have hnn : 0 ≤ α (n + 1) := (hα_pos (n + 1)).le
            have : α (n + 1) < (1 / 3) * (2 * α n + α (n + 1)) :=
              lt_of_lt_of_le h2b (mul_le_mul_of_nonneg_left htri (by norm_num))
            linarith
      let L := sInf (Set.range α)
      obtain ⟨hL_nn, hL_le, hL_lim⟩ :=
        antitone_sInf_props (fun n => (hα_pos n).le) (fun n => (hα_dec n).le)
      have hL0 : L = 0 := by
        by_contra hL_ne
        have hL_pos : 0 < L := lt_of_le_of_ne hL_nn (Ne.symm hL_ne)
        obtain ⟨δ, hδ, hδ_prop⟩ := hii L hL_pos
        obtain ⟨k, hk⟩ := hL_lim δ hδ
        have hαk : α k < L + δ := hk k le_rfl
        have htri : M.S (seq k) (seq k) (seq (k + 2)) ≤ 2 * α k + α (k + 1) :=
          M.tri_diag (seq k) (seq (k + 1)) (seq (k + 2))
        have hM_lt : M_Rhoades M T (seq k) (seq (k + 1)) < L + δ := by
          unfold M_Rhoades
          dsimp only [seq]
          simp only [← orb_succ T x₀]
          rw [M.diag_self (seq (k + 1)), add_zero]
          have h1 : α k < L + δ := hαk
          have h2 : α (k + 1) < L + δ := lt_trans (hα_dec k) hαk
          have h3 : (1 / 3) * M.S (seq k) (seq k) (seq (k + 2)) < L + δ := by
            have := hα_dec k
            have := hα_pos (k + 1)
            linarith
          exact max_lt h1 (max_lt (max_lt h1 h2) h3)
        have hle_L : α (k + 1) ≤ L := by
          have hM_ge : α (k + 1) ≤ M_Rhoades M T (seq k) (seq (k + 1)) := by
            simpa [α, seq, orb_succ] using hS_le (seq k) (seq (k + 1))
          rcases le_or_gt (M_Rhoades M T (seq k) (seq (k + 1))) L with hle | hgt
          · exact le_trans hM_ge hle
          · simpa [α, seq, orb_succ] using hδ_prop (seq k) (seq (k + 1)) hgt hM_lt
        have hbad : α (k + 2) < L := lt_of_lt_of_le (hα_dec (k + 1)) hle_L
        linarith [hL_le (k + 2)]
      have hα0 : ∀ δ > 0, ∃ k : ℕ, ∀ n ≥ k, α n < δ := fun δ hδ => by
        have h := hL_lim δ hδ
        change ∃ k, ∀ n ≥ k, α n < L + δ at h
        simpa [hL0] using h
      have hCauchy : SIsCauchy M seq :=
        jachymski_cauchy_of_step_zero M T (M_Rhoades M T) φ hφ0 hφ_lt
          (M_Rhoades_nonneg M T) (fun _ _ => le_rfl) hi hii x₀ hα0
      obtain ⟨u, hu_conv⟩ := hcomp seq hCauchy
      refine ⟨u, ?_⟩
      by_contra hne
      let D := M.S (T u) (T u) u
      have hD_pos : 0 < D := M.diag_pos_of_ne hne
      have hφD_lt : φ D < D := hφ_lt D hD_pos
      let ε := min (D / 10) ((D - φ D) / 10)
      have hε_pos : 0 < ε := lt_min (by linarith) (by linarith)
      obtain ⟨N, hN⟩ := hu_conv ε hε_pos
      have hNu : M.S (seq N) (seq N) u < ε := hN N le_rfl
      have hN1u : M.S (seq (N + 1)) (seq (N + 1)) u < ε := hN (N + 1) (Nat.le_succ N)
      have hαN : α N < 3 * ε := by
        have htri := M.tri_diag (seq N) u (seq (N + 1))
        rw [M.symm_diag u (seq (N + 1))] at htri
        change α N ≤ 2 * M.S (seq N) (seq N) u + M.S (seq (N + 1)) (seq (N + 1)) u at htri
        linarith
      have hM_eq_D : M_Rhoades M T u (seq N) = D := by
        unfold M_Rhoades
        dsimp only [seq]
        simp only [← orb_succ T x₀]
        rw [M.symm_diag u (orb T x₀ N), M.symm_diag u (T u), M.symm_diag u (orb T x₀ (N + 1))]
        have hε_le : ε ≤ D / 10 := min_le_left _ _
        have h1 : M.S (orb T x₀ N) (orb T x₀ N) u ≤ D := by
          change M.S (seq N) (seq N) u ≤ D; linarith
        have h2 : α N ≤ D := by linarith
        have htri_N : M.S (orb T x₀ N) (orb T x₀ N) (T u) ≤
            2 * M.S (orb T x₀ N) (orb T x₀ N) u + D := by
          have := M.tri_diag (orb T x₀ N) u (T u)
          rw [M.symm_diag u (T u)] at this
          exact this
        have h3 : (1 / 3) * (M.S (orb T x₀ (N + 1)) (orb T x₀ (N + 1)) u +
            M.S (orb T x₀ N) (orb T x₀ N) (T u)) ≤ D := by
          have hnn1 := M.nonneg (orb T x₀ (N + 1)) (orb T x₀ (N + 1)) u
          change (1 / 3) * (M.S (seq (N + 1)) (seq (N + 1)) u + M.S (seq N) (seq N) (T u)) ≤ D
          change M.S (seq N) (seq N) (T u) ≤ 2 * M.S (seq N) (seq N) u + D at htri_N
          linarith
        have hmax2 : max D (M.S (orb T x₀ N) (orb T x₀ N) (orb T x₀ (N + 1))) = D :=
          max_eq_left (by change α N ≤ D; exact h2)
        change max (M.S (orb T x₀ N) (orb T x₀ N) u)
          (max (max D (M.S (orb T x₀ N) (orb T x₀ N) (orb T x₀ (N + 1))))
            ((1 / 3) * (M.S (orb T x₀ (N + 1)) (orb T x₀ (N + 1)) u +
              M.S (orb T x₀ N) (orb T x₀ N) (T u)))) = D
        rw [hmax2, max_eq_left h3, max_eq_right h1]
      have hSTu_le : M.S (T u) (T u) (seq (N + 1)) ≤ φ D := by
        have h1 := hi u (seq N)
        rw [hM_eq_D] at h1
        exact h1
      have hSTu_lb : D - 2 * ε < M.S (T u) (T u) (seq (N + 1)) := by
        have hsub := M.abs_sub_diag_le (seq (N + 1)) u (T u)
        rw [abs_sub_le_iff] at hsub
        have h1 : D - M.S (T u) (T u) (seq (N + 1)) ≤ 2 * M.S (seq (N + 1)) (seq (N + 1)) u := hsub.2
        linarith
      have hε_le2 : ε ≤ (D - φ D) / 10 := min_le_right _ _
      linarith
  obtain ⟨u, hu⟩ := hex
  have hiff : (¬ SContinuousAt M T u) ↔ ¬ STendstoZeroAt M (fun x => M_Rhoades M T x u) u := by
    refine not_congr ?_
    constructor
    · intro hcont ε hε
      obtain ⟨δ₁, hδ₁, hx1⟩ := hcont (ε / 3) (by linarith)
      refine ⟨min δ₁ (ε / 4), lt_min hδ₁ (by linarith), fun x _ hdist => ?_⟩
      have hx_lt_δ₁ : M.S x x u < δ₁ := lt_of_lt_of_le hdist (min_le_left _ _)
      have hx_lt_ε4 : M.S x x u < ε / 4 := lt_of_lt_of_le hdist (min_le_right _ _)
      have hTx : M.S (T x) (T x) u < ε / 3 := by
        simpa [hu] using hx1 x hx_lt_δ₁
      have htri_x : M.S x x (T x) ≤ 2 * M.S x x u + M.S (T x) (T x) u := by
        have := M.tri_diag x u (T x)
        rw [M.symm_diag u (T x)] at this
        exact this
      have hM_nn := M_Rhoades_nonneg M T x u
      rw [abs_of_nonneg hM_nn]
      unfold M_Rhoades
      rw [hu, M.diag_self u, M.symm_diag u (T x)]
      have hnn := M.nonneg x x u
      have h1 : M.S x x u < ε := by linarith
      have h2 : max (M.S x x (T x)) 0 < ε := max_lt (by linarith) hε
      have h3 : (1 / 3) * (M.S x x u + M.S (T x) (T x) u) < ε := by linarith
      exact max_lt h1 (max_lt h2 h3)
    · intro hlim ε hε
      obtain ⟨δ, hδ, hx⟩ := hlim (ε / 3) (by linarith)
      refine ⟨min δ (ε / 3), lt_min hδ (by linarith), fun x hdist => ?_⟩
      rw [hu]
      rcases eq_or_lt_of_le (M.nonneg x x u) with h0 | hpos
      · have hxu : x = u := M.eq_of_diag_zero h0.symm
        subst hxu
        simpa [hu, M.diag_self] using hε
      · have hdist_lt_δ : M.S x x u < δ := lt_of_lt_of_le hdist (min_le_left _ _)
        have hdist_lt_ε3 : M.S x x u < ε / 3 := lt_of_lt_of_le hdist (min_le_right _ _)
        have hM_lt := hx x hpos hdist_lt_δ
        rw [abs_of_nonneg (M_Rhoades_nonneg M T x u)] at hM_lt
        have hxTx_le : M.S x x (T x) ≤ M_Rhoades M T x u :=
          le_trans (le_max_left _ _) (le_trans (le_max_left _ _) (le_max_right _ _))
        have htri : M.S (T x) (T x) u ≤ 2 * M.S x x (T x) + M.S x x u := by
          have := M.tri_diag (T x) x u
          rw [M.symm_diag (T x) x] at this
          exact this
        linarith
  exact ⟨u, ⟨hu, hiff⟩, fun v ⟨hv, _⟩ => hunique v u hv hu⟩

/-- **Explicit Discontinuous Witness on the Non-Discrete Complete Space `[0, 2]`**:
For `M_Rhoades` on `Icc (0 : ℝ) 2`, `T x = if x ≤ 1 then 1 else 0` satisfies `(i)` and `(ii)` with
`φ t = if t ≤ 2 then t / 2 else 2`, has unique fixed point `u = 1`, IS genuinely discontinuous
at `u = 1`, and fails `lim_{x → 1} M_Rhoades(x, 1) = 0`. -/
theorem rhoades_discontinuous_witness :
    let P : ℝ → Prop := fun x => 0 ≤ x ∧ x ≤ 2
    let M02 := subtypeSMetric realSMetricSpace P
    let T : {x : ℝ // P x} → {x : ℝ // P x} :=
      fun x => if x.1 ≤ 1 then ⟨1, ⟨by norm_num, by norm_num⟩⟩
               else ⟨0, ⟨by norm_num, by norm_num⟩⟩
    let φ : ℝ → ℝ := fun t => if t ≤ 2 then t / 2 else 2
    SComplete M02 ∧
    (φ 0 = 0 ∧ (∀ t ≥ 0, 0 ≤ φ t) ∧ ∀ t > 0, φ t < t) ∧
    (∀ x y, M02.S (T x) (T x) (T y) ≤ φ (M_Rhoades M02 T x y)) ∧
    (∀ ε > 0, ∃ δ > 0, ∀ x y, ε < M_Rhoades M02 T x y → M_Rhoades M02 T x y < ε + δ →
      M02.S (T x) (T x) (T y) ≤ ε) ∧
    (∃! u : {x : ℝ // P x}, T u = u) ∧
    ¬ SContinuousAt M02 T ⟨1, ⟨by norm_num, by norm_num⟩⟩ ∧
    ¬ STendstoZeroAt M02 (fun x => M_Rhoades M02 T x ⟨1, ⟨by norm_num, by norm_num⟩⟩)
        ⟨1, ⟨by norm_num, by norm_num⟩⟩ := by
  intro P M02 T φ
  have hφ : φ 0 = 0 ∧ (∀ t ≥ 0, 0 ≤ φ t) ∧ ∀ t > 0, φ t < t := by
    refine ⟨by simp [φ], fun t ht => ?_, fun t ht => ?_⟩
    · dsimp only [φ]; split_ifs <;> linarith
    · dsimp only [φ]; split_ifs <;> linarith
  have hi : ∀ x y, M02.S (T x) (T x) (T y) ≤ φ (M_Rhoades M02 T x y) := by
    intro ⟨x, hx⟩ ⟨y, hy⟩
    change realSMetricSpace.S (T ⟨x, hx⟩).1 (T ⟨x, hx⟩).1 (T ⟨y, hy⟩).1 ≤
      φ (M_Rhoades M02 T ⟨x, hx⟩ ⟨y, hy⟩)
    rw [realSMetric_diag]
    by_cases h1 : x ≤ 1 <;> by_cases h2 : y ≤ 1
    · have hTx : (T ⟨x, hx⟩).1 = 1 := by dsimp only [T]; rw [if_pos h1]
      have hTy : (T ⟨y, hy⟩).1 = 1 := by dsimp only [T]; rw [if_pos h2]
      rw [hTx, hTy, sub_self, abs_zero, mul_zero]
      exact hφ.2.1 _ (M_Rhoades_nonneg _ _ _ _)
    · have hy_gt : 1 < y := lt_of_not_ge h2
      have hTy : (T ⟨y, hy⟩).1 = 0 := by dsimp only [T]; rw [if_neg h2]
      have hTx : (T ⟨x, hx⟩).1 = 1 := by dsimp only [T]; rw [if_pos h1]
      have hM_gt2 : 2 < M_Rhoades M02 T ⟨x, hx⟩ ⟨y, hy⟩ := by
        have hge : M02.S ⟨y, hy⟩ ⟨y, hy⟩ (T ⟨y, hy⟩) ≤ M_Rhoades M02 T ⟨x, hx⟩ ⟨y, hy⟩ := by
          unfold M_Rhoades
          exact le_max_of_le_right (le_max_of_le_left (le_max_right _ _))
        have hy_dist : M02.S ⟨y, hy⟩ ⟨y, hy⟩ (T ⟨y, hy⟩) = 2 * y := by
          change realSMetricSpace.S y y (T ⟨y, hy⟩).1 = 2 * y
          rw [realSMetric_diag, hTy, sub_zero, abs_of_pos (by linarith)]
        linarith
      rw [hTx, hTy]
      dsimp only [φ]
      rw [if_neg (not_le_of_gt hM_gt2)]
      norm_num
    · have hx_gt : 1 < x := lt_of_not_ge h1
      have hTx : (T ⟨x, hx⟩).1 = 0 := by dsimp only [T]; rw [if_neg h1]
      have hTy : (T ⟨y, hy⟩).1 = 1 := by dsimp only [T]; rw [if_pos h2]
      have hM_gt2 : 2 < M_Rhoades M02 T ⟨x, hx⟩ ⟨y, hy⟩ := by
        have hge : M02.S ⟨x, hx⟩ ⟨x, hx⟩ (T ⟨x, hx⟩) ≤ M_Rhoades M02 T ⟨x, hx⟩ ⟨y, hy⟩ := by
          unfold M_Rhoades
          exact le_max_of_le_right (le_max_of_le_left (le_max_left _ _))
        have hx_dist : M02.S ⟨x, hx⟩ ⟨x, hx⟩ (T ⟨x, hx⟩) = 2 * x := by
          change realSMetricSpace.S x x (T ⟨x, hx⟩).1 = 2 * x
          rw [realSMetric_diag, hTx, sub_zero, abs_of_pos (by linarith)]
        linarith
      rw [hTx, hTy]
      dsimp only [φ]
      rw [if_neg (not_le_of_gt hM_gt2)]
      norm_num
    · have hTx : (T ⟨x, hx⟩).1 = 0 := by dsimp only [T]; rw [if_neg h1]
      have hTy : (T ⟨y, hy⟩).1 = 0 := by dsimp only [T]; rw [if_neg h2]
      rw [hTx, hTy, sub_self, abs_zero, mul_zero]
      exact hφ.2.1 _ (M_Rhoades_nonneg _ _ _ _)
  have hii : ∀ ε > 0, ∃ δ > 0, ∀ x y, ε < M_Rhoades M02 T x y → M_Rhoades M02 T x y < ε + δ →
      M02.S (T x) (T x) (T y) ≤ ε := by
    intro ε hε
    by_cases hε2 : 2 ≤ ε
    · refine ⟨1, one_pos, fun ⟨x, hx⟩ ⟨y, hy⟩ _ _ => ?_⟩
      change realSMetricSpace.S (T ⟨x, hx⟩).1 (T ⟨x, hx⟩).1 (T ⟨y, hy⟩).1 ≤ ε
      rw [realSMetric_diag]
      dsimp only [T]
      split_ifs <;> norm_num <;> linarith
    · refine ⟨2 - ε, by linarith, fun ⟨x, hx⟩ ⟨y, hy⟩ _ hupper => ?_⟩
      have hM_lt2 : M_Rhoades M02 T ⟨x, hx⟩ ⟨y, hy⟩ < 2 := by linarith
      change realSMetricSpace.S (T ⟨x, hx⟩).1 (T ⟨x, hx⟩).1 (T ⟨y, hy⟩).1 ≤ ε
      rw [realSMetric_diag]
      by_cases h1 : x ≤ 1 <;> by_cases h2 : y ≤ 1
      · have hTx : (T ⟨x, hx⟩).1 = 1 := by dsimp only [T]; rw [if_pos h1]
        have hTy : (T ⟨y, hy⟩).1 = 1 := by dsimp only [T]; rw [if_pos h2]
        rw [hTx, hTy, sub_self, abs_zero, mul_zero]
        exact hε.le
      · exfalso
        have hy_gt : 1 < y := lt_of_not_ge h2
        have hTy : (T ⟨y, hy⟩).1 = 0 := by dsimp only [T]; rw [if_neg h2]
        have hge : M02.S ⟨y, hy⟩ ⟨y, hy⟩ (T ⟨y, hy⟩) ≤ M_Rhoades M02 T ⟨x, hx⟩ ⟨y, hy⟩ := by
          unfold M_Rhoades
          exact le_max_of_le_right (le_max_of_le_left (le_max_right _ _))
        have hy_dist : M02.S ⟨y, hy⟩ ⟨y, hy⟩ (T ⟨y, hy⟩) = 2 * y := by
          change realSMetricSpace.S y y (T ⟨y, hy⟩).1 = 2 * y
          rw [realSMetric_diag, hTy, sub_zero, abs_of_pos (by linarith)]
        linarith
      · exfalso
        have hx_gt : 1 < x := lt_of_not_ge h1
        have hTx : (T ⟨x, hx⟩).1 = 0 := by dsimp only [T]; rw [if_neg h1]
        have hge : M02.S ⟨x, hx⟩ ⟨x, hx⟩ (T ⟨x, hx⟩) ≤ M_Rhoades M02 T ⟨x, hx⟩ ⟨y, hy⟩ := by
          unfold M_Rhoades
          exact le_max_of_le_right (le_max_of_le_left (le_max_left _ _))
        have hx_dist : M02.S ⟨x, hx⟩ ⟨x, hx⟩ (T ⟨x, hx⟩) = 2 * x := by
          change realSMetricSpace.S x x (T ⟨x, hx⟩).1 = 2 * x
          rw [realSMetric_diag, hTx, sub_zero, abs_of_pos (by linarith)]
        linarith
      · have hTx : (T ⟨x, hx⟩).1 = 0 := by dsimp only [T]; rw [if_neg h1]
        have hTy : (T ⟨y, hy⟩).1 = 0 := by dsimp only [T]; rw [if_neg h2]
        rw [hTx, hTy, sub_self, abs_zero, mul_zero]
        exact hε.le
  let u1 : {x : ℝ // P x} := ⟨1, ⟨by norm_num, by norm_num⟩⟩
  have hTu1 : T u1 = u1 := by
    ext; dsimp only [T, u1]; norm_num
  have hfix : ∃! u : {x : ℝ // P x}, T u = u := by
    refine ⟨u1, hTu1, ?_⟩
    rintro ⟨y, hy⟩ hTy
    ext
    dsimp only [T] at hTy
    split_ifs at hTy with h
    · exact (congrArg Subtype.val hTy).symm
    · have h0 : y = 0 := congrArg Subtype.val hTy.symm
      linarith
  have hdisc : ¬ SContinuousAt M02 T u1 := by
    intro hcont
    obtain ⟨δ, hδ, hx⟩ := hcont 1 one_pos
    let xval := min (1 + δ / 4) 2
    have hxP : P xval := ⟨lt_min (by linarith) (by norm_num) |>.le, min_le_right _ _⟩
    have hx_gt1 : 1 < xval := lt_min (by linarith) (by norm_num)
    have hdist : M02.S ⟨xval, hxP⟩ ⟨xval, hxP⟩ u1 < δ := by
      change realSMetricSpace.S xval xval 1 < δ
      rw [realSMetric_diag, abs_of_pos (by linarith)]
      have : xval ≤ 1 + δ / 4 := min_le_left _ _
      linarith
    have hbad := hx ⟨xval, hxP⟩ hdist
    change realSMetricSpace.S (T ⟨xval, hxP⟩).1 (T ⟨xval, hxP⟩).1 (T u1).1 < 1 at hbad
    rw [realSMetric_diag] at hbad
    have hTx : (T ⟨xval, hxP⟩).1 = 0 := by dsimp only [T]; rw [if_neg (not_le_of_gt hx_gt1)]
    have hT1 : (T u1).1 = 1 := congrArg Subtype.val hTu1
    rw [hTx, hT1] at hbad
    norm_num at hbad
  have hnlim : ¬ STendstoZeroAt M02 (fun x => M_Rhoades M02 T x u1) u1 := by
    have hne : Nonempty {x : ℝ // P x} := ⟨u1⟩
    obtain ⟨u, ⟨hu, hiff⟩, _⟩ :=
      @rhoades_S_metric_solution _ hne M02 icc02SMetric_complete T φ hφ.1 hφ.2.1 hφ.2.2 hi hii
    obtain ⟨w, _, hw_uniq⟩ := hfix
    have hu1 : u = u1 := (hw_uniq u hu).trans (hw_uniq u1 hTu1).symm
    subst hu1
    exact hiff.mp hdisc
  exact ⟨icc02SMetric_complete, hφ, hi, hii, hfix, hdisc, hnlim⟩

/-! ## 4. Application to the Fixed-Circle and Fixed-Disc Problem (Section 3 of arXiv:1910.12304v1) -/

/-- Circle `C_{x₀, r}^S` in an S-metric space. -/
def fixedCircle {X : Type*} (M : SMetricSpace X) (x₀ : X) (r : ℝ) : Set X :=
  {x : X | M.S x x x₀ = r}

/-- Disc `D_{x₀, r}^S` in an S-metric space. -/
def fixedDisc {X : Type*} (M : SMetricSpace X) (x₀ : X) (r : ℝ) : Set X :=
  {x : X | M.S x x x₀ ≤ r}

/-- Definition 3.1 (`arXiv:1910.12304v1`): `S`-Zamfirescu type `x₀`-mapping. -/
def IsSZamfirescuX0Map {X : Type*} (M : SMetricSpace X) (T : X → X) (x₀ : X) (a b : ℝ) : Prop :=
  0 ≤ a ∧ a < 1 ∧ 0 ≤ b ∧ b < 1 ∧
  ∀ x : X, 0 < M.S (T x) (T x) x →
    M.S (T x) (T x) x ≤ max (a * M.S x x x₀)
      ((b / 2) * (M.S (T x₀) (T x₀) x + M.S (T x) (T x) x₀))

/-- Infimum displacement `ρ := inf {S(Tx, Tx, x) : Tx ≠ x}`. -/
def rho {X : Type*} (M : SMetricSpace X) (T : X → X) : ℝ :=
  sInf {d : ℝ | ∃ x : X, T x ≠ x ∧ d = M.S (T x) (T x) x}

lemma sZamfirescu_fixes_center {X : Type*} (M : SMetricSpace X) {T : X → X} {x₀ : X} {a b : ℝ}
    (hZ : IsSZamfirescuX0Map M T x₀ a b) : T x₀ = x₀ := by
  by_contra hne
  have hpos : 0 < M.S (T x₀) (T x₀) x₀ := M.diag_pos_of_ne hne
  have hle := hZ.2.2.2.2 x₀ hpos
  rw [M.diag_self x₀, mul_zero, M.symm_diag (T x₀) x₀] at hle
  have hmax : max (0 : ℝ) ((b / 2) * (M.S x₀ x₀ (T x₀) + M.S x₀ x₀ (T x₀))) =
      b * M.S (T x₀) (T x₀) x₀ := by
    rw [M.symm_diag x₀ (T x₀)]
    have hnn : 0 ≤ (b / 2) * (M.S (T x₀) (T x₀) x₀ + M.S (T x₀) (T x₀) x₀) := by
      nlinarith [hZ.2.2.1]
    rw [max_eq_right hnn]
    ring
  rw [hmax, M.symm_diag x₀ (T x₀)] at hle
  nlinarith [hZ.2.2.2.1]

/-- **Theorem 3.2 (Fixed-Circle Theorem)**:
Every `S`-Zamfirescu type `x₀`-mapping satisfying `S(Tx, Tx, x₀) ≤ ρ` for all `x ∈ C_{x₀, ρ}^S`
fixes the entire circle `C_{x₀, ρ}^S`. -/
theorem fixed_circle_theorem {X : Type*} (M : SMetricSpace X) {T : X → X} {x₀ : X} {a b : ℝ}
    (hZ : IsSZamfirescuX0Map M T x₀ a b)
    (hbd : ∀ x ∈ fixedCircle M x₀ (rho M T), M.S (T x) (T x) x₀ ≤ rho M T) :
    ∀ x ∈ fixedCircle M x₀ (rho M T), T x = x := by
  have hx₀ : T x₀ = x₀ := sZamfirescu_fixes_center M hZ
  by_cases hall : ∀ x : X, T x = x
  · intro x _; exact hall x
  · push Not at hall
    let R := {d : ℝ | ∃ x : X, T x ≠ x ∧ d = M.S (T x) (T x) x}
    have hR_ne : R.Nonempty := by
      obtain ⟨w, hw⟩ := hall
      exact ⟨M.S (T w) (T w) w, w, hw, rfl⟩
    have hR_bdd : BddBelow R := ⟨0, fun d ⟨_, _, hd⟩ => hd ▸ M.nonneg _ _ _⟩
    have hρ_nn : 0 ≤ rho M T :=
      le_csInf hR_ne fun d ⟨_, _, hd⟩ => hd ▸ M.nonneg _ _ _
    intro x hx
    rcases eq_or_lt_of_le hρ_nn with hρ0 | hρpos
    · have hxS : M.S x x x₀ = 0 := by simpa [fixedCircle, ← hρ0] using hx
      have hxx₀ : x = x₀ := M.eq_of_diag_zero hxS
      subst hxx₀
      exact hx₀
    · by_contra hne
      have hpos : 0 < M.S (T x) (T x) x := M.diag_pos_of_ne hne
      have hle_ρ : rho M T ≤ M.S (T x) (T x) x := csInf_le hR_bdd ⟨x, hne, rfl⟩
      have hle := hZ.2.2.2.2 x hpos
      rw [hx₀] at hle
      have hx_eq : M.S x x x₀ = rho M T := hx
      have hx₀_eq : M.S x₀ x₀ x = rho M T := by rw [M.symm_diag x₀ x]; exact hx_eq
      have hTx₀_le : M.S (T x) (T x) x₀ ≤ rho M T := hbd x hx
      rw [hx_eq, hx₀_eq] at hle
      have hmax : max (a * rho M T) ((b / 2) * (rho M T + M.S (T x) (T x) x₀)) < rho M T := by
        refine max_lt (by nlinarith [hZ.1, hZ.2.1]) ?_
        nlinarith [hZ.2.2.1, hZ.2.2.2.1]
      linarith

/-- **Corollary 3.3 (Fixed-Disc Theorem)**:
Every `S`-Zamfirescu type `x₀`-mapping satisfying `S(Tx, Tx, x₀) ≤ ρ` for all `x ∈ D_{x₀, ρ}^S`
fixes the entire disc `D_{x₀, ρ}^S`. -/
theorem fixed_disc_theorem {X : Type*} (M : SMetricSpace X) {T : X → X} {x₀ : X} {a b : ℝ}
    (hZ : IsSZamfirescuX0Map M T x₀ a b)
    (hbd : ∀ x ∈ fixedDisc M x₀ (rho M T), M.S (T x) (T x) x₀ ≤ rho M T) :
    ∀ x ∈ fixedDisc M x₀ (rho M T), T x = x := by
  have hx₀ : T x₀ = x₀ := sZamfirescu_fixes_center M hZ
  by_cases hall : ∀ x : X, T x = x
  · intro x _; exact hall x
  · push Not at hall
    let R := {d : ℝ | ∃ x : X, T x ≠ x ∧ d = M.S (T x) (T x) x}
    have hR_ne : R.Nonempty := by
      obtain ⟨w, hw⟩ := hall
      exact ⟨M.S (T w) (T w) w, w, hw, rfl⟩
    have hR_bdd : BddBelow R := ⟨0, fun d ⟨_, _, hd⟩ => hd ▸ M.nonneg _ _ _⟩
    have hρ_nn : 0 ≤ rho M T :=
      le_csInf hR_ne fun d ⟨_, _, hd⟩ => hd ▸ M.nonneg _ _ _
    intro x hx
    rcases eq_or_lt_of_le hρ_nn with hρ0 | hρpos
    · have hxS : M.S x x x₀ ≤ 0 := by simpa [fixedDisc, ← hρ0] using hx
      have hx0 : M.S x x x₀ = 0 := le_antisymm hxS (M.nonneg _ _ _)
      have hxx₀ : x = x₀ := M.eq_of_diag_zero hx0
      subst hxx₀
      exact hx₀
    · by_contra hne
      have hpos : 0 < M.S (T x) (T x) x := M.diag_pos_of_ne hne
      have hle_ρ : rho M T ≤ M.S (T x) (T x) x := csInf_le hR_bdd ⟨x, hne, rfl⟩
      have hle := hZ.2.2.2.2 x hpos
      rw [hx₀] at hle
      have hx_le : M.S x x x₀ ≤ rho M T := hx
      have hx₀_le : M.S x₀ x₀ x ≤ rho M T := by rw [M.symm_diag x₀ x]; exact hx_le
      have hTx₀_le : M.S (T x) (T x) x₀ ≤ rho M T := hbd x hx
      have hmax : max (a * M.S x x x₀) ((b / 2) * (M.S x₀ x₀ x + M.S (T x) (T x) x₀)) < rho M T := by
        refine max_lt ?_ ?_
        · have := M.nonneg x x x₀
          nlinarith [hZ.1, hZ.2.1]
        · nlinarith [hZ.2.2.1, hZ.2.2.2.1]
      linarith

/-- **Example 3.4 Verification (`arXiv:1910.12304v1`)**:
`T x = if -3 ≤ x ∧ x ≤ 3 then x else x + 1` on `(ℝ, realSMetricSpace)` is an S-Zamfirescu type `0`-mapping
with `a = 1/2`, `b = 0`, `ρ = 2`, fixing the circle `C_{0, 2}^S = {-1, 1}` and disc `D_{0, 2}^S = [-1, 1]`. -/
theorem example3_4_fixed_circle_and_disc :
    let T : ℝ → ℝ := fun x => if -3 ≤ x ∧ x ≤ 3 then x else x + 1
    IsSZamfirescuX0Map realSMetricSpace T 0 (1 / 2) 0 ∧
    rho realSMetricSpace T = 2 ∧
    (∀ x ∈ fixedCircle realSMetricSpace 0 2, T x = x) ∧
    (∀ x ∈ fixedDisc realSMetricSpace 0 2, T x = x) := by
  intro T
  have hZ : IsSZamfirescuX0Map realSMetricSpace T 0 (1 / 2) 0 := by
    refine ⟨by norm_num, by norm_num, le_rfl, by norm_num, fun x hpos => ?_⟩
    simp only [realSMetric_diag] at hpos ⊢
    by_cases hx : -3 ≤ x ∧ x ≤ 3
    · simp only [T, if_pos hx, sub_self, abs_zero, mul_zero] at hpos
      linarith
    · simp only [T, if_neg hx] at hpos ⊢
      have hdiff : |(x + 1) - x| = 1 := by norm_num
      rw [hdiff, mul_one]
      have hx_out : x < -3 ∨ 3 < x := by
        by_contra h
        push Not at h
        exact hx h
      have h2x : 2 ≤ (1 / 2 : ℝ) * (2 * |x - 0|) := by
        rw [sub_zero]
        rcases hx_out with hx1 | hx2
        · rw [abs_of_neg (by linarith)]; linarith
        · rw [abs_of_pos (by linarith)]; linarith
      exact le_max_of_le_left h2x
  have hρ : rho realSMetricSpace T = 2 := by
    let R := {d : ℝ | ∃ x : ℝ, T x ≠ x ∧ d = realSMetricSpace.S (T x) (T x) x}
    have h2_mem : (2 : ℝ) ∈ R := ⟨4, by norm_num [T], by rw [realSMetric_diag]; norm_num [T]⟩
    have h_eq2 : ∀ d ∈ R, d = 2 := by
      rintro d ⟨x, hne, rfl⟩
      rw [realSMetric_diag]
      by_cases hx : -3 ≤ x ∧ x ≤ 3
      · exfalso; apply hne; simp [T, hx]
      · simp [T, hx]
    have hbdd : BddBelow R := ⟨2, fun d hd => (h_eq2 d hd).ge⟩
    exact le_antisymm (csInf_le hbdd h2_mem) (le_csInf ⟨2, h2_mem⟩ fun d hd => (h_eq2 d hd).ge)
  have hcirc : ∀ x ∈ fixedCircle realSMetricSpace 0 2, T x = x := by
    rw [← hρ]
    refine fixed_circle_theorem realSMetricSpace hZ ?_
    intro x hx
    rw [hρ] at hx ⊢
    change realSMetricSpace.S x x 0 = 2 at hx
    rw [realSMetric_diag, sub_zero] at hx
    have habs : |x| = 1 := by linarith
    have hx3 : -3 ≤ x ∧ x ≤ 3 := by
      rcases abs_eq (by norm_num : (0 : ℝ) ≤ 1) |>.mp habs with rfl | rfl <;> norm_num
    have hTx : T x = x := by simp [T, hx3]
    rw [hTx]
    change realSMetricSpace.S x x 0 ≤ 2
    rw [realSMetric_diag, sub_zero, habs]
    norm_num
  have hdisc : ∀ x ∈ fixedDisc realSMetricSpace 0 2, T x = x := by
    rw [← hρ]
    refine fixed_disc_theorem realSMetricSpace hZ ?_
    intro x hx
    rw [hρ] at hx ⊢
    change realSMetricSpace.S x x 0 ≤ 2 at hx
    rw [realSMetric_diag, sub_zero] at hx
    have hx3 : -3 ≤ x ∧ x ≤ 3 := by
      have hx1 : |x| ≤ 1 := by linarith
      rw [abs_le] at hx1
      exact ⟨by linarith, by linarith⟩
    have hTx : T x = x := by simp [T, hx3]
    rw [hTx]
    change realSMetricSpace.S x x 0 ≤ 2
    rw [realSMetric_diag, sub_zero]
    exact hx
  exact ⟨hZ, hρ, hcirc, hdisc⟩

end

end RhoadesSMetric
