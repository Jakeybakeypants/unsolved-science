import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Analysis.Matrix.Spectrum
import Mathlib.Analysis.CStarAlgebra.Matrix
import Mathlib.Analysis.InnerProductSpace.Positive
import Mathlib.Analysis.Complex.Trigonometric
import Mathlib.Analysis.Convex.Function
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FinCases

/-!
# Formalized Theorems for ARXM-30112 (Matrix Analysis)

Lean 4 formalization of the self-contained theorems from
M. A. Aouichaoui and E.-Y. Lee,
*Solutions to some open problems in matrix analysis*, arXiv:2609.20094v2 (2026):

1. Section 2: Bourin--Lee contraction sum inequality (`bourin_lee_contractions`),
   Aouichaoui--Lee Proposition 2.4 (`prop_2_4_real_sharpness`: optimality of `k / 4`
   for every `k ≥ 2` via real partial symmetries in `M₄(ℝ)`), Theorem 2.2
   (`thm_2_2_complex_odd_sharpness` in `M₃(ℂ)`), and Proposition 2.6
   (`prop_2_6_ordinary_moduli`: `λ₂(|X₁| + |X₂| + |X₃|) = ε` with `X₁ + X₂ + X₃ = I₃`).
2. Section 3: Block positivity (`block_abs_posSemidef`), Theorem 3.1
   (`thm_3_1_sym_modulus_lower`: `λₙ(∑ |X_j|_sym) ≥ 1 / 2` for `|∑ X_j| ≥ I_d`,
   `d ∈ {2n-1, 2n}`), and Proposition 3.2 (`prop_3_2_sym_modulus_sharp` for
   `(3, 2)` and `thm_3_1_sharp_dim6` for `(6, 3)`).
3. Section 4: Proposition 4.4 (`prop_4_4_triple_counterexample`: impossibility of
   the simultaneous triple comparison in `M₂(ℂ)` for `f(t) = t / (1 + t)`).
4. Section 5: Theorem 5.1 (`thm_5_1_block_radius_sharp`: optimality of the
   disk-radius coefficient `1` in positive block matrices in `M₃(ℂ)`).

Note: Section 4 Theorem 4.2 (Aujla--Bourin double inequality via Fulton's majorized
Horn theorem and Buch's Littlewood--Richardson refinement) and Section 6 Theorem 6.2
(multivariate reciprocal Lie--Trotter via Audenaert--Hiai 2016) require background
libraries absent from Mathlib and are covered by the accompanying specification audit
(`SPEC_AUDIT.md`) and exact Python/algebraic verification (`exact_matrix_audit.py`).
-/

noncomputable section

open scoped Matrix MatrixOrder ComplexOrder ComplexConjugate
open Matrix WithLp

namespace MatrixAnalysis

section CoreModulus

variable {𝕜 n : Type*} [RCLike 𝕜] [Fintype n]

/-- Right modulus `|X| = (Xᴴ * X)^{1/2}`. -/
def absMat [DecidableEq n] (X : Matrix n n 𝕜) : Matrix n n 𝕜 :=
  CFC.abs X

/-- Symmetric modulus `|X|_sym = (|X| + |Xᴴ|) / 2`. -/
def symAbsMat [DecidableEq n] (X : Matrix n n 𝕜) : Matrix n n 𝕜 :=
  (1 / 2 : ℝ) • (absMat X + absMat Xᴴ)

lemma absMat_nonneg [DecidableEq n] (X : Matrix n n 𝕜) : 0 ≤ absMat X :=
  CFC.abs_nonneg X

lemma absMat_posSemidef [DecidableEq n] (X : Matrix n n 𝕜) : (absMat X).PosSemidef :=
  (absMat_nonneg X).posSemidef

lemma absMat_isHermitian [DecidableEq n] (X : Matrix n n 𝕜) : (absMat X).IsHermitian :=
  (absMat_posSemidef X).isHermitian

lemma absMat_mul_self [DecidableEq n] (X : Matrix n n 𝕜) : absMat X * absMat X = Xᴴ * X := by
  simpa [absMat, star_eq_conjTranspose] using CFC.abs_mul_abs X

lemma symAbsMat_nonneg [DecidableEq n] (X : Matrix n n 𝕜) : 0 ≤ symAbsMat X := by
  unfold symAbsMat
  exact smul_nonneg (by positivity) (add_nonneg (absMat_nonneg X) (absMat_nonneg Xᴴ))

lemma symAbsMat_posSemidef [DecidableEq n] (X : Matrix n n 𝕜) : (symAbsMat X).PosSemidef :=
  (symAbsMat_nonneg X).posSemidef

lemma symAbsMat_isHermitian [DecidableEq n] (X : Matrix n n 𝕜) : (symAbsMat X).IsHermitian :=
  (symAbsMat_posSemidef X).isHermitian

lemma absMat_eq_of_sq_eq [DecidableEq n] {X P : Matrix n n 𝕜}
    (hP : 0 ≤ P) (hsq : P * P = Xᴴ * X) : absMat X = P := by
  unfold absMat CFC.abs
  rw [CFC.sqrt_eq_iff (star X * X) P (star_mul_self_nonneg X) hP]
  simpa [star_eq_conjTranspose] using hsq

lemma le_iff_re_dotProduct_le {A B : Matrix n n 𝕜} (hA : A.IsHermitian) (hB : B.IsHermitian) :
    A ≤ B ↔ ∀ x : n → 𝕜, RCLike.re (star x ⬝ᵥ A *ᵥ x) ≤ RCLike.re (star x ⬝ᵥ B *ᵥ x) := by
  rw [Matrix.le_iff, Matrix.posSemidef_iff_dotProduct_mulVec]
  constructor
  · intro ⟨_, h⟩ x
    have hx := (RCLike.nonneg_iff.mp (h x)).1
    simpa [sub_mulVec, dotProduct_sub, map_sub, sub_nonneg] using hx
  · intro h
    refine ⟨hB.sub hA, fun x => RCLike.nonneg_iff.mpr ⟨?_, ?_⟩⟩
    · simpa [sub_mulVec, dotProduct_sub, map_sub, sub_nonneg] using h x
    · exact (hB.sub hA).im_star_dotProduct_mulVec_self x

lemma posSemidef_iff_re_dotProduct_nonneg {A : Matrix n n 𝕜} (hA : A.IsHermitian) :
    A.PosSemidef ↔ ∀ x : n → 𝕜, 0 ≤ RCLike.re (star x ⬝ᵥ A *ᵥ x) := by
  rw [← Matrix.nonneg_iff_posSemidef, le_iff_re_dotProduct_le Matrix.isHermitian_zero hA]
  simp

lemma re_dotProduct_conj_mul_eq (M A : Matrix n n ℂ) (x : n → ℂ) :
    RCLike.re (star x ⬝ᵥ (Mᴴ * A * M) *ᵥ x) =
      RCLike.re (star (M *ᵥ x) ⬝ᵥ A *ᵥ (M *ᵥ x)) := by
  rw [Matrix.mul_assoc, ← Matrix.mulVec_mulVec, dotProduct_mulVec,
    Matrix.vecMul_conjTranspose, star_star]
  simp [Matrix.mulVec_mulVec]

lemma le_conj_of_le [DecidableEq n] {A B : Matrix n n ℂ} (h : A ≤ B) (M : Matrix n n ℂ) :
    Mᴴ * A * M ≤ Mᴴ * B * M := by
  rw [Matrix.le_iff] at h ⊢
  have hsub : Mᴴ * B * M - Mᴴ * A * M = Mᴴ * (B - A) * M := by
    simp [Matrix.mul_sub, Matrix.sub_mul]
  rw [hsub]
  exact h.conjTranspose_mul_mul_same M

private lemma rclike_re_ofReal (r : ℝ) : RCLike.re (r : ℂ) = r := by
  simp

private lemma rclike_re_ofReal_mul (r : ℝ) (z : ℂ) :
    RCLike.re ((r : ℂ) * z) = r * RCLike.re z := by
  simp

private lemma rclike_re_star (z : ℂ) : RCLike.re (star z) = RCLike.re z := by
  simp [RCLike.star_def]

private lemma sum_fin_two_support {m : ℕ} (hm : 2 ≤ m) {M : Type*} [AddCommMonoid M] (a b : M) :
    (∑ j : Fin m, if j.1 = 0 then a else if j.1 = 1 then b else 0) = a + b := by
  obtain ⟨m', rfl⟩ : ∃ m', m = m' + 2 := ⟨m - 2, by omega⟩
  rw [Fin.sum_univ_succ, Fin.sum_univ_succ]
  simp

end CoreModulus

section PolarDecomposition

variable {n : Type*} [Fintype n]

private lemma re_dotProduct_self_eq_norm_sq (x : EuclideanSpace ℂ n) :
    RCLike.re (star (x.ofLp) ⬝ᵥ x.ofLp) = ‖x‖ ^ 2 := by
  have h : (star (x.ofLp) ⬝ᵥ x.ofLp : ℂ) = inner ℂ x x := by
    rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
  rw [h, inner_self_eq_norm_sq]

variable [DecidableEq n]

private lemma norm_toEuclideanLin_absMat (S : Matrix n n ℂ) (x : EuclideanSpace ℂ n) :
    ‖Matrix.toLpLin 2 2 (absMat S) x‖ = ‖Matrix.toLpLin 2 2 S x‖ := by
  rw [← sq_eq_sq₀ (norm_nonneg _) (norm_nonneg _)]
  have hM : (absMat S).IsHermitian := absMat_isHermitian S
  have h1 : ‖Matrix.toLpLin 2 2 (absMat S) x‖ ^ 2 =
      RCLike.re (star (x.ofLp) ⬝ᵥ (absMat S * absMat S) *ᵥ x.ofLp) := by
    have hsym : (Matrix.toLpLin 2 2 (absMat S)).IsSymmetric :=
      Matrix.isSymmetric_toEuclideanLin_iff.mpr hM
    have hs : inner ℂ (Matrix.toLpLin 2 2 (absMat S) x) (Matrix.toLpLin 2 2 (absMat S) x) =
        inner ℂ x (Matrix.toLpLin 2 2 (absMat S) (Matrix.toLpLin 2 2 (absMat S) x)) :=
      hsym x (Matrix.toLpLin 2 2 (absMat S) x)
    have hsq : RCLike.re (inner ℂ (Matrix.toLpLin 2 2 (absMat S) x)
        (Matrix.toLpLin 2 2 (absMat S) x)) = ‖Matrix.toLpLin 2 2 (absMat S) x‖ ^ 2 :=
      inner_self_eq_norm_sq _
    rw [← hsq, hs, EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
    simp [Matrix.toLpLin_apply, Matrix.mulVec_mulVec]
  have h2 : ‖Matrix.toLpLin 2 2 S x‖ ^ 2 =
      RCLike.re (star (x.ofLp) ⬝ᵥ (Sᴴ * S) *ᵥ x.ofLp) := by
    have hsq : RCLike.re (inner ℂ (Matrix.toLpLin 2 2 S x) (Matrix.toLpLin 2 2 S x)) =
        ‖Matrix.toLpLin 2 2 S x‖ ^ 2 :=
      inner_self_eq_norm_sq _
    rw [← hsq, EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
    simp [Matrix.toLpLin_apply, ← Matrix.mulVec_mulVec, dotProduct_mulVec,
      Matrix.vecMul_conjTranspose]
  rw [h1, h2, absMat_mul_self]

/-- Polar decomposition for square complex matrices: `S = U * |S|` for a unitary matrix `U`. -/
theorem exists_unitary_mul_absMat (S : Matrix n n ℂ) :
    ∃ U : Matrix n n ℂ, U ∈ Matrix.unitaryGroup n ℂ ∧ S = U * absMat S := by
  let E := EuclideanSpace ℂ n
  let TM : E →ₗ[ℂ] E := Matrix.toLpLin 2 2 (absMat S)
  let TS : E →ₗ[ℂ] E := Matrix.toLpLin 2 2 S
  let R := LinearMap.range TM
  have hnorm : ∀ x : E, ‖TM x‖ = ‖TS x‖ := norm_toEuclideanLin_absMat S
  have hwd : ∀ x₁ x₂ : E, TM x₁ = TM x₂ → TS x₁ = TS x₂ := by
    intro x₁ x₂ h
    have hz : TM (x₁ - x₂) = 0 := by rw [map_sub, h, sub_self]
    have h0 : ‖TS (x₁ - x₂)‖ = 0 := by rw [← hnorm, hz, norm_zero]
    rw [norm_eq_zero, map_sub, sub_eq_zero] at h0
    exact h0
  let pick : R → E := fun y => (LinearMap.mem_range.mp y.2).choose
  have hpick : ∀ y : R, TM (pick y) = (y : E) :=
    fun y => (LinearMap.mem_range.mp y.2).choose_spec
  let L : R →ₗᵢ[ℂ] E :=
    { toFun := fun y => TS (pick y)
      map_add' := fun y₁ y₂ => by
        have hsum : TM (pick y₁ + pick y₂) = TM (pick (y₁ + y₂)) := by
          rw [map_add, hpick y₁, hpick y₂, hpick (y₁ + y₂)]
          rfl
        rw [← map_add]
        exact (hwd _ _ hsum).symm
      map_smul' := fun c y => by
        have hsm : TM (c • pick y) = TM (pick (c • y)) := by
          rw [map_smul, hpick y, hpick (c • y)]
          rfl
        rw [← map_smul]
        exact (hwd _ _ hsm).symm
      norm_map' := fun y => by
        change ‖TS (pick y)‖ = ‖(y : E)‖
        rw [← hnorm, hpick y] }
  let V : E →ₗᵢ[ℂ] E := L.extend
  have hV_apply : ∀ x : E, V (TM x) = TS x := by
    intro x
    have hx : TM x ∈ R := LinearMap.mem_range_self TM x
    change L.extend (⟨TM x, hx⟩ : R) = TS x
    rw [LinearIsometry.extend_apply]
    exact hwd _ x (hpick ⟨TM x, hx⟩)
  let b := (EuclideanSpace.basisFun n ℂ).toBasis
  let U : Matrix n n ℂ := LinearMap.toMatrix b b V.toLinearMap
  have hU_mul : Uᴴ * U = 1 := by
    ext i j
    have hbij : (Uᴴ * U) i j =
        inner ℂ (V (EuclideanSpace.basisFun n ℂ i)) (V (EuclideanSpace.basisFun n ℂ j)) := by
      simp only [U, Matrix.mul_apply, Matrix.conjTranspose_apply, LinearMap.toMatrix_apply,
        b, OrthonormalBasis.coe_toBasis_repr_apply, EuclideanSpace.basisFun_repr, RCLike.star_def]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [mul_comm]
      rfl
    have horth : inner ℂ (EuclideanSpace.basisFun n ℂ i) (EuclideanSpace.basisFun n ℂ j) =
        if i = j then (1 : ℂ) else 0 := by
      by_cases hij : i = j
      · subst hij
        rw [if_pos rfl, inner_self_eq_norm_sq_to_K, (EuclideanSpace.basisFun n ℂ).orthonormal.1 i]
        simp
      · rw [if_neg hij]
        exact (EuclideanSpace.basisFun n ℂ).orthonormal.2 hij
    rw [hbij, V.inner_map_map, horth]
    simp [Matrix.one_apply]
  have hU_mem : U ∈ Matrix.unitaryGroup n ℂ :=
    Matrix.mem_unitaryGroup_iff'.mpr hU_mul
  refine ⟨U, hU_mem, ?_⟩
  apply (Matrix.toLpLin 2 2).injective
  ext x : 1
  have hVmat : Matrix.toLpLin 2 2 U = V.toLinearMap := by
    change Matrix.toEuclideanLin U = V.toLinearMap
    rw [Matrix.toEuclideanLin_eq_toLin_orthonormal]
    exact Matrix.toLin_toMatrix b b V.toLinearMap
  calc
    Matrix.toLpLin 2 2 S x = TS x := rfl
    _ = V (TM x) := (hV_apply x).symm
    _ = Matrix.toLpLin 2 2 U (Matrix.toLpLin 2 2 (absMat S) x) := by rw [hVmat]; rfl
    _ = Matrix.toLpLin 2 2 (U * absMat S) x := by
        rw [Matrix.toLpLin_mul 2 2 2 U (absMat S)]; rfl

lemma absMat_conjTranspose_of_polar {S U : Matrix n n ℂ}
    (hU : U ∈ Matrix.unitaryGroup n ℂ) (hS : S = U * absMat S) :
    absMat Sᴴ = U * absMat S * Uᴴ := by
  have hU1 : Uᴴ * U = 1 := Matrix.mem_unitaryGroup_iff'.mp hU
  have hP : 0 ≤ U * absMat S * Uᴴ := by
    rw [Matrix.nonneg_iff_posSemidef, Matrix.mul_assoc]
    have hP0 := (absMat_posSemidef S).mul_mul_conjTranspose_same U
    simpa [Matrix.mul_assoc] using hP0
  apply absMat_eq_of_sq_eq hP
  have hSS : S * Sᴴ = U * (Sᴴ * S) * Uᴴ := by
    conv_lhs => rw [hS]
    rw [Matrix.conjTranspose_mul, (absMat_isHermitian S).eq]
    calc
      (U * absMat S) * (absMat S * Uᴴ) = U * (absMat S * absMat S) * Uᴴ := by
          simp [Matrix.mul_assoc]
      _ = U * (Sᴴ * S) * Uᴴ := by rw [absMat_mul_self]
  calc
    (U * absMat S * Uᴴ) * (U * absMat S * Uᴴ)
        = U * absMat S * (Uᴴ * U) * absMat S * Uᴴ := by simp [Matrix.mul_assoc]
    _ = U * (absMat S * absMat S) * Uᴴ := by simp [hU1, Matrix.mul_assoc]
    _ = U * (Sᴴ * S) * Uᴴ := by rw [absMat_mul_self]
    _ = S * Sᴴ := hSS.symm
    _ = Sᴴᴴ * Sᴴ := by simp

end PolarDecomposition

section EigenvalueTools

variable {n : Type*} [Fintype n] [DecidableEq n]

/-- Orthonormal basis of eigenvectors indexed by `Fin (Fintype.card n)` in decreasing
eigenvalue order (`eigenvalues₀`). -/
def eigenvectorBasis₀ {A : Matrix n n ℂ} (hA : A.IsHermitian) :
    OrthonormalBasis (Fin (Fintype.card n)) ℂ (EuclideanSpace ℂ n) :=
  hA.eigenvectorBasis.reindex (Fintype.equivOfCardEq (Fintype.card_fin (Fintype.card n))).symm

lemma mulVec_eigenvectorBasis₀ {A : Matrix n n ℂ} (hA : A.IsHermitian) (k : Fin (Fintype.card n)) :
    A *ᵥ (eigenvectorBasis₀ hA k).ofLp =
      (hA.eigenvalues₀ k : ℂ) • (eigenvectorBasis₀ hA k).ofLp := by
  let e := (Fintype.equivOfCardEq (Fintype.card_fin (Fintype.card n)))
  have h := hA.mulVec_eigenvectorBasis (e k)
  simpa [eigenvectorBasis₀, IsHermitian.eigenvalues, e] using h

lemma toLpLin_eigenvectorBasis₀ {A : Matrix n n ℂ} (hA : A.IsHermitian) (k : Fin (Fintype.card n)) :
    Matrix.toLpLin 2 2 A (eigenvectorBasis₀ hA k) =
      (hA.eigenvalues₀ k : ℂ) • eigenvectorBasis₀ hA k := by
  ext i
  have h := congrFun (mulVec_eigenvectorBasis₀ hA k) i
  simpa [Matrix.toLpLin_apply] using h

lemma re_inner_toLpLin_eq_sum {A : Matrix n n ℂ} (hA : A.IsHermitian) (x : EuclideanSpace ℂ n) :
    RCLike.re (inner ℂ x (Matrix.toLpLin 2 2 A x)) =
      ∑ k : Fin (Fintype.card n), hA.eigenvalues₀ k * ‖(eigenvectorBasis₀ hA).repr x k‖ ^ 2 := by
  let b := eigenvectorBasis₀ hA
  have hx : x = ∑ k, b.repr x k • b k := (b.sum_repr x).symm
  have hAx : Matrix.toLpLin 2 2 A x = ∑ k, (b.repr x k * (hA.eigenvalues₀ k : ℂ)) • b k := by
    conv_lhs => rw [hx, map_sum]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [map_smul, toLpLin_eigenvectorBasis₀, smul_smul]
  have hinner : inner ℂ x (Matrix.toLpLin 2 2 A x) =
      ∑ k, (hA.eigenvalues₀ k : ℂ) * (star (b.repr x k) * b.repr x k) := by
    conv_lhs =>
      arg 2; rw [hx]
    conv_lhs =>
      arg 3; rw [hAx]
    rw [sum_inner]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [inner_smul_left, inner_sum, Finset.sum_eq_single k]
    · rw [inner_smul_right]
      have hbkk : inner ℂ (b k) (b k) = (1 : ℂ) := by
        rw [inner_self_eq_norm_sq_to_K, b.orthonormal.1 k]
        simp
      rw [hbkk, mul_one, RCLike.star_def]
      ring
    · intro j _ hjk
      simp [inner_smul_right, b.orthonormal.2 hjk.symm]
    · intro hk
      exact absurd (Finset.mem_univ k) hk
  rw [hinner, map_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  have hsq : star (b.repr x k) * b.repr x k = ((‖b.repr x k‖ ^ 2 : ℝ) : ℂ) := by
    rw [RCLike.star_def, Complex.conj_mul']
    norm_cast
  rw [hsq, ← Complex.ofReal_mul]
  exact Complex.ofReal_re _

lemma norm_sq_eq_sum_repr {A : Matrix n n ℂ} (hA : A.IsHermitian) (x : EuclideanSpace ℂ n) :
    ‖x‖ ^ 2 = ∑ k : Fin (Fintype.card n), ‖(eigenvectorBasis₀ hA).repr x k‖ ^ 2 := by
  have h := (eigenvectorBasis₀ hA).repr.norm_map x
  rw [← h, EuclideanSpace.norm_sq_eq]

/-- Global Rayleigh upper bound: `Re ⟨x, A x⟩ ≤ λ₀(A) ‖x‖²`. -/
lemma re_dotProduct_le_eigenvalues₀_zero [Nonempty n] {A : Matrix n n ℂ} (hA : A.IsHermitian)
    (x : n → ℂ) :
    RCLike.re (star x ⬝ᵥ A *ᵥ x) ≤
      hA.eigenvalues₀ ⟨0, Fintype.card_pos⟩ * RCLike.re (star x ⬝ᵥ x) := by
  let ex : EuclideanSpace ℂ n := toLp 2 x
  have h1 : RCLike.re (star x ⬝ᵥ A *ᵥ x) = RCLike.re (inner ℂ ex (Matrix.toLpLin 2 2 A ex)) := by
    rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
    rfl
  have h2 : RCLike.re (star x ⬝ᵥ x) = ‖ex‖ ^ 2 := (re_dotProduct_self_eq_norm_sq ex)
  rw [h1, h2, re_inner_toLpLin_eq_sum hA ex, norm_sq_eq_sum_repr hA ex, Finset.mul_sum]
  refine Finset.sum_le_sum fun k _ => ?_
  exact mul_le_mul_of_nonneg_right (hA.eigenvalues₀_antitone (Fin.zero_le k)) (sq_nonneg _)

/-- Global Rayleigh lower bound: `λ_{d-1}(A) ‖x‖² ≤ Re ⟨x, A x⟩`. -/
lemma eigenvalues₀_last_le_re_dotProduct [Nonempty n] {A : Matrix n n ℂ} (hA : A.IsHermitian)
    (x : n → ℂ) :
    hA.eigenvalues₀ ⟨Fintype.card n - 1, Nat.sub_lt Fintype.card_pos one_pos⟩ *
        RCLike.re (star x ⬝ᵥ x) ≤
      RCLike.re (star x ⬝ᵥ A *ᵥ x) := by
  let ex : EuclideanSpace ℂ n := toLp 2 x
  have h1 : RCLike.re (star x ⬝ᵥ A *ᵥ x) = RCLike.re (inner ℂ ex (Matrix.toLpLin 2 2 A ex)) := by
    rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
    rfl
  have h2 : RCLike.re (star x ⬝ᵥ x) = ‖ex‖ ^ 2 := (re_dotProduct_self_eq_norm_sq ex)
  rw [h1, h2, re_inner_toLpLin_eq_sum hA ex, norm_sq_eq_sum_repr hA ex, Finset.mul_sum]
  refine Finset.sum_le_sum fun k _ => ?_
  have hk : k ≤ ⟨Fintype.card n - 1, Nat.sub_lt Fintype.card_pos one_pos⟩ :=
    Nat.le_pred_of_lt k.2
  exact mul_le_mul_of_nonneg_right (hA.eigenvalues₀_antitone hk) (sq_nonneg _)

/-- Rayleigh lower bound for `λ₀`: for any unit vector `v`, `Re ⟨v, A v⟩ ≤ λ₀(A)`. -/
lemma re_dotProduct_le_eigenvalues₀_zero_of_unit [Nonempty n] {A : Matrix n n ℂ}
    (hA : A.IsHermitian) {v : n → ℂ} (hv : RCLike.re (star v ⬝ᵥ v) = 1) :
    RCLike.re (star v ⬝ᵥ A *ᵥ v) ≤ hA.eigenvalues₀ ⟨0, Fintype.card_pos⟩ := by
  have h := re_dotProduct_le_eigenvalues₀_zero hA v
  rwa [hv, mul_one] at h

/-- If `c • 1 ≤ A` for Hermitian `A`, then every eigenvalue is `≥ c`. -/
lemma le_eigenvalues₀_of_smul_one_le [Nonempty n] {A : Matrix n n ℂ} (hA : A.IsHermitian)
    {c : ℝ} (hc : c • (1 : Matrix n n ℂ) ≤ A) (k : Fin (Fintype.card n)) :
    c ≤ hA.eigenvalues₀ k := by
  have hc_her : (c • (1 : Matrix n n ℂ)).IsHermitian := by
    rw [RCLike.real_smul_eq_coe_smul (K := ℂ)]
    exact Matrix.isHermitian_one.smul (Complex.conj_ofReal c)
  have hq := (le_iff_re_dotProduct_le hc_her hA).mp hc
  let v : n → ℂ := (eigenvectorBasis₀ hA k).ofLp
  have hv_norm : ‖eigenvectorBasis₀ hA k‖ = 1 :=
    (eigenvectorBasis₀ hA).orthonormal.1 k
  have hv1 : RCLike.re (star v ⬝ᵥ v) = 1 := by
    have h := re_dotProduct_self_eq_norm_sq (eigenvectorBasis₀ hA k)
    rw [hv_norm, one_pow] at h
    exact h
  have hvA : RCLike.re (star v ⬝ᵥ A *ᵥ v) = hA.eigenvalues₀ k := by
    rw [mulVec_eigenvectorBasis₀ hA k, dotProduct_smul, smul_eq_mul,
      rclike_re_ofReal_mul, hv1, mul_one]
  have hvc : RCLike.re (star v ⬝ᵥ (c • (1 : Matrix n n ℂ)) *ᵥ v) = c := by
    rw [RCLike.real_smul_eq_coe_smul (K := ℂ), Matrix.smul_mulVec, Matrix.one_mulVec,
      dotProduct_smul, smul_eq_mul, RCLike.re_ofReal_mul, hv1, mul_one]
  have hqv := hq v
  rwa [hvc, hvA] at hqv

/-- If `A ≤ c • 1` for Hermitian `A`, then every eigenvalue is `≤ c`. -/
lemma eigenvalues₀_le_of_le_smul_one [Nonempty n] {A : Matrix n n ℂ} (hA : A.IsHermitian)
    {c : ℝ} (hc : A ≤ c • (1 : Matrix n n ℂ)) (k : Fin (Fintype.card n)) :
    hA.eigenvalues₀ k ≤ c := by
  have hc_her : (c • (1 : Matrix n n ℂ)).IsHermitian := by
    rw [RCLike.real_smul_eq_coe_smul (K := ℂ)]
    exact Matrix.isHermitian_one.smul (Complex.conj_ofReal c)
  have hq := (le_iff_re_dotProduct_le hA hc_her).mp hc
  let v : n → ℂ := (eigenvectorBasis₀ hA k).ofLp
  have hv_norm : ‖eigenvectorBasis₀ hA k‖ = 1 :=
    (eigenvectorBasis₀ hA).orthonormal.1 k
  have hv1 : RCLike.re (star v ⬝ᵥ v) = 1 := by
    have h := re_dotProduct_self_eq_norm_sq (eigenvectorBasis₀ hA k)
    rw [hv_norm, one_pow] at h
    exact h
  have hvA : RCLike.re (star v ⬝ᵥ A *ᵥ v) = hA.eigenvalues₀ k := by
    rw [mulVec_eigenvectorBasis₀ hA k, dotProduct_smul, smul_eq_mul,
      rclike_re_ofReal_mul, hv1, mul_one]
  have hvc : RCLike.re (star v ⬝ᵥ (c • (1 : Matrix n n ℂ)) *ᵥ v) = c := by
    rw [RCLike.real_smul_eq_coe_smul (K := ℂ), Matrix.smul_mulVec, Matrix.one_mulVec,
      dotProduct_smul, smul_eq_mul, RCLike.re_ofReal_mul, hv1, mul_one]
  have hqv := hq v
  rwa [hvc, hvA] at hqv

lemma eigenvalues₀_eq_of_charpoly {A B : Matrix n n ℂ}
    (hA : A.IsHermitian) (hB : B.IsHermitian) (hc : A.charpoly = B.charpoly) :
    hA.eigenvalues₀ = hB.eigenvalues₀ := by
  rw [← List.ofFn_inj, ← hA.sort_roots_charpoly_eq_eigenvalues₀,
    ← hB.sort_roots_charpoly_eq_eigenvalues₀, hc]

lemma eigenvalues₀_conj_unitary {A U : Matrix n n ℂ}
    (hA : A.IsHermitian) (hU : U ∈ Matrix.unitaryGroup n ℂ) :
    have hUAU : (Uᴴ * A * U).IsHermitian := by
      rw [Matrix.IsHermitian, Matrix.conjTranspose_mul, Matrix.conjTranspose_mul,
        Matrix.conjTranspose_conjTranspose, hA.eq, Matrix.mul_assoc]
    hUAU.eigenvalues₀ = hA.eigenvalues₀ := by
  intro hUAU
  apply eigenvalues₀_eq_of_charpoly hUAU hA
  rw [Matrix.mul_assoc, Matrix.charpoly_mul_comm, Matrix.mul_assoc,
    show U * Uᴴ = 1 from Matrix.mem_unitaryGroup_iff.mp hU, Matrix.mul_one]

lemma eigenvalues₀_smul_nonneg {A : Matrix n n ℂ} (hA : A.IsHermitian) {c : ℝ} (hc : 0 ≤ c) :
    have hcA : (c • A).IsHermitian := by
      rw [RCLike.real_smul_eq_coe_smul (K := ℂ)]
      exact hA.smul (Complex.conj_ofReal c)
    hcA.eigenvalues₀ = fun i => c * hA.eigenvalues₀ i := by
  intro hcA
  let e := (Fintype.equivOfCardEq (Fintype.card_fin (Fintype.card n))).symm
  have hdiag : c • A = Unitary.conjStarAlgAut ℂ _ hA.eigenvectorUnitary
      (diagonal (RCLike.ofReal ∘ (fun i => c * hA.eigenvalues i))) := by
    conv_lhs => rw [hA.spectral_theorem, RCLike.real_smul_eq_coe_smul (K := ℂ), ← map_smul]
    congr 1
    ext i j
    simp [diagonal_apply, Function.comp_def]
  have hchar : (c • A).charpoly =
      ∏ i : Fin (Fintype.card n), (Polynomial.X - Polynomial.C (RCLike.ofReal (c * hA.eigenvalues₀ i))) := by
    have hcA_eq : (c • A).charpoly =
        (diagonal (RCLike.ofReal ∘ (fun i => c * hA.eigenvalues i))).charpoly := by
      conv_lhs => rw [hdiag, Unitary.conjStarAlgAut_apply, Matrix.charpoly_mul_comm,
        ← Matrix.mul_assoc, Unitary.coe_star_mul_self, Matrix.one_mul]
    rw [hcA_eq, Matrix.charpoly_diagonal]
    refine Fintype.prod_equiv e _ _ fun i => ?_
    simp [IsHermitian.eigenvalues, e]
  have hroots : (c • A).charpoly.roots =
      Multiset.map (RCLike.ofReal ∘ (fun i => c * hA.eigenvalues₀ i)) Finset.univ.val := by
    rw [hchar, Polynomial.roots_prod]
    · simp only [Polynomial.roots_X_sub_C, Multiset.bind_singleton]
      rfl
    · rw [Finset.prod_ne_zero_iff]
      intro a _
      exact Polynomial.X_sub_C_ne_zero _
  have hanti : Antitone (fun i => c * hA.eigenvalues₀ i) :=
    fun _ _ hab => mul_le_mul_of_nonneg_left (hA.eigenvalues₀_antitone hab) hc
  have hsort : ((c • A).charpoly.roots.map RCLike.re).sort (· ≥ ·) =
      List.ofFn (fun i => c * hA.eigenvalues₀ i) := by
    simp_rw [hroots, Fin.univ_val_map, Multiset.map_coe, List.map_ofFn,
      Function.comp_def, RCLike.ofReal_re, Multiset.coe_sort]
    apply List.mergeSort_of_pairwise
    simp_rw [decide_eq_true_eq, ← List.sortedGE_iff_pairwise]
    exact hanti.sortedGE_ofFn
  rw [← List.ofFn_inj, ← hcA.sort_roots_charpoly_eq_eigenvalues₀, hsort]

private def subspaceGe {A : Matrix n n ℂ} (hA : A.IsHermitian) (i : Fin (Fintype.card n)) :
    Submodule ℂ (EuclideanSpace ℂ n) where
  carrier := {x | ∀ k : Fin (Fintype.card n), k < i → (eigenvectorBasis₀ hA).repr x k = 0}
  zero_mem' k _ := by simp
  add_mem' hx hy k hk := by simp [hx k hk, hy k hk]
  smul_mem' c x hx k hk := by simp [hx k hk]

private def subspaceLe {A : Matrix n n ℂ} (hA : A.IsHermitian) (m : Fin (Fintype.card n)) :
    Submodule ℂ (EuclideanSpace ℂ n) where
  carrier := {x | ∀ k : Fin (Fintype.card n), m < k → (eigenvectorBasis₀ hA).repr x k = 0}
  zero_mem' k _ := by simp
  add_mem' hx hy k hk := by simp [hx k hk, hy k hk]
  smul_mem' c x hx k hk := by simp [hx k hk]

private lemma finrank_subspaceGe {A : Matrix n n ℂ} (hA : A.IsHermitian)
    (i : Fin (Fintype.card n)) :
    Module.finrank ℂ (subspaceGe hA i) = Fintype.card n - i.1 := by
  let b := eigenvectorBasis₀ hA
  let e : subspaceGe hA i ≃ₗ[ℂ] ({k : Fin (Fintype.card n) // i ≤ k} → ℂ) :=
    { toFun := fun x k => b.repr x.1 k.1
      map_add' := fun x y => by ext k; simp
      map_smul' := fun c x => by ext k; simp
      invFun := fun f =>
        ⟨b.repr.symm (toLp 2 fun k => if hk : i ≤ k then f ⟨k, hk⟩ else 0), by
          intro k hk
          simp [b, not_le.mpr hk]⟩
      left_inv := fun x => by
        ext1
        apply b.repr.injective
        ext k
        simp only [LinearIsometryEquiv.apply_symm_apply, PiLp.toLp_apply]
        split_ifs with hk
        · rfl
        · exact (x.2 k (lt_of_not_ge hk)).symm
      right_inv := fun f => by
        ext k
        simp [dif_pos k.2] }
  rw [LinearEquiv.finrank_eq e, Module.finrank_fintype_fun_eq_card]
  have hcard : Fintype.card {k : Fin (Fintype.card n) // i ≤ k} = Fintype.card n - i.1 := by
    rw [Fintype.card_subtype]
    have hset : Finset.univ.filter (fun k : Fin (Fintype.card n) => i ≤ k) =
        Finset.Ici i := by ext k; simp
    rw [hset, Fin.card_Ici]
  exact hcard

private lemma finrank_subspaceLe {A : Matrix n n ℂ} (hA : A.IsHermitian)
    (m : Fin (Fintype.card n)) :
    Module.finrank ℂ (subspaceLe hA m) = m.1 + 1 := by
  let b := eigenvectorBasis₀ hA
  let e : subspaceLe hA m ≃ₗ[ℂ] ({k : Fin (Fintype.card n) // k ≤ m} → ℂ) :=
    { toFun := fun x k => b.repr x.1 k.1
      map_add' := fun x y => by ext k; simp
      map_smul' := fun c x => by ext k; simp
      invFun := fun f =>
        ⟨b.repr.symm (toLp 2 fun k => if hk : k ≤ m then f ⟨k, hk⟩ else 0), by
          intro k hk
          simp [b, not_le.mpr hk]⟩
      left_inv := fun x => by
        ext1
        apply b.repr.injective
        ext k
        simp only [LinearIsometryEquiv.apply_symm_apply, PiLp.toLp_apply]
        split_ifs with hk
        · rfl
        · exact (x.2 k (lt_of_not_ge hk)).symm
      right_inv := fun f => by
        ext k
        simp [dif_pos k.2] }
  rw [LinearEquiv.finrank_eq e, Module.finrank_fintype_fun_eq_card]
  have hcard : Fintype.card {k : Fin (Fintype.card n) // k ≤ m} = m.1 + 1 := by
    rw [Fintype.card_subtype]
    have hset : Finset.univ.filter (fun k : Fin (Fintype.card n) => k ≤ m) =
        Finset.Iic m := by ext k; simp
    rw [hset, Fin.card_Iic]
  exact hcard

private lemma re_inner_le_of_mem_subspaceGe {A : Matrix n n ℂ} (hA : A.IsHermitian)
    {i : Fin (Fintype.card n)} {x : EuclideanSpace ℂ n} (hx : x ∈ subspaceGe hA i) :
    RCLike.re (inner ℂ x (Matrix.toLpLin 2 2 A x)) ≤ hA.eigenvalues₀ i * ‖x‖ ^ 2 := by
  rw [re_inner_toLpLin_eq_sum hA x, norm_sq_eq_sum_repr hA x, Finset.mul_sum]
  refine Finset.sum_le_sum fun k _ => ?_
  by_cases hk : k < i
  · simp [hx k hk]
  · exact mul_le_mul_of_nonneg_right (hA.eigenvalues₀_antitone (le_of_not_gt hk)) (sq_nonneg _)

private lemma eigenvalues₀_le_re_inner_of_mem_subspaceLe {A : Matrix n n ℂ} (hA : A.IsHermitian)
    {m : Fin (Fintype.card n)} {x : EuclideanSpace ℂ n} (hx : x ∈ subspaceLe hA m) :
    hA.eigenvalues₀ m * ‖x‖ ^ 2 ≤ RCLike.re (inner ℂ x (Matrix.toLpLin 2 2 A x)) := by
  rw [re_inner_toLpLin_eq_sum hA x, norm_sq_eq_sum_repr hA x, Finset.mul_sum]
  refine Finset.sum_le_sum fun k _ => ?_
  by_cases hk : m < k
  · simp [hx k hk]
  · exact mul_le_mul_of_nonneg_right (hA.eigenvalues₀_antitone (le_of_not_gt hk)) (sq_nonneg _)

/-- **Weyl's eigenvalue inequality**: for Hermitian matrices `A, B` of size `d` and
`i + j < d`, `λ_{i+j}(A + B) ≤ λ_i(A) + λ_j(B)` (0-indexed decreasing eigenvalues). -/
theorem weyl_eigenvalues₀_add_le {A B : Matrix n n ℂ}
    (hA : A.IsHermitian) (hB : B.IsHermitian)
    (i j : Fin (Fintype.card n)) (hij : i.1 + j.1 < Fintype.card n) :
    (hA.add hB).eigenvalues₀ ⟨i.1 + j.1, hij⟩ ≤ hA.eigenvalues₀ i + hB.eigenvalues₀ j := by
  let N := Fintype.card n
  let E := EuclideanSpace ℂ n
  have hE : Module.finrank ℂ E = N := finrank_euclideanSpace
  let VA : Submodule ℂ E := subspaceGe hA i
  let VB : Submodule ℂ E := subspaceGe hB j
  let VC : Submodule ℂ E := subspaceLe (hA.add hB) ⟨i.1 + j.1, hij⟩
  have hVA : Module.finrank ℂ ↥VA = N - i.1 := finrank_subspaceGe hA i
  have hVB : Module.finrank ℂ ↥VB = N - j.1 := finrank_subspaceGe hB j
  have hVC : Module.finrank ℂ ↥VC = i.1 + j.1 + 1 := finrank_subspaceLe (hA.add hB) ⟨i.1 + j.1, hij⟩
  have hsup1 : Module.finrank ℂ ↥(VA ⊔ VB) ≤ N := hE ▸ Submodule.finrank_le (VA ⊔ VB)
  have hdim1 := Submodule.finrank_sup_add_finrank_inf_eq VA VB
  have hVAB : N - i.1 - j.1 ≤ Module.finrank ℂ ↥(VA ⊓ VB) := by omega
  have hsup2 : Module.finrank ℂ ↥((VA ⊓ VB) ⊔ VC) ≤ N := hE ▸ Submodule.finrank_le ((VA ⊓ VB) ⊔ VC)
  have hdim2 := Submodule.finrank_sup_add_finrank_inf_eq (VA ⊓ VB) VC
  have hpos : 0 < Module.finrank ℂ ↥((VA ⊓ VB) ⊓ VC) := by omega
  have hne : (VA ⊓ VB) ⊓ VC ≠ ⊥ := by
    intro hbot
    rw [hbot, finrank_bot] at hpos
    exact Nat.lt_irrefl 0 hpos
  obtain ⟨x, hx, hx0⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hne
  have hxA : x ∈ VA := hx.1.1
  have hxB : x ∈ VB := hx.1.2
  have hxC : x ∈ VC := hx.2
  have hnorm_pos : 0 < ‖x‖ ^ 2 := sq_pos_of_pos (norm_pos_iff.mpr hx0)
  have hC_bound := eigenvalues₀_le_re_inner_of_mem_subspaceLe (hA.add hB) hxC
  have hA_bound := re_inner_le_of_mem_subspaceGe hA hxA
  have hB_bound := re_inner_le_of_mem_subspaceGe hB hxB
  have hlin : RCLike.re (inner ℂ x (Matrix.toLpLin 2 2 (A + B) x)) =
      RCLike.re (inner ℂ x (Matrix.toLpLin 2 2 A x)) +
      RCLike.re (inner ℂ x (Matrix.toLpLin 2 2 B x)) := by
    rw [map_add, LinearMap.add_apply, inner_add_right, map_add]
  have hmul : (hA.add hB).eigenvalues₀ ⟨i.1 + j.1, hij⟩ * ‖x‖ ^ 2 ≤
      (hA.eigenvalues₀ i + hB.eigenvalues₀ j) * ‖x‖ ^ 2 := by
    linarith
  exact le_of_mul_le_mul_right hmul hnorm_pos

/-- **Weyl eigenvalue monotonicity**: if `A ≤ B` for Hermitian `A, B`, then `λ_k(A) ≤ λ_k(B)`. -/
theorem eigenvalues₀_mono_of_le {A B : Matrix n n ℂ}
    (hA : A.IsHermitian) (hB : B.IsHermitian) (hle : A ≤ B) (k : Fin (Fintype.card n)) :
    hA.eigenvalues₀ k ≤ hB.eigenvalues₀ k := by
  have : Nonempty n := ⟨(Fintype.equivOfCardEq (Fintype.card_fin (Fintype.card n))) ⟨0, k.pos⟩⟩
  have hsub_nonpos : A - B ≤ 0 := by
    rw [Matrix.le_iff] at hle ⊢
    simpa [sub_zero, neg_sub] using hle
  have hsub_her : (A - B).IsHermitian := hA.sub hB
  have h0_le : hsub_her.eigenvalues₀ ⟨0, Fintype.card_pos⟩ ≤ 0 := by
    have hq := (le_iff_re_dotProduct_le hsub_her Matrix.isHermitian_zero).mp hsub_nonpos
    let v : n → ℂ := (eigenvectorBasis₀ hsub_her ⟨0, Fintype.card_pos⟩).ofLp
    have hv_norm : ‖eigenvectorBasis₀ hsub_her ⟨0, Fintype.card_pos⟩‖ = 1 :=
      (eigenvectorBasis₀ hsub_her).orthonormal.1 _
    have hv1 : RCLike.re (star v ⬝ᵥ v) = 1 := by
      have h := re_dotProduct_self_eq_norm_sq (eigenvectorBasis₀ hsub_her ⟨0, Fintype.card_pos⟩)
      rw [hv_norm, one_pow] at h
      exact h
    have hvA : RCLike.re (star v ⬝ᵥ (A - B) *ᵥ v) =
        hsub_her.eigenvalues₀ ⟨0, Fintype.card_pos⟩ := by
      rw [mulVec_eigenvectorBasis₀ hsub_her _, dotProduct_smul, smul_eq_mul,
        rclike_re_ofReal_mul, hv1, mul_one]
    have hqv := hq v
    simpa [hvA] using hqv
  have hk_add : k.1 + 0 < Fintype.card n := by simp [k.2]
  have hw := weyl_eigenvalues₀_add_le hB hsub_her k ⟨0, Fintype.card_pos⟩ hk_add
  have hAeq : B + (A - B) = A := add_sub_cancel B A
  have hsum_eq : (hB.add hsub_her).eigenvalues₀ ⟨k.1 + 0, hk_add⟩ = hA.eigenvalues₀ k := by
    have hcp : (B + (A - B)).charpoly = A.charpoly := by rw [hAeq]
    have he := congrFun (eigenvalues₀_eq_of_charpoly (hB.add hsub_her) hA hcp) k
    exact he
  linarith

lemma eigenvalues₀_diagonal_of_antitone {d : ℕ} (v : Fin d → ℝ) (hv : Antitone v) :
    let D : Matrix (Fin d) (Fin d) ℂ := diagonal (fun i => (v i : ℂ))
    have hD : D.IsHermitian := by
      ext i j; by_cases hij : i = j <;> simp [D, hij, eq_comm]
    ∀ i : Fin d, hD.eigenvalues₀ ⟨i.1, by simp⟩ = v i := by
  intro D hD
  have hchar : D.charpoly = ∏ i : Fin d, (Polynomial.X - Polynomial.C (RCLike.ofReal (v i))) := by
    simp [D, Matrix.charpoly_diagonal]
  have hroots : D.charpoly.roots =
      Multiset.map (RCLike.ofReal ∘ v) Finset.univ.val := by
    rw [hchar, Polynomial.roots_prod]
    · simp only [Polynomial.roots_X_sub_C, Multiset.bind_singleton]
      rfl
    · rw [Finset.prod_ne_zero_iff]
      intro a _
      exact Polynomial.X_sub_C_ne_zero _
  have hsort : (D.charpoly.roots.map RCLike.re).sort (· ≥ ·) = List.ofFn v := by
    simp_rw [hroots, Fin.univ_val_map, Multiset.map_coe, List.map_ofFn,
      Function.comp_def, RCLike.ofReal_re, Multiset.coe_sort]
    apply List.mergeSort_of_pairwise
    simp_rw [decide_eq_true_eq, ← List.sortedGE_iff_pairwise]
    exact hv.sortedGE_ofFn
  have hlist : List.ofFn hD.eigenvalues₀ = List.ofFn v := by
    rw [← hD.sort_roots_charpoly_eq_eigenvalues₀, hsort]
  intro i
  have hhi : i.1 < Fintype.card (Fin d) := by simp
  have hget := congrArg (fun l : List ℝ => l[i.1]?) hlist
  simp only [List.getElem?_ofFn, i.2, hhi, ↓reduceDIte, Option.some.injEq] at hget
  exact hget

lemma eigenvalues₀_diagonal_fin3 {d₀ d₁ d₂ : ℝ} (h01 : d₁ ≤ d₀) (h12 : d₂ ≤ d₁) :
    let D : Matrix (Fin 3) (Fin 3) ℂ := diagonal (fun i => ((![d₀, d₁, d₂] i : ℝ) : ℂ))
    have hD : D.IsHermitian := by
      ext i j; by_cases hij : i = j <;> simp [D, hij, eq_comm]
    ∀ i : Fin 3, hD.eigenvalues₀ ⟨i.1, by simp⟩ = ![d₀, d₁, d₂] i := by
  intro D hD
  have hanti : Antitone (![d₀, d₁, d₂] : Fin 3 → ℝ) := by
    intro i j hij
    fin_cases i <;> fin_cases j <;> (simp_all; try linarith)
  exact eigenvalues₀_diagonal_of_antitone ![d₀, d₁, d₂] hanti

end EigenvalueTools

section Section2Contractions

open scoped Matrix.Norms.L2Operator

private lemma absMat_sq_le_absMat_of_norm_le_one {n : Type*} [Fintype n] [DecidableEq n]
    {B : Matrix n n ℂ} (hB : ‖B‖ ≤ 1) :
    absMat B * absMat B ≤ absMat B := by
  by_cases hn : IsEmpty n
  · exact le_of_eq (Subsingleton.elim _ _)
  · rw [not_isEmpty_iff] at hn
    let M := absMat B
    have hM : M.IsHermitian := absMat_isHermitian B
    have hM_sq_her : (M * M).IsHermitian := by
      rw [Matrix.IsHermitian, Matrix.conjTranspose_mul, hM.eq]
    have hM_nn : (0 : Matrix n n ℂ) ≤ M := absMat_nonneg B
    have hM2_le : M * M ≤ 1 := by
      rw [le_iff_re_dotProduct_le hM_sq_her Matrix.isHermitian_one]
      intro x
      have hsq : RCLike.re (star x ⬝ᵥ (M * M) *ᵥ x) = ‖Matrix.toLpLin 2 2 B (toLp 2 x)‖ ^ 2 := by
        have h := norm_toEuclideanLin_absMat B (toLp 2 x)
        have hM_sq : ‖Matrix.toLpLin 2 2 M (toLp 2 x)‖ ^ 2 =
            RCLike.re (star x ⬝ᵥ (M * M) *ᵥ x) := by
          have hsym := Matrix.isSymmetric_toEuclideanLin_iff.mpr hM
          have hinner : RCLike.re (inner ℂ (Matrix.toLpLin 2 2 M (toLp 2 x))
              (Matrix.toLpLin 2 2 M (toLp 2 x))) = ‖Matrix.toLpLin 2 2 M (toLp 2 x)‖ ^ 2 :=
            inner_self_eq_norm_sq _
          rw [← hinner, hsym (toLp 2 x) _, EuclideanSpace.inner_eq_star_dotProduct,
            dotProduct_comm]
          simp [Matrix.toLpLin_apply, Matrix.mulVec_mulVec]
        rw [← hM_sq, h]
      rw [hsq]
      have hop : ‖Matrix.toLpLin 2 2 B (toLp 2 x)‖ ≤ ‖B‖ * ‖toLp (p := 2) x‖ := by
        simpa [Matrix.toLpLin_apply] using Matrix.l2_opNorm_mulVec B (toLp 2 x)
      have hop1 : ‖Matrix.toLpLin 2 2 B (toLp 2 x)‖ ≤ ‖toLp (p := 2) x‖ :=
        hop.trans (mul_le_of_le_one_left (norm_nonneg _) hB)
      have hsq1 : ‖Matrix.toLpLin 2 2 B (toLp 2 x)‖ ^ 2 ≤ ‖toLp (p := 2) x‖ ^ 2 :=
        pow_le_pow_left₀ (norm_nonneg _) hop1 2
      have hx_norm : ‖toLp (p := 2) x‖ ^ 2 = RCLike.re (star x ⬝ᵥ (1 : Matrix n n ℂ) *ᵥ x) := by
        simpa using (re_dotProduct_self_eq_norm_sq (toLp 2 x)).symm
      exact hsq1.trans_eq hx_norm
    have hM_ev_nonneg : ∀ k : Fin (Fintype.card n), 0 ≤ hM.eigenvalues₀ k := by
      intro k
      exact le_eigenvalues₀_of_smul_one_le hM (by simpa using hM_nn) k
    have hM_ev_le_one : ∀ k : Fin (Fintype.card n), hM.eigenvalues₀ k ≤ 1 := by
      intro k
      have hq := (le_iff_re_dotProduct_le hM_sq_her Matrix.isHermitian_one).mp hM2_le
      let v : n → ℂ := (eigenvectorBasis₀ hM k).ofLp
      have hv_norm : RCLike.re (star v ⬝ᵥ v) = 1 := by
        have h := re_dotProduct_self_eq_norm_sq (eigenvectorBasis₀ hM k)
        rw [(eigenvectorBasis₀ hM).orthonormal.1 k, one_pow] at h
        exact h
      have hMv : (M * M) *ᵥ v = ((hM.eigenvalues₀ k ^ 2 : ℝ) : ℂ) • v := by
        rw [← Matrix.mulVec_mulVec, mulVec_eigenvectorBasis₀ hM k, Matrix.mulVec_smul,
          mulVec_eigenvectorBasis₀ hM k, smul_smul, ← sq]
        push_cast; rfl
      have hqv := hq v
      have lhs_eq : RCLike.re (star v ⬝ᵥ (M * M) *ᵥ v) = (hM.eigenvalues₀ k) ^ 2 := by
        rw [hMv, dotProduct_smul, smul_eq_mul, rclike_re_ofReal_mul, hv_norm, mul_one]
      have rhs_eq : RCLike.re (star v ⬝ᵥ (1 : Matrix n n ℂ) *ᵥ v) = 1 := by
        simpa using hv_norm
      rw [lhs_eq, rhs_eq] at hqv
      nlinarith [hM_ev_nonneg k]
    rw [le_iff_re_dotProduct_le hM_sq_her hM]
    intro x
    let ex : EuclideanSpace ℂ n := toLp 2 x
    have h_lhs : RCLike.re (star x ⬝ᵥ (M * M) *ᵥ x) =
        ∑ k : Fin (Fintype.card n), (hM.eigenvalues₀ k) ^ 2 * ‖(eigenvectorBasis₀ hM).repr ex k‖ ^ 2 := by
      have hinner : RCLike.re (star x ⬝ᵥ (M * M) *ᵥ x) =
          RCLike.re (inner ℂ (Matrix.toLpLin 2 2 M ex) (Matrix.toLpLin 2 2 M ex)) := by
        have hsym := Matrix.isSymmetric_toEuclideanLin_iff.mpr hM
        rw [hsym ex _, EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
        simp [Matrix.toLpLin_apply, Matrix.mulVec_mulVec, ex]
      rw [hinner, inner_self_eq_norm_sq, ← (eigenvectorBasis₀ hM).repr.norm_map,
        EuclideanSpace.norm_sq_eq]
      refine Finset.sum_congr rfl fun k _ => ?_
      have hrepr : (eigenvectorBasis₀ hM).repr (Matrix.toLpLin 2 2 M ex) k =
          (hM.eigenvalues₀ k : ℂ) * (eigenvectorBasis₀ hM).repr ex k := by
        have hs := (Matrix.isSymmetric_toEuclideanLin_iff.mpr hM).eigenvectorBasis_apply_self_apply
          finrank_euclideanSpace ex k
        simpa [eigenvectorBasis₀, IsHermitian.eigenvectorBasis, IsHermitian.eigenvalues₀,
          Matrix.toLpLin_apply, RCLike.real_smul_eq_coe_smul] using hs
      rw [hrepr, norm_mul, Complex.norm_real, Real.norm_of_nonneg (hM_ev_nonneg k), mul_pow]
    have h_rhs : RCLike.re (star x ⬝ᵥ M *ᵥ x) =
        ∑ k : Fin (Fintype.card n), hM.eigenvalues₀ k * ‖(eigenvectorBasis₀ hM).repr ex k‖ ^ 2 := by
      rw [← re_inner_toLpLin_eq_sum hM ex, EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
      rfl
    rw [h_lhs, h_rhs]
    refine Finset.sum_le_sum fun k _ => ?_
    have hk0 := hM_ev_nonneg k
    have hk1 := hM_ev_le_one k
    exact mul_le_mul_of_nonneg_right (by nlinarith) (sq_nonneg _)

/-- **Bourin--Lee (2024) contraction sum inequality**: for any `k` contractions
`A_0, ..., A_{k-1} ∈ M_n(ℂ)`, `|∑ A_j| ≤ (k / 4) I_n + ∑ |A_j|`. -/
theorem bourin_lee_contractions {n : Type*} [Fintype n] [DecidableEq n]
    {k : ℕ} (A : Fin k → Matrix n n ℂ) (hA : ∀ j, ‖A j‖ ≤ 1) :
    absMat (∑ j, A j) ≤ ((k : ℝ) / 4) • (1 : Matrix n n ℂ) + ∑ j, absMat (A j) := by
  by_cases hn : IsEmpty n
  · exact le_of_eq (Subsingleton.elim _ _)
  rw [not_isEmpty_iff] at hn
  let S := ∑ j, A j
  obtain ⟨U, hU, hS⟩ := exists_unitary_mul_absMat S
  have hU_mul : Uᴴ * U = 1 := Matrix.mem_unitaryGroup_iff'.mp hU
  have hU_mul' : U * Uᴴ = 1 := Matrix.mem_unitaryGroup_iff.mp hU
  have hS_abs : absMat S = Uᴴ * S := by
    conv_rhs => rw [hS, ← Matrix.mul_assoc, hU_mul, Matrix.one_mul]
  let B : Fin k → Matrix n n ℂ := fun j => Uᴴ * A j
  have hU_norm : ‖Uᴴ‖ ≤ 1 := by
    have hsq : ‖Uᴴ‖ * ‖Uᴴ‖ = ‖(1 : Matrix n n ℂ)‖ := by
      have h := Matrix.l2_opNorm_conjTranspose_mul_self Uᴴ
      simpa [Matrix.conjTranspose_conjTranspose, hU_mul'] using h.symm
    have h1n : ‖(1 : Matrix n n ℂ)‖ = 1 := by
      have hd : (1 : Matrix n n ℂ) = diagonal (fun _ => 1) := rfl
      rw [hd, Matrix.l2_opNorm_diagonal]
      simp [Pi.norm_def, Finset.sup_const Finset.univ_nonempty]
    rw [h1n] at hsq
    nlinarith [norm_nonneg Uᴴ]
  have hB_norm : ∀ j, ‖B j‖ ≤ 1 := fun j =>
    (Matrix.l2_opNorm_mul Uᴴ (A j)).trans (mul_le_one₀ hU_norm (norm_nonneg _) (hA j))
  have hB_abs : ∀ j, absMat (B j) = absMat (A j) := by
    intro j
    apply absMat_eq_of_sq_eq (absMat_nonneg (A j))
    rw [absMat_mul_self]
    simp only [B, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose]
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc U, hU_mul', Matrix.one_mul]
  have hS_eq : absMat S = (1 / 2 : ℝ) • ∑ j, (B j + (B j)ᴴ) := by
    have hsumB : absMat S = ∑ j, B j := by
      rw [hS_abs, Matrix.mul_sum]
    have hher := (absMat_isHermitian S).eq
    calc
      absMat S = (1 / 2 : ℝ) • (absMat S + (absMat S)ᴴ) := by
        rw [hher, ← two_smul ℝ (absMat S), smul_smul]; norm_num
      _ = (1 / 2 : ℝ) • ∑ j, (B j + (B j)ᴴ) := by
        rw [hsumB, Matrix.conjTranspose_sum, ← Finset.sum_add_distrib]
  have h_re_term : ∀ j (x : n → ℂ),
      RCLike.re (star x ⬝ᵥ ((1 / 2 : ℝ) • (B j + (B j)ᴴ)) *ᵥ x) ≤
        (1 / 4 : ℝ) * RCLike.re (star x ⬝ᵥ x) + RCLike.re (star x ⬝ᵥ absMat (A j) *ᵥ x) := by
    intro j x
    let ex : EuclideanSpace ℂ n := toLp 2 x
    have h_conj : RCLike.re (star x ⬝ᵥ (B j)ᴴ *ᵥ x) = RCLike.re (star x ⬝ᵥ B j *ᵥ x) := by
      have h1 : star x ⬝ᵥ (B j)ᴴ *ᵥ x = star (star x ⬝ᵥ B j *ᵥ x) := by
        rw [dotProduct_mulVec, Matrix.vecMul_conjTranspose, star_star, star_dotProduct,
          dotProduct_comm]
      rw [h1, rclike_re_star]
    have h_sym_re : RCLike.re (star x ⬝ᵥ ((1 / 2 : ℝ) • (B j + (B j)ᴴ)) *ᵥ x) =
        RCLike.re (star x ⬝ᵥ B j *ᵥ x) := by
      rw [RCLike.real_smul_eq_coe_smul (K := ℂ), Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul,
        RCLike.re_ofReal_mul, Matrix.add_mulVec, dotProduct_add, map_add, h_conj]
      ring
    rw [h_sym_re]
    have h_cs : RCLike.re (star x ⬝ᵥ B j *ᵥ x) ≤
        ‖ex‖ * ‖Matrix.toLpLin 2 2 (B j) ex‖ := by
      have hinner : star x ⬝ᵥ B j *ᵥ x = inner ℂ ex (Matrix.toLpLin 2 2 (B j) ex) := by
        rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
        rfl
      rw [hinner]
      exact (Complex.abs_re_le_norm _ |> (le_abs_self _).trans).trans (norm_inner_le_norm _ _)
    have h_op_sq : ‖Matrix.toLpLin 2 2 (B j) ex‖ ^ 2 ≤ RCLike.re (star x ⬝ᵥ absMat (A j) *ᵥ x) := by
      have h_abs_sq := absMat_sq_le_absMat_of_norm_le_one (hB_norm j)
      have hM_sq_her : (absMat (B j) * absMat (B j)).IsHermitian := by
        rw [Matrix.IsHermitian, Matrix.conjTranspose_mul, (absMat_isHermitian (B j)).eq]
      have hq := (le_iff_re_dotProduct_le hM_sq_her (absMat_isHermitian (B j))).mp h_abs_sq x
      have h_norm : ‖Matrix.toLpLin 2 2 (B j) ex‖ ^ 2 =
          RCLike.re (star x ⬝ᵥ (absMat (B j) * absMat (B j)) *ᵥ x) := by
        have hM := absMat_isHermitian (B j)
        have hsym := Matrix.isSymmetric_toEuclideanLin_iff.mpr hM
        rw [← norm_toEuclideanLin_absMat (B j) ex]
        have hinner : RCLike.re (inner ℂ (Matrix.toLpLin 2 2 (absMat (B j)) ex)
            (Matrix.toLpLin 2 2 (absMat (B j)) ex)) =
            ‖Matrix.toLpLin 2 2 (absMat (B j)) ex‖ ^ 2 := inner_self_eq_norm_sq _
        rw [← hinner, hsym ex _, EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
        simp [Matrix.toLpLin_apply, Matrix.mulVec_mulVec, ex]
      rw [h_norm, ← hB_abs j]
      exact hq
    have h_norm_sq : ‖ex‖ ^ 2 = RCLike.re (star x ⬝ᵥ x) := (re_dotProduct_self_eq_norm_sq ex).symm
    have h_amgm : ‖ex‖ * ‖Matrix.toLpLin 2 2 (B j) ex‖ ≤
        (1 / 4 : ℝ) * ‖ex‖ ^ 2 + ‖Matrix.toLpLin 2 2 (B j) ex‖ ^ 2 := by
      nlinarith [sq_nonneg ((1 / 2 : ℝ) * ‖ex‖ - ‖Matrix.toLpLin 2 2 (B j) ex‖)]
    linarith
  have h_rhs_her : (((k : ℝ) / 4) • (1 : Matrix n n ℂ) + ∑ j, absMat (A j)).IsHermitian := by
    refine IsHermitian.add ?_ ?_
    · rw [RCLike.real_smul_eq_coe_smul (K := ℂ)]
      exact Matrix.isHermitian_one.smul (Complex.conj_ofReal _)
    · rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
      exact Finset.sum_congr rfl fun j _ => (absMat_isHermitian (A j)).eq
  rw [le_iff_re_dotProduct_le (absMat_isHermitian S) h_rhs_her]
  intro x
  have h_lhs_sum : RCLike.re (star x ⬝ᵥ absMat S *ᵥ x) =
      ∑ j : Fin k, RCLike.re (star x ⬝ᵥ ((1 / 2 : ℝ) • (B j + (B j)ᴴ)) *ᵥ x) := by
    rw [hS_eq, Finset.smul_sum, Matrix.sum_mulVec, dotProduct_sum, map_sum]
  have h_rhs_sum : RCLike.re (star x ⬝ᵥ (((k : ℝ) / 4) • (1 : Matrix n n ℂ) + ∑ j, absMat (A j)) *ᵥ x) =
      ∑ j : Fin k, ((1 / 4 : ℝ) * RCLike.re (star x ⬝ᵥ x) + RCLike.re (star x ⬝ᵥ absMat (A j) *ᵥ x)) := by
    rw [Matrix.add_mulVec, dotProduct_add, map_add, RCLike.real_smul_eq_coe_smul (K := ℂ),
      Matrix.smul_mulVec, Matrix.one_mulVec, dotProduct_smul, smul_eq_mul, RCLike.re_ofReal_mul,
      Matrix.sum_mulVec, dotProduct_sum, map_sum, Finset.sum_add_distrib,
      Finset.sum_const, Finset.card_fin, nsmul_eq_mul]
    ring
  rw [h_lhs_sum, h_rhs_sum]
  exact Finset.sum_le_sum fun j _ => h_re_term j x

private lemma exp_two_pi_mul_I_div_ne_one {k : ℕ} (hk : 2 ≤ k) :
    Complex.exp (2 * Real.pi * Complex.I / k) ≠ 1 := by
  intro h1
  have hk0 : (k : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
  obtain ⟨m, hm⟩ := Complex.exp_eq_one_iff.mp h1
  have h2piI : (2 * Real.pi * Complex.I : ℂ) ≠ 0 := by simp [Real.pi_ne_zero, Complex.I_ne_zero]
  have hm2 : (2 * Real.pi * Complex.I : ℂ) = (m * k : ℂ) * (2 * Real.pi * Complex.I) := by
    calc
      (2 * Real.pi * Complex.I : ℂ) = (2 * Real.pi * Complex.I / k) * k := by field_simp [hk0]
      _ = ((m : ℂ) * (2 * Real.pi * Complex.I)) * k := by rw [hm]
      _ = (m * k : ℂ) * (2 * Real.pi * Complex.I) := by ring
  have hmul : (1 : ℂ) = (m * k : ℂ) := mul_right_cancel₀ h2piI (by simpa using hm2)
  have him : (1 : ℤ) = m * k := by exact_mod_cast hmul
  have hk_le : (k : ℤ) ≤ 1 := Int.le_of_dvd one_pos ⟨m, by linarith⟩
  omega

private lemma exp_two_pi_mul_I_div_pow_card {k : ℕ} (hk : 1 ≤ k) :
    Complex.exp (2 * Real.pi * Complex.I / k) ^ k = 1 := by
  have hk0 : (k : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
  rw [← Complex.exp_nat_mul]
  have harg : (k : ℂ) * (2 * Real.pi * Complex.I / k) = 2 * Real.pi * Complex.I := by
    field_simp [hk0]
  rw [harg, Complex.exp_two_pi_mul_I]

private lemma sum_exp_two_pi_mul_I_div {k : ℕ} (hk : 2 ≤ k) :
    ∑ j : Fin k, Complex.exp (2 * Real.pi * Complex.I / k) ^ (j : ℕ) = 0 := by
  rw [Fin.sum_univ_eq_sum_range, geom_sum_eq (exp_two_pi_mul_I_div_ne_one hk),
    exp_two_pi_mul_I_div_pow_card (by omega), sub_self, zero_div]

private lemma sum_cos_sin_roots_of_unity {k : ℕ} (hk : 2 ≤ k) :
    (∑ j : Fin k, Real.cos (2 * Real.pi * (j : ℝ) / k) = 0) ∧
      (∑ j : Fin k, Real.sin (2 * Real.pi * (j : ℝ) / k) = 0) := by
  let ζ : ℂ := Complex.exp (2 * Real.pi * Complex.I / k)
  have hsum_zero : ∑ j : Fin k, ζ ^ (j : ℕ) = 0 := sum_exp_two_pi_mul_I_div hk
  have hpow : ∀ j : Fin k, ζ ^ (j : ℕ) =
      Complex.cos ((2 * Real.pi * (j : ℝ) / k : ℝ) : ℂ) +
        Complex.sin ((2 * Real.pi * (j : ℝ) / k : ℝ) : ℂ) * Complex.I := by
    intro j
    rw [← Complex.exp_nat_mul]
    have harg : (j : ℂ) * (2 * Real.pi * Complex.I / k) =
        ((2 * Real.pi * (j : ℝ) / k : ℝ) : ℂ) * Complex.I := by
      push_cast; ring
    rw [harg, Complex.exp_mul_I]
  have hre_term : ∀ j : Fin k, (ζ ^ (j : ℕ)).re = Real.cos (2 * Real.pi * (j : ℝ) / k) := by
    intro j
    rw [hpow j, Complex.add_re, Complex.mul_re, Complex.I_re, Complex.I_im,
      Complex.cos_ofReal_re, Complex.sin_ofReal_im]
    ring
  have him_term : ∀ j : Fin k, (ζ ^ (j : ℕ)).im = Real.sin (2 * Real.pi * (j : ℝ) / k) := by
    intro j
    rw [hpow j, Complex.add_im, Complex.mul_im, Complex.I_re, Complex.I_im,
      Complex.cos_ofReal_im, Complex.sin_ofReal_re]
    ring
  have hre := congrArg Complex.re hsum_zero
  have him := congrArg Complex.im hsum_zero
  rw [Complex.zero_re, Complex.re_sum] at hre
  rw [Complex.zero_im, Complex.im_sum] at him
  simp_rw [hre_term] at hre
  simp_rw [him_term] at him
  exact ⟨hre, him⟩

/-- **Aouichaoui--Lee Proposition 2.4** (resolving Bourin--Lee 2024 Remark 4.5 for all `k ≥ 2`):
for every integer `k ≥ 2`, the constant `k / 4` in the Bourin--Lee inequality cannot be
decreased, even among real partial symmetries in `M₄(ℝ)`. -/
theorem prop_2_4_real_sharpness {k : ℕ} (hk : 2 ≤ k) :
    ∃ A : Fin k → Matrix (Fin 4) (Fin 4) ℝ,
      (∀ j, (A j).IsHermitian ∧ A j * A j * A j = A j ∧ ‖A j‖ ≤ 1) ∧
      (∀ c : ℝ, absMat (∑ j, A j) ≤ c • (1 : Matrix (Fin 4) (Fin 4) ℝ) + ∑ j, absMat (A j) →
        (k : ℝ) / 4 ≤ c) := by
  let v : Fin k → Fin 3 → ℝ := fun j =>
    let θ := 2 * Real.pi * (j : ℝ) / k
    ![1 / 2, (Real.sqrt 3 / 2) * Real.cos θ, (Real.sqrt 3 / 2) * Real.sin θ]
  let A : Fin k → Matrix (Fin 4) (Fin 4) ℝ := fun j =>
    !![0, v j 0, v j 1, v j 2;
       v j 0, 0, 0, 0;
       v j 1, 0, 0, 0;
       v j 2, 0, 0, 0]
  have hv_norm : ∀ j, v j 0 ^ 2 + v j 1 ^ 2 + v j 2 ^ 2 = 1 := by
    intro j
    simp only [v, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val]
    have hsq3 : Real.sqrt 3 ^ 2 = 3 := Real.sq_sqrt (by norm_num)
    have hcs := Real.cos_sq_add_sin_sq (2 * Real.pi * (j : ℝ) / k)
    calc
      (1 / 2 : ℝ) ^ 2 + (Real.sqrt 3 / 2 * Real.cos _) ^ 2 + (Real.sqrt 3 / 2 * Real.sin _) ^ 2
          = 1 / 4 + (Real.sqrt 3 ^ 2 / 4) * (Real.cos _ ^ 2 + Real.sin _ ^ 2) := by ring
      _ = 1 / 4 + (3 / 4) * 1 := by rw [hsq3, hcs]
      _ = 1 := by norm_num
  have hA_her : ∀ j, (A j).IsHermitian := by
    intro j
    ext r c
    fin_cases r <;> fin_cases c <;> simp [A]
  have hA_sq_formula : ∀ j, A j * A j =
      !![1, 0, 0, 0;
         0, v j 0 * v j 0, v j 0 * v j 1, v j 0 * v j 2;
         0, v j 1 * v j 0, v j 1 * v j 1, v j 1 * v j 2;
         0, v j 2 * v j 0, v j 2 * v j 1, v j 2 * v j 2] := by
    intro j
    have hvn := hv_norm j
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [Matrix.mul_apply, Fin.sum_univ_four, A] <;>
      linear_combination hvn
  have hA_psym : ∀ j, A j * A j * A j = A j := by
    intro j
    have hvn := hv_norm j
    rw [hA_sq_formula j]
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [Matrix.mul_apply, Fin.sum_univ_four, A]
    · calc
        _ = v j 0 * (v j 0 ^ 2 + v j 1 ^ 2 + v j 2 ^ 2) := by ring
        _ = v j 0 := by rw [hvn, mul_one]
    · calc
        _ = v j 1 * (v j 0 ^ 2 + v j 1 ^ 2 + v j 2 ^ 2) := by ring
        _ = v j 1 := by rw [hvn, mul_one]
    · calc
        _ = v j 2 * (v j 0 ^ 2 + v j 1 ^ 2 + v j 2 ^ 2) := by ring
        _ = v j 2 := by rw [hvn, mul_one]
  have hA_sq_idemp : ∀ j, (A j * A j) * (A j * A j) = A j * A j := by
    intro j
    calc
      (A j * A j) * (A j * A j) = (A j * A j * A j) * A j := by simp [Matrix.mul_assoc]
      _ = A j * A j := by rw [hA_psym j]
  have hA_abs : ∀ j, absMat (A j) = A j * A j := by
    intro j
    apply absMat_eq_of_sq_eq
    · rw [Matrix.nonneg_iff_posSemidef]
      have h := Matrix.posSemidef_conjTranspose_mul_self (A j)
      rwa [(hA_her j).eq] at h
    · rw [(hA_her j).eq]
      exact hA_sq_idemp j
  have hA_norm : ∀ j, ‖A j‖ ≤ 1 := by
    intro j
    rw [Matrix.l2_opNorm_def]
    refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun x => ?_
    rw [one_mul, ← sq_le_sq₀ (norm_nonneg _) (norm_nonneg _)]
    have hx_norm : ‖x‖ ^ 2 = ∑ r : Fin 4, (x r) ^ 2 := by
      simp [EuclideanSpace.norm_sq_eq]
    have hAx_norm : ‖((Matrix.toLpLin 2 2 (A j)).toContinuousLinearMap) x‖ ^ 2 =
        (v j 0 * x 1 + v j 1 * x 2 + v j 2 * x 3) ^ 2 + (v j 0 * x 0) ^ 2 +
        (v j 1 * x 0) ^ 2 + (v j 2 * x 0) ^ 2 := by
      simp [Matrix.toLpLin_apply, EuclideanSpace.norm_sq_eq, Fin.sum_univ_four, A, dotProduct]
    change ‖((Matrix.toLpLin 2 2 (A j)).toContinuousLinearMap) x‖ ^ 2 ≤ ‖x‖ ^ 2
    rw [hAx_norm, hx_norm, Fin.sum_univ_four]
    have hcs : (v j 0 * x 1 + v j 1 * x 2 + v j 2 * x 3) ^ 2 ≤
        (v j 0 ^ 2 + v j 1 ^ 2 + v j 2 ^ 2) * (x 1 ^ 2 + x 2 ^ 2 + x 3 ^ 2) := by
      nlinarith [sq_nonneg (v j 0 * x 2 - v j 1 * x 1),
        sq_nonneg (v j 0 * x 3 - v j 2 * x 1), sq_nonneg (v j 1 * x 3 - v j 2 * x 2)]
    have hvn := hv_norm j
    nlinarith
  obtain ⟨hcos0, hsin0⟩ := sum_cos_sin_roots_of_unity hk
  let S := ∑ j : Fin k, A j
  have hS_eq : S = !![0, (k : ℝ) / 2, 0, 0;
                      (k : ℝ) / 2, 0, 0, 0;
                      0, 0, 0, 0;
                      0, 0, 0, 0] := by
    have hv0 : ∑ j : Fin k, v j 0 = (k : ℝ) / 2 := by
      simp [v, Finset.sum_const, nsmul_eq_mul]; ring
    have hv1 : ∑ j : Fin k, v j 1 = 0 := by
      simp only [v, Matrix.cons_val_one, Matrix.cons_val_zero]
      rw [← Finset.mul_sum, hcos0, mul_zero]
    have hv2 : ∑ j : Fin k, v j 2 = 0 := by
      simp only [v, Matrix.cons_val]
      rw [← Finset.mul_sum, hsin0, mul_zero]
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [S, A, Matrix.sum_apply] <;>
      first | rw [hv0] | rw [hv1] | rw [hv2] | rfl
  let D : Matrix (Fin 4) (Fin 4) ℝ := diagonal ![(k : ℝ) / 2, (k : ℝ) / 2, 0, 0]
  have hD_nn : 0 ≤ D := by
    rw [Matrix.nonneg_iff_posSemidef, posSemidef_diagonal_iff]
    intro i; fin_cases i <;> simp <;> positivity
  have hS_abs : absMat S = D := by
    apply absMat_eq_of_sq_eq hD_nn
    have hS_her : Sᴴ = S := by
      ext r c; fin_cases r <;> fin_cases c <;> simp [hS_eq]
    rw [hS_her]
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [D, hS_eq, Matrix.mul_apply, Fin.sum_univ_four] <;> ring
  refine ⟨A, fun j => ⟨hA_her j, hA_psym j, hA_norm j⟩, ?_⟩
  intro c hc
  have hS_her : (absMat S).IsHermitian := absMat_isHermitian S
  have h_rhs_her : (c • (1 : Matrix (Fin 4) (Fin 4) ℝ) + ∑ j, absMat (A j)).IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_add, Matrix.conjTranspose_smul,
      Matrix.conjTranspose_one, Matrix.conjTranspose_sum, star_trivial]
    congr 1
    exact Finset.sum_congr rfl fun j _ => (absMat_isHermitian (A j)).eq
  have hq := (le_iff_re_dotProduct_le hS_her h_rhs_her).mp hc ![0, 1, 0, 0]
  have hlhs : RCLike.re (star (![0, 1, 0, 0] : Fin 4 → ℝ) ⬝ᵥ absMat S *ᵥ ![0, 1, 0, 0]) =
      (k : ℝ) / 2 := by
    simp [hS_abs, D, dotProduct, mulVec, Fin.sum_univ_four]
  have hrhs_term : ∀ j : Fin k,
      (![0, 1, 0, 0] : Fin 4 → ℝ) ⬝ᵥ absMat (A j) *ᵥ ![0, 1, 0, 0] = 1 / 4 := by
    intro j
    rw [hA_abs j]
    simp [A, v, Matrix.mul_apply, dotProduct, mulVec, Fin.sum_univ_four]
    ring
  have hrhs : RCLike.re (star (![0, 1, 0, 0] : Fin 4 → ℝ) ⬝ᵥ
      (c • (1 : Matrix (Fin 4) (Fin 4) ℝ) + ∑ j, absMat (A j)) *ᵥ ![0, 1, 0, 0]) =
      c + (k : ℝ) / 4 := by
    simp only [RCLike.re_to_real, star_trivial, Matrix.add_mulVec, dotProduct_add,
      Matrix.smul_mulVec, Matrix.one_mulVec, dotProduct_smul, smul_eq_mul,
      Matrix.sum_mulVec, dotProduct_sum]
    have h1 : (![0, 1, 0, 0] : Fin 4 → ℝ) ⬝ᵥ ![0, 1, 0, 0] = 1 := by
      simp [dotProduct, Fin.sum_univ_four]
    rw [h1, mul_one]
    simp only [hrhs_term, Finset.sum_const, Finset.card_fin, nsmul_eq_mul]
    ring
  linarith

/-- **Aouichaoui--Lee Theorem 2.2 (odd case)**: complex partial symmetries in `M₃(ℂ)`
already attain the sharp constant `k / 4` for every odd `k ≥ 3`. -/
theorem thm_2_2_complex_odd_sharpness {k : ℕ} (hk : 3 ≤ k) (hodd : Odd k) :
    ∃ A : Fin k → Matrix (Fin 3) (Fin 3) ℂ,
      (∀ j, (A j).IsHermitian ∧ A j * A j * A j = A j ∧ ‖A j‖ ≤ 1) ∧
      (∀ c : ℝ, absMat (∑ j, A j) ≤ c • (1 : Matrix (Fin 3) (Fin 3) ℂ) + ∑ j, absMat (A j) →
        (k : ℝ) / 4 ≤ c) := by
  let ζ : ℂ := Complex.exp (2 * Real.pi * Complex.I / k)
  let v : Fin k → Fin 2 → ℂ := fun j =>
    ![(1 / 2 : ℂ), ((Real.sqrt 3 / 2 : ℝ) : ℂ) * ζ ^ (j : ℕ)]
  let A : Fin k → Matrix (Fin 3) (Fin 3) ℂ := fun j =>
    !![0, star (v j 0), star (v j 1);
       v j 0, 0, 0;
       v j 1, 0, 0]
  have hζ_norm : ‖ζ‖ = 1 := by
    simp [ζ, Complex.norm_exp]
  have hv_norm : ∀ j, star (v j 0) * v j 0 + star (v j 1) * v j 1 = 1 := by
    intro j
    simp only [v, Matrix.cons_val_zero, Matrix.cons_val_one]
    have hstar_half : star (1 / 2 : ℂ) = 1 / 2 := by simp
    have hstar_r : star (((Real.sqrt 3 / 2 : ℝ) : ℂ) * ζ ^ (j : ℕ)) *
        (((Real.sqrt 3 / 2 : ℝ) : ℂ) * ζ ^ (j : ℕ)) = 3 / 4 := by
      rw [star_mul, RCLike.star_def, Complex.conj_ofReal]
      have h3r : (Real.sqrt 3 / 2) * (Real.sqrt 3 / 2) = (3 / 4 : ℝ) := by
        calc
          (Real.sqrt 3 / 2) * (Real.sqrt 3 / 2) = (Real.sqrt 3 * Real.sqrt 3) / 4 := by ring
          _ = 3 / 4 := by rw [Real.mul_self_sqrt (by norm_num)]
      have h3 : ((Real.sqrt 3 / 2 : ℝ) : ℂ) * ((Real.sqrt 3 / 2 : ℝ) : ℂ) = 3 / 4 := by
        rw [← Complex.ofReal_mul, h3r]; norm_num
      have hζj : (starRingEnd ℂ) (ζ ^ (j : ℕ)) * ζ ^ (j : ℕ) = 1 := by
        rw [Complex.conj_mul', norm_pow, hζ_norm, one_pow]; simp
      calc
        ((starRingEnd ℂ) (ζ ^ (j : ℕ)) * ((Real.sqrt 3 / 2 : ℝ) : ℂ)) *
            (((Real.sqrt 3 / 2 : ℝ) : ℂ) * ζ ^ (j : ℕ))
            = ((starRingEnd ℂ) (ζ ^ (j : ℕ)) * ζ ^ (j : ℕ)) *
              (((Real.sqrt 3 / 2 : ℝ) : ℂ) * ((Real.sqrt 3 / 2 : ℝ) : ℂ)) := by ring
        _ = 1 * (3 / 4 : ℂ) := by rw [hζj, h3]
        _ = 3 / 4 := one_mul _
    rw [hstar_half, hstar_r]
    norm_num
  have hA_her : ∀ j, (A j).IsHermitian := by
    intro j
    ext r c
    fin_cases r <;> fin_cases c <;> simp [A]
  have hA_sq_formula : ∀ j, A j * A j =
      !![1, 0, 0;
         0, v j 0 * star (v j 0), v j 0 * star (v j 1);
         0, v j 1 * star (v j 0), v j 1 * star (v j 1)] := by
    intro j
    have hvn := hv_norm j
    simp only [RCLike.star_def] at hvn
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [Matrix.mul_apply, Fin.sum_univ_three, A, RCLike.star_def]
    exact hvn
  have hA_psym : ∀ j, A j * A j * A j = A j := by
    intro j
    have hvn := hv_norm j
    simp only [RCLike.star_def] at hvn
    rw [hA_sq_formula j]
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [Matrix.mul_apply, Fin.sum_univ_three, A, RCLike.star_def]
    · calc
        _ = v j 0 * ((starRingEnd ℂ) (v j 0) * v j 0 + (starRingEnd ℂ) (v j 1) * v j 1) := by ring
        _ = v j 0 := by rw [hvn, mul_one]
    · calc
        _ = v j 1 * ((starRingEnd ℂ) (v j 0) * v j 0 + (starRingEnd ℂ) (v j 1) * v j 1) := by ring
        _ = v j 1 := by rw [hvn, mul_one]
  have hA_sq_idemp : ∀ j, (A j * A j) * (A j * A j) = A j * A j := by
    intro j
    calc
      (A j * A j) * (A j * A j) = (A j * A j * A j) * A j := by simp [Matrix.mul_assoc]
      _ = A j * A j := by rw [hA_psym j]
  have hA_abs : ∀ j, absMat (A j) = A j * A j := by
    intro j
    apply absMat_eq_of_sq_eq
    · rw [Matrix.nonneg_iff_posSemidef]
      have h := Matrix.posSemidef_conjTranspose_mul_self (A j)
      rwa [(hA_her j).eq] at h
    · rw [(hA_her j).eq]
      exact hA_sq_idemp j
  have hA_norm : ∀ j, ‖A j‖ ≤ 1 := by
    intro j
    rw [Matrix.l2_opNorm_def]
    refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun x => ?_
    rw [one_mul, ← sq_le_sq₀ (norm_nonneg _) (norm_nonneg _)]
    have hv_norm_sq : ‖v j 0‖ ^ 2 + ‖v j 1‖ ^ 2 = 1 := by
      have h := congrArg Complex.re (hv_norm j)
      simpa [RCLike.star_def, Complex.conj_mul', ← Complex.ofReal_pow] using h
    have hx_norm : ‖x‖ ^ 2 = ‖x 0‖ ^ 2 + ‖x 1‖ ^ 2 + ‖x 2‖ ^ 2 := by
      simp [EuclideanSpace.norm_sq_eq, Fin.sum_univ_three]
    have hAx_norm : ‖((Matrix.toLpLin 2 2 (A j)).toContinuousLinearMap) x‖ ^ 2 =
        ‖star (v j 0) * x 1 + star (v j 1) * x 2‖ ^ 2 + ‖v j 0 * x 0‖ ^ 2 + ‖v j 1 * x 0‖ ^ 2 := by
      simp [Matrix.toLpLin_apply, EuclideanSpace.norm_sq_eq, Fin.sum_univ_three, A, dotProduct]
    have hcs : ‖star (v j 0) * x 1 + star (v j 1) * x 2‖ ^ 2 ≤
        (‖v j 0‖ ^ 2 + ‖v j 1‖ ^ 2) * (‖x 1‖ ^ 2 + ‖x 2‖ ^ 2) := by
      have h1 : ‖star (v j 0) * x 1 + star (v j 1) * x 2‖ ≤ ‖v j 0‖ * ‖x 1‖ + ‖v j 1‖ * ‖x 2‖ :=
        (norm_add_le _ _).trans (by simp)
      have h2 := pow_le_pow_left₀ (norm_nonneg _) h1 2
      have h3 : (‖v j 0‖ * ‖x 1‖ + ‖v j 1‖ * ‖x 2‖) ^ 2 ≤
          (‖v j 0‖ ^ 2 + ‖v j 1‖ ^ 2) * (‖x 1‖ ^ 2 + ‖x 2‖ ^ 2) := by
        nlinarith [sq_nonneg (‖v j 0‖ * ‖x 2‖ - ‖v j 1‖ * ‖x 1‖)]
      exact h2.trans h3
    change ‖((Matrix.toLpLin 2 2 (A j)).toContinuousLinearMap) x‖ ^ 2 ≤ ‖x‖ ^ 2
    rw [hAx_norm, hx_norm]
    simp only [norm_mul, mul_pow]
    nlinarith [hv_norm_sq, sq_nonneg ‖x 0‖]
  have hk2 : 2 ≤ k := by omega
  have hsum_zeta : ∑ j : Fin k, ζ ^ (j : ℕ) = 0 := sum_exp_two_pi_mul_I_div hk2
  let S := ∑ j : Fin k, A j
  have hS_eq : S = !![0, ((k : ℝ) / 2 : ℂ), 0;
                      ((k : ℝ) / 2 : ℂ), 0, 0;
                      0, 0, 0] := by
    have hv0 : ∑ j : Fin k, v j 0 = (k : ℂ) / 2 := by
      simp [v, Finset.sum_const, nsmul_eq_mul]; ring
    have hv0_s : ∑ j : Fin k, (starRingEnd ℂ) (v j 0) = (k : ℂ) / 2 := by
      simp [v, Finset.sum_const, nsmul_eq_mul, map_ofNat]; ring
    have hv1 : ∑ j : Fin k, v j 1 = 0 := by
      simp only [v, Matrix.cons_val_one, Matrix.cons_val_zero]
      rw [← Finset.mul_sum, hsum_zeta, mul_zero]
    have hv1_s : ∑ j : Fin k, (starRingEnd ℂ) (v j 1) = 0 := by
      rw [← map_sum, hv1, map_zero]
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [S, A, Matrix.sum_apply, RCLike.star_def] <;>
      first | rw [hv0] | rw [hv0_s] | rw [hv1] | rw [hv1_s] | rfl
  let D : Matrix (Fin 3) (Fin 3) ℂ := diagonal ![((k : ℝ) / 2 : ℂ), ((k : ℝ) / 2 : ℂ), 0]
  have hD_nn : 0 ≤ D := by
    rw [Matrix.nonneg_iff_posSemidef, posSemidef_diagonal_iff]
    intro i; fin_cases i <;> simp [Complex.nonneg_iff] <;> positivity
  have hS_abs : absMat S = D := by
    apply absMat_eq_of_sq_eq hD_nn
    have hS_her : Sᴴ = S := by
      ext r c; fin_cases r <;> fin_cases c <;> simp [hS_eq]
    rw [hS_her]
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [D, hS_eq, Matrix.mul_apply, Fin.sum_univ_three] <;> ring
  refine ⟨A, fun j => ⟨hA_her j, hA_psym j, hA_norm j⟩, ?_⟩
  intro c hc
  have hS_her : (absMat S).IsHermitian := absMat_isHermitian S
  have h_rhs_her : (c • (1 : Matrix (Fin 3) (Fin 3) ℂ) + ∑ j, absMat (A j)).IsHermitian := by
    refine IsHermitian.add ?_ ?_
    · rw [RCLike.real_smul_eq_coe_smul (K := ℂ)]
      exact Matrix.isHermitian_one.smul (Complex.conj_ofReal c)
    · rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
      exact Finset.sum_congr rfl fun j _ => (absMat_isHermitian (A j)).eq
  have hq := (le_iff_re_dotProduct_le hS_her h_rhs_her).mp hc ![0, 1, 0]
  have hlhs : RCLike.re (star (![0, 1, 0] : Fin 3 → ℂ) ⬝ᵥ absMat S *ᵥ ![0, 1, 0]) = (k : ℝ) / 2 := by
    simp [hS_abs, D, dotProduct, mulVec, Fin.sum_univ_three]
  have hrhs_term : ∀ j : Fin k,
      star (![0, 1, 0] : Fin 3 → ℂ) ⬝ᵥ absMat (A j) *ᵥ ![0, 1, 0] = (1 / 4 : ℂ) := by
    intro j
    rw [hA_abs j]
    simp [A, v, Matrix.mul_apply, dotProduct, mulVec, Fin.sum_univ_three]
    norm_num
  have hrhs : RCLike.re (star (![0, 1, 0] : Fin 3 → ℂ) ⬝ᵥ
      (c • (1 : Matrix (Fin 3) (Fin 3) ℂ) + ∑ j, absMat (A j)) *ᵥ ![0, 1, 0]) =
      c + (k : ℝ) / 4 := by
    rw [Matrix.add_mulVec, dotProduct_add, map_add, RCLike.real_smul_eq_coe_smul (K := ℂ),
      Matrix.smul_mulVec, Matrix.one_mulVec, dotProduct_smul, smul_eq_mul, RCLike.re_ofReal_mul,
      Matrix.sum_mulVec, dotProduct_sum, map_sum]
    have h1 : RCLike.re (star (![0, 1, 0] : Fin 3 → ℂ) ⬝ᵥ ![0, 1, 0]) = 1 := by
      simp [dotProduct, Fin.sum_univ_three]
    simp only [hrhs_term, Finset.sum_const, Finset.card_fin, nsmul_eq_mul]
    rw [h1, mul_one]
    simp
    ring
  linarith

/-- **Aouichaoui--Lee Proposition 2.6**: for every `0 < ε < 1`, there exist
`X₁, X₂, X₃ ∈ M₃(ℂ)` with `X₁ + X₂ + X₃ = I₃` and `λ₂(|X₁| + |X₂| + |X₃|) = ε`. -/
theorem prop_2_6_ordinary_moduli {ε : ℝ} (hε0 : 0 < ε) (hε1 : ε < 1) :
    ∃ X₁ X₂ X₃ : Matrix (Fin 3) (Fin 3) ℂ,
      X₁ + X₂ + X₃ = 1 ∧
      (absMat_isHermitian X₁ |>.add (absMat_isHermitian X₂) |>.add (absMat_isHermitian X₃)).eigenvalues₀ ⟨1, by simp⟩ = ε := by
  let a : ℝ := ε⁻¹ - ε
  have ha_pos : 0 < a := by
    have : 1 < ε⁻¹ := (one_lt_inv₀ hε0).mpr hε1
    linarith
  let b : ℝ := a + Real.sqrt (a ^ 2 + 1)
  have hb_pos : 0 < b := by linarith [Real.sqrt_nonneg (a ^ 2 + 1)]
  have hb_gt_one : 1 < b := by
    have hsq : 1 < Real.sqrt (a ^ 2 + 1) := by
      rw [Real.lt_sqrt (by norm_num)]
      nlinarith
    linarith
  have hb_sub_inv : b - b⁻¹ = 2 * a := by
    have hmul : (a + Real.sqrt (a ^ 2 + 1)) * (Real.sqrt (a ^ 2 + 1) - a) = 1 := by
      have hsq : Real.sqrt (a ^ 2 + 1) ^ 2 = a ^ 2 + 1 := Real.sq_sqrt (by positivity)
      nlinarith
    have hinv : b⁻¹ = Real.sqrt (a ^ 2 + 1) - a := inv_eq_of_mul_eq_one_right hmul
    dsimp [b]; rw [hinv]; ring
  have htr_eq : b + 2 * ε = b⁻¹ + 2 * ε⁻¹ := by
    dsimp [a] at hb_sub_inv; linarith
  let q : Fin 3 → ℝ := ![b, ε, ε]
  have hq_pos : ∀ r, 0 < q r := by intro r; fin_cases r <;> positivity
  let ω : ℂ := Complex.exp (2 * Real.pi * Complex.I / 3)
  have hω3 : ω ^ 3 = 1 := by
    simpa [ω] using exp_two_pi_mul_I_div_pow_card (k := 3) (by norm_num)
  have hω_ne : ω ≠ 1 := by
    simpa [ω] using exp_two_pi_mul_I_div_ne_one (k := 3) (by norm_num)
  have hω_sum : 1 + ω + ω ^ 2 = 0 := by
    have hfac : (ω - 1) * (1 + ω + ω ^ 2) = ω ^ 3 - 1 := by ring
    rw [hω3, sub_self] at hfac
    exact (mul_eq_zero.mp hfac).resolve_left (sub_ne_zero.mpr hω_ne)
  have hω_star : star ω = ω ^ 2 := by
    have hnorm : ‖ω‖ = 1 := by simp [ω, Complex.norm_exp]
    have hmul : star ω * ω = 1 := by
      rw [RCLike.star_def, Complex.conj_mul', hnorm]; simp
    have hmul2 : ω ^ 2 * ω = 1 := by rw [← pow_succ, hω3]
    exact mul_right_cancel₀ (by intro h; simp [h] at hω3) (hmul.trans hmul2.symm)
  let f : Fin 3 → Fin 3 → ℂ := fun j r => (1 / Real.sqrt 3 : ℝ) • ω ^ (j.1 * r.1)
  have h3r : (1 / Real.sqrt 3 : ℝ) * (1 / Real.sqrt 3 : ℝ) = 1 / 3 := by
    have hsq : Real.sqrt 3 * Real.sqrt 3 = 3 := Real.mul_self_sqrt (by norm_num)
    rw [div_mul_div_comm, one_mul, hsq]
  have h3c : ((1 / Real.sqrt 3 : ℝ) : ℂ) * ((1 / Real.sqrt 3 : ℝ) : ℂ) = 1 / 3 := by
    rw [← Complex.ofReal_mul, h3r]; norm_num
  have hf_sum_cols : ∀ r s : Fin 3, ∑ j : Fin 3, f j r * star (f j s) = if r = s then 1 else 0 := by
    intro r s
    have hpow_mod : ∀ a b : ℕ, a % 3 = b % 3 → ω ^ a = ω ^ b := by
      intro a b hab
      rw [← Nat.div_add_mod a 3, ← Nat.div_add_mod b 3, pow_add, pow_add, pow_mul, pow_mul,
        hω3, one_pow, one_pow, one_mul, one_mul, hab]
    have hstar_pow : ∀ j r : Fin 3, star (ω ^ (j.1 * r.1)) = ω ^ (j.1 * (3 - r.1)) := by
      intro j r
      rw [star_pow, hω_star, ← pow_mul]
      have hmul : (2 * (j.1 * r.1)) % 3 = j.1 * (3 - r.1) % 3 := by
        fin_cases j <;> fin_cases r <;> decide
      exact hpow_mod _ _ hmul
    have hrew : ∑ j : Fin 3, f j r * star (f j s) =
        (1 / 3 : ℂ) * ∑ j : Fin 3, ω ^ (j.1 * (r.1 + (3 - s.1))) := by
      have hterm : ∀ j : Fin 3, f j r * star (f j s) =
          (1 / 3 : ℂ) * ω ^ (j.1 * (r.1 + (3 - s.1))) := by
        intro j
        simp only [f, Complex.real_smul, star_mul, RCLike.star_def, Complex.conj_ofReal]
        rw [show (starRingEnd ℂ) (ω ^ (j.1 * s.1)) = ω ^ (j.1 * (3 - s.1)) by
          simpa [RCLike.star_def] using hstar_pow j s]
        calc
          ((1 / Real.sqrt 3 : ℝ) : ℂ) * ω ^ (j.1 * r.1) *
              (ω ^ (j.1 * (3 - s.1)) * ((1 / Real.sqrt 3 : ℝ) : ℂ))
              = (((1 / Real.sqrt 3 : ℝ) : ℂ) * ((1 / Real.sqrt 3 : ℝ) : ℂ)) *
                (ω ^ (j.1 * r.1) * ω ^ (j.1 * (3 - s.1))) := by ring
          _ = (1 / 3 : ℂ) * ω ^ (j.1 * (r.1 + (3 - s.1))) := by
              rw [h3c, mul_add, pow_add]
      simp_rw [hterm, ← Finset.mul_sum]
    have hω_sum' : 1 + ω ^ 2 + ω = 0 := by rw [add_right_comm]; exact hω_sum
    have hω4 : ω ^ 4 = ω := by simpa using hpow_mod 4 1 (by decide)
    have hω5 : ω ^ 5 = ω ^ 2 := hpow_mod 5 2 (by decide)
    have hω6 : ω ^ 6 = 1 := by simpa using hpow_mod 6 0 (by decide)
    have hω8 : ω ^ 8 = ω ^ 2 := hpow_mod 8 2 (by decide)
    have hω10 : ω ^ 10 = ω := by simpa using hpow_mod 10 1 (by decide)
    rw [hrew, Fin.sum_univ_three]
    fin_cases r <;> fin_cases s <;>
      simp [hω3, hω4, hω5, hω6, hω8, hω10, hω_sum, hω_sum'] <;>
      norm_num
  let c : Fin 3 → Fin 3 → ℂ := fun j r => f j r / (Real.sqrt (q r) : ℂ)
  let d : Fin 3 → Fin 3 → ℂ := fun j r => f j r * (Real.sqrt (q r) : ℂ)
  let X : Fin 3 → Matrix (Fin 3) (Fin 3) ℂ := fun j => Matrix.vecMulVec (c j) (star (d j))
  have hf_entry_sq : ∀ j r : Fin 3, star (f j r) * f j r = (1 / 3 : ℂ) := by
    intro j r
    have hnorm : ‖ω‖ = 1 := by simp [ω, Complex.norm_exp]
    simp only [f, Complex.real_smul, star_mul, RCLike.star_def, Complex.conj_ofReal]
    have hωjr : (starRingEnd ℂ) (ω ^ (j.1 * r.1)) * ω ^ (j.1 * r.1) = 1 := by
      rw [Complex.conj_mul', norm_pow, hnorm, one_pow]; simp
    calc
      (starRingEnd ℂ) (ω ^ (j.1 * r.1)) * ((1 / Real.sqrt 3 : ℝ) : ℂ) *
          (((1 / Real.sqrt 3 : ℝ) : ℂ) * ω ^ (j.1 * r.1))
          = ((starRingEnd ℂ) (ω ^ (j.1 * r.1)) * ω ^ (j.1 * r.1)) *
            (((1 / Real.sqrt 3 : ℝ) : ℂ) * ((1 / Real.sqrt 3 : ℝ) : ℂ)) := by ring
      _ = 1 * (1 / 3 : ℂ) := by rw [hωjr, h3c]
      _ = 1 / 3 := one_mul _
  have hc_dot : ∀ j : Fin 3, star (c j) ⬝ᵥ c j = ((b + 2 * ε) / 3 : ℝ) := by
    intro j
    rw [htr_eq]
    simp only [dotProduct, Pi.star_apply, c, star_div₀, RCLike.star_def, Complex.conj_ofReal]
    have hterm : ∀ r : Fin 3,
        (starRingEnd ℂ) (f j r) / (Real.sqrt (q r) : ℂ) * (f j r / (Real.sqrt (q r) : ℂ)) =
          (1 / 3 : ℂ) / (q r : ℂ) := by
      intro r
      have hsq : (Real.sqrt (q r) : ℂ) * (Real.sqrt (q r) : ℂ) = (q r : ℂ) := by
        exact_mod_cast Real.mul_self_sqrt (hq_pos r).le
      calc
        (starRingEnd ℂ) (f j r) / (Real.sqrt (q r) : ℂ) * (f j r / (Real.sqrt (q r) : ℂ))
            = (star (f j r) * f j r) / ((Real.sqrt (q r) : ℂ) * (Real.sqrt (q r) : ℂ)) := by
              simp [RCLike.star_def]; ring
        _ = (1 / 3 : ℂ) / (q r : ℂ) := by rw [hf_entry_sq j r, hsq]
    have hsum3 : (∑ r : Fin 3, (starRingEnd ℂ) (f j r) / (Real.sqrt (q r) : ℂ) *
        (f j r / (Real.sqrt (q r) : ℂ))) = ∑ r : Fin 3, (1 / 3 : ℂ) / (q r : ℂ) :=
      Finset.sum_congr rfl fun r _ => hterm r
    rw [hsum3, Fin.sum_univ_three]
    simp [q]; push_cast; ring
  have hd_dot : ∀ j : Fin 3, star (d j) ⬝ᵥ d j = ((b + 2 * ε) / 3 : ℝ) := by
    intro j
    simp only [dotProduct, Pi.star_apply, d, star_mul, RCLike.star_def, Complex.conj_ofReal]
    have hterm : ∀ r : Fin 3,
        ((Real.sqrt (q r) : ℂ) * (starRingEnd ℂ) (f j r)) * (f j r * (Real.sqrt (q r) : ℂ)) =
          (1 / 3 : ℂ) * (q r : ℂ) := by
      intro r
      have hsq : (Real.sqrt (q r) : ℂ) * (Real.sqrt (q r) : ℂ) = (q r : ℂ) := by
        exact_mod_cast Real.mul_self_sqrt (hq_pos r).le
      calc
        ((Real.sqrt (q r) : ℂ) * (starRingEnd ℂ) (f j r)) * (f j r * (Real.sqrt (q r) : ℂ))
            = (star (f j r) * f j r) * ((Real.sqrt (q r) : ℂ) * (Real.sqrt (q r) : ℂ)) := by
              simp [RCLike.star_def]; ring
        _ = (1 / 3 : ℂ) * (q r : ℂ) := by rw [hf_entry_sq j r, hsq]
    have hsum3 : (∑ r : Fin 3, ((Real.sqrt (q r) : ℂ) * (starRingEnd ℂ) (f j r)) *
        (f j r * (Real.sqrt (q r) : ℂ))) = ∑ r : Fin 3, (1 / 3 : ℂ) * (q r : ℂ) :=
      Finset.sum_congr rfl fun r _ => hterm r
    rw [hsum3, Fin.sum_univ_three]
    simp [q]; push_cast; ring
  have hX_abs : ∀ j : Fin 3, absMat (X j) = Matrix.vecMulVec (d j) (star (d j)) := by
    intro j
    apply absMat_eq_of_sq_eq
    · rw [Matrix.nonneg_iff_posSemidef]
      exact posSemidef_vecMulVec_self_star (d j)
    · ext r s
      simp only [X, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.vecMulVec_apply,
        Pi.star_apply, star_mul, star_star]
      have hL : (∑ t : Fin 3, (d j r * star (d j t)) * (d j t * star (d j s))) =
          (star (d j) ⬝ᵥ d j) * (d j r * star (d j s)) := by
        simp only [dotProduct, Pi.star_apply, Finset.sum_mul]
        refine Finset.sum_congr rfl fun t _ => ?_; ring
      have hR : (∑ t : Fin 3, (d j r * star (c j t)) * (c j t * star (d j s))) =
          (star (c j) ⬝ᵥ c j) * (d j r * star (d j s)) := by
        simp only [dotProduct, Pi.star_apply, Finset.sum_mul]
        refine Finset.sum_congr rfl fun t _ => ?_; ring
      rw [hL, hR, hc_dot j, hd_dot j]
  have hX_sum : X 0 + X 1 + X 2 = 1 := by
    ext r s
    have h1 : (X 0 + X 1 + X 2) r s =
        (∑ j : Fin 3, f j r * star (f j s)) * ((Real.sqrt (q s) : ℂ) / (Real.sqrt (q r) : ℂ)) := by
      simp only [Matrix.add_apply, X, Matrix.vecMulVec_apply, Pi.star_apply, c, d, star_mul,
        RCLike.star_def, Complex.conj_ofReal, Fin.sum_univ_three]
      ring
    rw [h1, hf_sum_cols r s]
    by_cases hrs : r = s
    · subst hrs
      have hsq_ne : (Real.sqrt (q r) : ℂ) ≠ 0 := by
        exact_mod_cast ne_of_gt (Real.sqrt_pos.mpr (hq_pos r))
      simp [div_self hsq_ne]
    · simp [hrs]
  have hX_abs_sum : absMat (X 0) + absMat (X 1) + absMat (X 2) =
      diagonal (fun i => ((![b, ε, ε] i : ℝ) : ℂ)) := by
    ext r s
    simp only [hX_abs, Matrix.add_apply, Matrix.vecMulVec_apply, Pi.star_apply, d, star_mul,
      RCLike.star_def, Complex.conj_ofReal]
    have h1 : (f 0 r * (Real.sqrt (q r) : ℂ)) * ((Real.sqrt (q s) : ℂ) * star (f 0 s)) +
        (f 1 r * (Real.sqrt (q r) : ℂ)) * ((Real.sqrt (q s) : ℂ) * star (f 1 s)) +
        (f 2 r * (Real.sqrt (q r) : ℂ)) * ((Real.sqrt (q s) : ℂ) * star (f 2 s)) =
        (∑ j : Fin 3, f j r * star (f j s)) * ((Real.sqrt (q r) : ℂ) * (Real.sqrt (q s) : ℂ)) := by
      rw [Fin.sum_univ_three]; ring
    have h1' : (f 0 r * (Real.sqrt (q r) : ℂ)) * ((Real.sqrt (q s) : ℂ) * (starRingEnd ℂ) (f 0 s)) +
        (f 1 r * (Real.sqrt (q r) : ℂ)) * ((Real.sqrt (q s) : ℂ) * (starRingEnd ℂ) (f 1 s)) +
        (f 2 r * (Real.sqrt (q r) : ℂ)) * ((Real.sqrt (q s) : ℂ) * (starRingEnd ℂ) (f 2 s)) =
        (∑ j : Fin 3, f j r * star (f j s)) * ((Real.sqrt (q r) : ℂ) * (Real.sqrt (q s) : ℂ)) := by
      simpa [RCLike.star_def] using h1
    rw [h1', hf_sum_cols r s]
    by_cases hrs : r = s
    · subst hrs
      have hsq : (Real.sqrt (q r) : ℂ) * (Real.sqrt (q r) : ℂ) = (q r : ℂ) := by
        exact_mod_cast Real.mul_self_sqrt (hq_pos r).le
      simp [hsq, q]
    · simp [hrs]
  refine ⟨X 0, X 1, X 2, hX_sum, ?_⟩
  have hdiag := eigenvalues₀_diagonal_fin3 (le_of_lt (hε1.trans hb_gt_one)) le_rfl
  have hchar : (absMat (X 0) + absMat (X 1) + absMat (X 2)).charpoly =
      (diagonal (fun i => ((![b, ε, ε] i : ℝ) : ℂ))).charpoly := by
    rw [hX_abs_sum]
  have hD_her : (diagonal (fun i => ((![b, ε, ε] i : ℝ) : ℂ))).IsHermitian := by
    ext i j; by_cases hij : i = j <;> simp [hij, eq_comm]
  have hev := eigenvalues₀_eq_of_charpoly
    ((absMat_isHermitian (X 0)).add (absMat_isHermitian (X 1)) |>.add (absMat_isHermitian (X 2)))
    hD_her hchar
  rw [congrFun hev ⟨1, by simp⟩]
  exact (hdiag ⟨1, by simp⟩).trans rfl

end Section2Contractions

section Section3SymmetricModulus

/-- **Block positivity** for any square matrix `X`:
`[[|Xᴴ|, X], [Xᴴ, |X|]] ≥ 0`. -/
theorem block_abs_posSemidef {n : Type*} [Fintype n] [DecidableEq n] (X : Matrix n n ℂ) :
    (Matrix.fromBlocks (absMat Xᴴ) X Xᴴ (absMat X)).PosSemidef := by
  obtain ⟨U, hU, hX⟩ := exists_unitary_mul_absMat X
  have hXh : absMat Xᴴ = U * absMat X * Uᴴ := absMat_conjTranspose_of_polar hU hX
  let M : Matrix (n ⊕ n) (n ⊕ n) ℂ := Matrix.fromBlocks (absMat X) 0 0 0
  have hM_psd : M.PosSemidef := by
    rw [Matrix.posSemidef_iff_dotProduct_mulVec]
    refine ⟨?_, fun v => ?_⟩
    · dsimp only [M]
      rw [Matrix.IsHermitian, Matrix.fromBlocks_conjTranspose, (absMat_isHermitian X).eq]
      simp
    · have hv : star v ⬝ᵥ M *ᵥ v =
          star (fun i => v (Sum.inl i)) ⬝ᵥ (absMat X) *ᵥ (fun i => v (Sum.inl i)) := by
        simp only [M, dotProduct, mulVec, Fintype.sum_sum_type, fromBlocks]
        simp
      rw [hv]
      exact (absMat_posSemidef X).dotProduct_mulVec_nonneg _
  let L : Matrix (n ⊕ n) (n ⊕ n) ℂ := Matrix.fromBlocks U 0 1 0
  have hprod : L * M * Lᴴ = Matrix.fromBlocks (absMat Xᴴ) X Xᴴ (absMat X) := by
    rw [Matrix.fromBlocks_conjTranspose, Matrix.fromBlocks_multiply, Matrix.fromBlocks_multiply]
    simp only [Matrix.mul_zero, Matrix.zero_mul, add_zero, Matrix.one_mul,
      Matrix.mul_one, Matrix.conjTranspose_one]
    rw [← hXh, ← hX, show Xᴴ = absMat X * Uᴴ by
      conv_lhs => rw [hX, Matrix.conjTranspose_mul, (absMat_isHermitian X).eq]]
  rw [← hprod]
  exact hM_psd.mul_mul_conjTranspose_same L

/-- **Aouichaoui--Lee Theorem 3.1** (answering Bourin--Lee 2026 Question 6.3):
if `X_0, ..., X_{m-1} ∈ M_d(ℂ)` with `m ≥ 1`, `d ≥ 2`, `d ∈ {2n - 1, 2n}`,
and `|∑ X_j| ≥ I_d`, then `λ_n(∑ |X_j|_sym) ≥ 1 / 2` (0-indexed: index `n - 1`). -/
theorem thm_3_1_sym_modulus_lower {d n m : ℕ} (hd2 : 2 ≤ d) (hm : 1 ≤ m)
    (hd : d = 2 * n - 1 ∨ d = 2 * n)
    (X : Fin m → Matrix (Fin d) (Fin d) ℂ)
    (hexp : (1 : Matrix (Fin d) (Fin d) ℂ) ≤ absMat (∑ j, X j)) :
    have hn_pos : 0 < n := by omega
    have hnd : n - 1 < d := by omega
    have hsym_her : (∑ j, symAbsMat (X j)).IsHermitian := by
      rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
      exact Finset.sum_congr rfl fun j _ => (symAbsMat_isHermitian (X j)).eq
    (1 / 2 : ℝ) ≤ hsym_her.eigenvalues₀ ⟨n - 1, by simpa using hnd⟩ := by
  intro hn_pos hnd hsym_her
  let S := ∑ j, X j
  let P := ∑ j, absMat (X j)ᴴ
  let Q := ∑ j, absMat (X j)
  have hP_her : P.IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
    exact Finset.sum_congr rfl fun j _ => (absMat_isHermitian (X j)ᴴ).eq
  have hQ_her : Q.IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
    exact Finset.sum_congr rfl fun j _ => (absMat_isHermitian (X j)).eq
  have hP_nn : 0 ≤ P := by
    rw [Matrix.nonneg_iff_posSemidef]
    exact posSemidef_sum Finset.univ fun j _ => absMat_posSemidef (X j)ᴴ
  have hQ_nn : 0 ≤ Q := by
    rw [Matrix.nonneg_iff_posSemidef]
    exact posSemidef_sum Finset.univ fun j _ => absMat_posSemidef (X j)
  have h_block_sum : Matrix.fromBlocks P S Sᴴ Q =
      ∑ j : Fin m, Matrix.fromBlocks (absMat (X j)ᴴ) (X j) (X j)ᴴ (absMat (X j)) := by
    ext (r | r) (c | c) <;> simp [P, S, Q, fromBlocks, Matrix.sum_apply, Matrix.conjTranspose_sum]
  have h_block_psd : (Matrix.fromBlocks P S Sᴴ Q).PosSemidef := by
    rw [h_block_sum]
    exact posSemidef_sum Finset.univ fun j _ => block_abs_posSemidef (X j)
  obtain ⟨U, hU, hS⟩ := exists_unitary_mul_absMat S
  have hU1 : Uᴴ * U = 1 := Matrix.mem_unitaryGroup_iff'.mp hU
  let P₀ := Uᴴ * P * U
  have hP₀_her : P₀.IsHermitian := by
    dsimp only [P₀]
    rw [Matrix.IsHermitian, Matrix.conjTranspose_mul, Matrix.conjTranspose_mul,
      Matrix.conjTranspose_conjTranspose, hP_her.eq, ← Matrix.mul_assoc]
  let D_U : Matrix (Fin d ⊕ Fin d) (Fin d ⊕ Fin d) ℂ := Matrix.fromBlocks Uᴴ 0 0 1
  have h_blk_P₀ : D_U * Matrix.fromBlocks P S Sᴴ Q * D_Uᴴ =
      Matrix.fromBlocks P₀ (absMat S) (absMat S) Q := by
    rw [Matrix.fromBlocks_conjTranspose, Matrix.fromBlocks_multiply, Matrix.fromBlocks_multiply]
    simp only [Matrix.zero_mul, add_zero, zero_add, Matrix.one_mul,
      Matrix.mul_one, Matrix.conjTranspose_conjTranspose, Matrix.conjTranspose_one]
    have hUS : Uᴴ * S = absMat S := by
      conv_lhs => rw [hS, ← Matrix.mul_assoc, hU1, Matrix.one_mul]
    have hSU : Sᴴ * U = absMat S := by
      conv_lhs => rw [hS, Matrix.conjTranspose_mul, (absMat_isHermitian S).eq, Matrix.mul_assoc,
        hU1, Matrix.mul_one]
    simp [P₀, hUS, hSU]
  have h_blk_P₀_psd : (Matrix.fromBlocks P₀ (absMat S) (absMat S) Q).PosSemidef := by
    rw [← h_blk_P₀]
    exact h_block_psd.mul_mul_conjTranspose_same D_U
  have hP₀Q_ge : (2 : ℝ) • (1 : Matrix (Fin d) (Fin d) ℂ) ≤ P₀ + Q := by
    have h2S : (2 : ℝ) • absMat S ≤ P₀ + Q := by
      rw [le_iff_re_dotProduct_le (by
        rw [RCLike.real_smul_eq_coe_smul (K := ℂ)]
        exact (absMat_isHermitian S).smul (Complex.conj_ofReal 2)) (hP₀_her.add hQ_her)]
      intro h
      have hquad := (posSemidef_iff_re_dotProduct_nonneg h_blk_P₀_psd.1).mp h_blk_P₀_psd
        (Sum.elim h (-h))
      have hform : RCLike.re (star (Sum.elim h (-h)) ⬝ᵥ
          Matrix.fromBlocks P₀ (absMat S) (absMat S) Q *ᵥ Sum.elim h (-h)) =
          RCLike.re (star h ⬝ᵥ (P₀ + Q) *ᵥ h) - 2 * RCLike.re (star h ⬝ᵥ absMat S *ᵥ h) := by
        have hdot : star (Sum.elim h (-h)) ⬝ᵥ
            Matrix.fromBlocks P₀ (absMat S) (absMat S) Q *ᵥ Sum.elim h (-h) =
            star h ⬝ᵥ P₀ *ᵥ h + star h ⬝ᵥ Q *ᵥ h -
            (star h ⬝ᵥ absMat S *ᵥ h + star h ⬝ᵥ absMat S *ᵥ h) := by
          simp only [dotProduct, mulVec, Fintype.sum_sum_type, fromBlocks, Matrix.of_apply,
            Sum.elim_inl, Sum.elim_inr, Pi.star_apply, Pi.neg_apply, star_neg, mul_add,
            mul_neg, neg_mul, neg_neg, Finset.mul_sum, Finset.sum_add_distrib,
            Finset.sum_neg_distrib, mul_assoc]
          ring
        rw [hdot]
        simp only [Matrix.add_mulVec, dotProduct_add, map_sub, map_add]
        ring
      have hsm : RCLike.re (star h ⬝ᵥ ((2 : ℝ) • absMat S) *ᵥ h) =
          2 * RCLike.re (star h ⬝ᵥ absMat S *ᵥ h) := by
        rw [RCLike.real_smul_eq_coe_smul (K := ℂ), Matrix.smul_mulVec, dotProduct_smul,
          smul_eq_mul, RCLike.re_ofReal_mul]
      rw [hform] at hquad
      linarith
    have h2_1 : (2 : ℝ) • (1 : Matrix (Fin d) (Fin d) ℂ) ≤ (2 : ℝ) • absMat S := by
      rw [Matrix.le_iff] at hexp ⊢
      rw [← smul_sub, ← Matrix.nonneg_iff_posSemidef]
      exact smul_nonneg (by norm_num) (Matrix.nonneg_iff_posSemidef.mpr hexp)
    exact h2_1.trans h2S
  have hd_pos : 0 < d := by omega
  haveI : Nonempty (Fin d) := Fin.pos_iff_nonempty.mp hd_pos
  have hlast_lt : d - 1 < Fintype.card (Fin d) := by simp; omega
  have h2_le_last : (2 : ℝ) ≤ (hP₀_her.add hQ_her).eigenvalues₀ ⟨d - 1, hlast_lt⟩ :=
    le_eigenvalues₀_of_smul_one_le (hP₀_her.add hQ_her) hP₀Q_ge ⟨d - 1, hlast_lt⟩
  have hn1_lt : n - 1 < Fintype.card (Fin d) := by simp; omega
  have hdn_lt : d - n < Fintype.card (Fin d) := by simp; omega
  have hsum_idx : (n - 1) + (d - n) < Fintype.card (Fin d) := by simp; omega
  have hweyl := weyl_eigenvalues₀_add_le hP₀_her hQ_her ⟨n - 1, hn1_lt⟩ ⟨d - n, hdn_lt⟩ hsum_idx
  have h_idx_eq : (⟨(n - 1) + (d - n), hsum_idx⟩ : Fin (Fintype.card (Fin d))) =
      ⟨d - 1, hlast_lt⟩ := by
    ext; simp; omega
  rw [h_idx_eq] at hweyl
  have hP₀_ev : hP₀_her.eigenvalues₀ ⟨n - 1, hn1_lt⟩ = hP_her.eigenvalues₀ ⟨n - 1, hn1_lt⟩ :=
    congrFun (eigenvalues₀_conj_unitary hP_her hU) ⟨n - 1, hn1_lt⟩
  have hQ_anti : hQ_her.eigenvalues₀ ⟨d - n, hdn_lt⟩ ≤ hQ_her.eigenvalues₀ ⟨n - 1, hn1_lt⟩ :=
    hQ_her.eigenvalues₀_antitone (Fin.mk_le_mk.mpr (by omega))
  have hP_le_PQ : P ≤ P + Q := by
    rw [Matrix.le_iff, add_sub_cancel_left]; exact hQ_nn.posSemidef
  have hQ_le_PQ : Q ≤ P + Q := by
    rw [Matrix.le_iff, add_sub_cancel_right]; exact hP_nn.posSemidef
  have hP_mono := eigenvalues₀_mono_of_le hP_her (hP_her.add hQ_her) hP_le_PQ ⟨n - 1, hn1_lt⟩
  have hQ_mono := eigenvalues₀_mono_of_le hQ_her (hP_her.add hQ_her) hQ_le_PQ ⟨n - 1, hn1_lt⟩
  have h1_le_PQ : 1 ≤ (hP_her.add hQ_her).eigenvalues₀ ⟨n - 1, hn1_lt⟩ := by linarith
  have hsym_eq : ∑ j : Fin m, symAbsMat (X j) = (1 / 2 : ℝ) • (P + Q) := by
    unfold symAbsMat
    rw [← Finset.smul_sum, Finset.sum_add_distrib]
    dsimp only [P, Q]
    rw [add_comm]
  have hsmul_ev := eigenvalues₀_smul_nonneg (hP_her.add hQ_her) (show (0 : ℝ) ≤ 1 / 2 by norm_num)
  have hcp : (∑ j, symAbsMat (X j)).charpoly = ((1 / 2 : ℝ) • (P + Q)).charpoly := by rw [hsym_eq]
  have hev_eq := congrFun (eigenvalues₀_eq_of_charpoly hsym_her
    (by rw [RCLike.real_smul_eq_coe_smul (K := ℂ)]; exact (hP_her.add hQ_her).smul (Complex.conj_ofReal _))
    hcp) ⟨n - 1, by simpa using hnd⟩
  have hsmul_k := congrFun hsmul_ev ⟨n - 1, hn1_lt⟩
  have hidx : (⟨n - 1, by simpa using hnd⟩ : Fin (Fintype.card (Fin d))) = ⟨n - 1, hn1_lt⟩ := rfl
  rw [hidx, hev_eq, hsmul_k]
  linarith

private lemma prop_3_2_witness {ε : ℝ} (hε0 : 0 < ε) {m : ℕ} (hm : 2 ≤ m) :
    ∃ X : Fin m → Matrix (Fin 3) (Fin 3) ℂ,
      (∑ j, X j) ∈ Matrix.unitaryGroup (Fin 3) ℂ ∧
      ∑ j, symAbsMat (X j) =
        diagonal (fun i => ((![(1 + ε) / 2, ε⁻¹, (1 + ε) / 2] i : ℝ) : ℂ)) := by
  let d_vals : Fin 3 → ℝ := ![1, ε, ε⁻¹]
  have hd_pos : ∀ r, 0 < d_vals r := by intro r; fin_cases r <;> simp [d_vals] <;> positivity
  let U : Matrix (Fin 3) (Fin 3) ℂ := !![0, 1, 0; 0, 0, 1; 1, 0, 0]
  have hU_mem : U ∈ Matrix.unitaryGroup (Fin 3) ℂ := by
    rw [Matrix.mem_unitaryGroup_iff]
    ext r c; fin_cases r <;> fin_cases c <;> simp [U, Matrix.mul_apply, Fin.sum_univ_three]
  let u : Fin 3 → Fin 3 → ℂ :=
    ![![1, 0, 0],
      ![0, (1 / Real.sqrt 2 : ℝ), (1 / Real.sqrt 2 : ℝ)],
      ![0, (1 / Real.sqrt 2 : ℝ), -(1 / Real.sqrt 2 : ℝ)]]
  have hsq2r : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
    rw [← mul_inv, Real.mul_self_sqrt (by norm_num)]; norm_num
  have hsq2 : (Real.sqrt 2 : ℂ)⁻¹ * (Real.sqrt 2 : ℂ)⁻¹ = 1 / 2 := by
    rw [← Complex.ofReal_inv, ← Complex.ofReal_mul, hsq2r]; norm_num
  have hu_outer : ∀ r s : Fin 3, ∑ j : Fin 3, u j r * star (u j s) = if r = s then 1 else 0 := by
    intro r s
    fin_cases r <;> fin_cases s <;>
      simp [u, Fin.sum_univ_three, hsq2] <;>
      norm_num
  let e_vec : Fin 3 → Fin 3 → ℂ := fun j r => u j r / (Real.sqrt (d_vals r) : ℂ)
  let c_vec : Fin 3 → Fin 3 → ℂ := fun j => U *ᵥ (fun r => u j r * (Real.sqrt (d_vals r) : ℂ))
  let Y : Fin 3 → Matrix (Fin 3) (Fin 3) ℂ := fun j => Matrix.vecMulVec (c_vec j) (star (e_vec j))
  have hc_dot : ∀ j k : Fin 3, star (c_vec j) ⬝ᵥ c_vec k =
      ∑ r : Fin 3, star (u j r) * u k r * (d_vals r : ℂ) := by
    intro j k
    have hU1 : Uᴴ * U = 1 := Matrix.mem_unitaryGroup_iff'.mp hU_mem
    have hrew : star (c_vec j) ⬝ᵥ c_vec k =
        star (fun r => u j r * (Real.sqrt (d_vals r) : ℂ)) ⬝ᵥ
          (Uᴴ * U) *ᵥ (fun r => u k r * (Real.sqrt (d_vals r) : ℂ)) := by
      dsimp [c_vec]
      conv_rhs => rw [← Matrix.mulVec_mulVec, dotProduct_mulVec, Matrix.vecMul_conjTranspose, star_star]
    rw [hrew, hU1, Matrix.one_mulVec]
    simp only [dotProduct, Pi.star_apply, star_mul, RCLike.star_def, Complex.conj_ofReal]
    refine Finset.sum_congr rfl fun r _ => ?_
    have hsq : (Real.sqrt (d_vals r) : ℂ) * (Real.sqrt (d_vals r) : ℂ) = (d_vals r : ℂ) := by
      exact_mod_cast Real.mul_self_sqrt (hd_pos r).le
    calc
      ((Real.sqrt (d_vals r) : ℂ) * (starRingEnd ℂ) (u j r)) *
          (u k r * (Real.sqrt (d_vals r) : ℂ))
          = (starRingEnd ℂ) (u j r) * u k r * ((Real.sqrt (d_vals r) : ℂ) * (Real.sqrt (d_vals r) : ℂ)) := by ring
      _ = star (u j r) * u k r * (d_vals r : ℂ) := by rw [hsq]; rfl
  have he_dot : ∀ j k : Fin 3, star (e_vec j) ⬝ᵥ e_vec k =
      ∑ r : Fin 3, star (u j r) * u k r / (d_vals r : ℂ) := by
    intro j k
    simp only [e_vec, dotProduct, Pi.star_apply, star_div₀, RCLike.star_def, Complex.conj_ofReal]
    refine Finset.sum_congr rfl fun r _ => ?_
    have hsq : (Real.sqrt (d_vals r) : ℂ) * (Real.sqrt (d_vals r) : ℂ) = (d_vals r : ℂ) := by
      exact_mod_cast Real.mul_self_sqrt (hd_pos r).le
    calc
      (starRingEnd ℂ) (u j r) / (Real.sqrt (d_vals r) : ℂ) * (u k r / (Real.sqrt (d_vals r) : ℂ))
          = (star (u j r) * u k r) / ((Real.sqrt (d_vals r) : ℂ) * (Real.sqrt (d_vals r) : ℂ)) := by
            simp [RCLike.star_def]; ring
      _ = star (u j r) * u k r / (d_vals r : ℂ) := by rw [hsq]
  have hce_orth01 : star (c_vec 0) ⬝ᵥ c_vec 1 = 0 ∧ star (e_vec 0) ⬝ᵥ e_vec 1 = 0 := by
    rw [hc_dot 0 1, he_dot 0 1, Fin.sum_univ_three, Fin.sum_univ_three]
    simp [u]
  have hce_norm0 : star (c_vec 0) ⬝ᵥ c_vec 0 = 1 ∧ star (e_vec 0) ⬝ᵥ e_vec 0 = 1 := by
    rw [hc_dot 0 0, he_dot 0 0, Fin.sum_univ_three, Fin.sum_univ_three]
    simp [u, d_vals]
  have hce_norm1 : star (c_vec 1) ⬝ᵥ c_vec 1 = ((ε + ε⁻¹) / 2 : ℝ) ∧
      star (e_vec 1) ⬝ᵥ e_vec 1 = ((ε + ε⁻¹) / 2 : ℝ) := by
    rw [hc_dot 1 1, he_dot 1 1, Fin.sum_univ_three, Fin.sum_univ_three]
    simp only [u, d_vals, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val,
      star_zero, zero_mul, star_div₀, star_one, RCLike.star_def, Complex.conj_ofReal, one_div]
    constructor <;>
    · push_cast
      simp [div_eq_mul_inv, ← mul_assoc, hsq2]
      ring
  have hce_norm2 : star (c_vec 2) ⬝ᵥ c_vec 2 = ((ε + ε⁻¹) / 2 : ℝ) ∧
      star (e_vec 2) ⬝ᵥ e_vec 2 = ((ε + ε⁻¹) / 2 : ℝ) := by
    rw [hc_dot 2 2, he_dot 2 2, Fin.sum_univ_three, Fin.sum_univ_three]
    simp only [u, d_vals, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val,
      star_zero, zero_mul, star_div₀, star_one, RCLike.star_def, Complex.conj_ofReal, one_div,
      star_neg, neg_mul, mul_neg, neg_neg]
    constructor <;>
    · push_cast
      simp [div_eq_mul_inv, ← mul_assoc, hsq2]
      ring
  have hdot_mul : ∀ (r s : Fin 3) (a b p q : Fin 3 → ℂ),
      (∑ t : Fin 3, (a r * star (b t)) * (p t * star (q s))) =
        (star b ⬝ᵥ p) * (a r * star (q s)) := by
    intro r s a b p q
    simp only [dotProduct, Pi.star_apply, Finset.sum_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun t _ => ?_; ring
  have h01' : star (c_vec 1) ⬝ᵥ c_vec 0 = 0 := by
    rw [star_dotProduct, hce_orth01.1, star_zero]
  have he01' : star (e_vec 1) ⬝ᵥ e_vec 0 = 0 := by
    rw [star_dotProduct, hce_orth01.2, star_zero]
  have h_abs_Y01 : absMat (Y 0 + Y 1) =
      Matrix.vecMulVec (e_vec 0) (star (e_vec 0)) + Matrix.vecMulVec (e_vec 1) (star (e_vec 1)) := by
    apply absMat_eq_of_sq_eq
    · rw [Matrix.nonneg_iff_posSemidef]
      exact (posSemidef_vecMulVec_self_star (e_vec 0)).add (posSemidef_vecMulVec_self_star (e_vec 1))
    · ext r s
      simp only [Y, Matrix.add_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
        Matrix.vecMulVec_apply, Pi.star_apply, star_add, star_mul, star_star]
      simp only [add_mul, mul_add, Finset.sum_add_distrib, hdot_mul r s]
      rw [hce_norm0.1, hce_norm0.2, hce_norm1.1, hce_norm1.2, hce_orth01.1, hce_orth01.2,
        h01', he01']
  have h_abs_Y01h : absMat (Y 0 + Y 1)ᴴ =
      Matrix.vecMulVec (c_vec 0) (star (c_vec 0)) + Matrix.vecMulVec (c_vec 1) (star (c_vec 1)) := by
    apply absMat_eq_of_sq_eq
    · rw [Matrix.nonneg_iff_posSemidef]
      exact (posSemidef_vecMulVec_self_star (c_vec 0)).add (posSemidef_vecMulVec_self_star (c_vec 1))
    · ext r s
      simp only [Y, Matrix.conjTranspose_add, Matrix.conjTranspose_conjTranspose, Matrix.add_apply,
        Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.vecMulVec_apply, Pi.star_apply,
        star_add, star_mul, star_star]
      simp only [add_mul, mul_add, Finset.sum_add_distrib, hdot_mul r s]
      rw [hce_norm0.1, hce_norm0.2, hce_norm1.1, hce_norm1.2, hce_orth01.1, hce_orth01.2,
        h01', he01']
  have h_abs_Y2 : absMat (Y 2) = Matrix.vecMulVec (e_vec 2) (star (e_vec 2)) := by
    apply absMat_eq_of_sq_eq
    · rw [Matrix.nonneg_iff_posSemidef]; exact posSemidef_vecMulVec_self_star (e_vec 2)
    · ext r s
      simp only [Y, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.vecMulVec_apply,
        Pi.star_apply, star_mul, star_star]
      rw [hdot_mul r s, hdot_mul r s, hce_norm2.1, hce_norm2.2]
  have h_abs_Y2h : absMat (Y 2)ᴴ = Matrix.vecMulVec (c_vec 2) (star (c_vec 2)) := by
    apply absMat_eq_of_sq_eq
    · rw [Matrix.nonneg_iff_posSemidef]; exact posSemidef_vecMulVec_self_star (c_vec 2)
    · ext r s
      simp only [Y, Matrix.conjTranspose_conjTranspose, Matrix.mul_apply, Matrix.conjTranspose_apply,
        Matrix.vecMulVec_apply, Pi.star_apply, star_mul, star_star]
      rw [hdot_mul r s, hdot_mul r s, hce_norm2.1, hce_norm2.2]
  let X : Fin m → Matrix (Fin 3) (Fin 3) ℂ := fun j =>
    if j.1 = 0 then Y 0 + Y 1 else if j.1 = 1 then Y 2 else 0
  have hX_sum : ∑ j : Fin m, X j = U := by
    have hsplit : ∑ j : Fin m, X j = (Y 0 + Y 1) + Y 2 :=
      sum_fin_two_support hm (Y 0 + Y 1) (Y 2)
    rw [hsplit, add_assoc]
    ext r s
    have hYsum : (Y 0 + (Y 1 + Y 2)) r s =
        ∑ t : Fin 3, U r t * ((Real.sqrt (d_vals t) : ℂ) / (Real.sqrt (d_vals s) : ℂ)) *
          (∑ j : Fin 3, u j t * star (u j s)) := by
      simp only [Matrix.add_apply, Y, Matrix.vecMulVec_apply, Pi.star_apply, c_vec, e_vec,
        Matrix.mulVec, dotProduct, star_div₀, RCLike.star_def, Complex.conj_ofReal]
      simp only [Fin.sum_univ_three]
      ring
    rw [hYsum]
    have hsimp : ∑ t : Fin 3, U r t * ((Real.sqrt (d_vals t) : ℂ) / (Real.sqrt (d_vals s) : ℂ)) *
        (if t = s then 1 else 0) = U r s := by
      rw [Finset.sum_eq_single s]
      · have hne : (Real.sqrt (d_vals s) : ℂ) ≠ 0 := by
          exact_mod_cast ne_of_gt (Real.sqrt_pos.mpr (hd_pos s))
        simp [div_self hne]
      · intro t _ hts; simp [hts]
      · intro hs; exact absurd (Finset.mem_univ s) hs
    calc
      ∑ t : Fin 3, U r t * ((Real.sqrt (d_vals t) : ℂ) / (Real.sqrt (d_vals s) : ℂ)) *
          (∑ j : Fin 3, u j t * star (u j s))
          = ∑ t : Fin 3, U r t * ((Real.sqrt (d_vals t) : ℂ) / (Real.sqrt (d_vals s) : ℂ)) *
              (if t = s then 1 else 0) := by
            refine Finset.sum_congr rfl fun t _ => ?_; rw [hu_outer t s]
      _ = U r s := hsimp
  have h_sum_e : Matrix.vecMulVec (e_vec 0) (star (e_vec 0)) +
      Matrix.vecMulVec (e_vec 1) (star (e_vec 1)) +
      Matrix.vecMulVec (e_vec 2) (star (e_vec 2)) =
      diagonal (fun i => (((d_vals i)⁻¹ : ℝ) : ℂ)) := by
    ext r s
    simp only [Matrix.add_apply, Matrix.vecMulVec_apply, Pi.star_apply, e_vec, star_div₀,
      RCLike.star_def, Complex.conj_ofReal]
    have h1 : u 0 r / (Real.sqrt (d_vals r) : ℂ) * ((starRingEnd ℂ) (u 0 s) / (Real.sqrt (d_vals s) : ℂ)) +
        u 1 r / (Real.sqrt (d_vals r) : ℂ) * ((starRingEnd ℂ) (u 1 s) / (Real.sqrt (d_vals s) : ℂ)) +
        u 2 r / (Real.sqrt (d_vals r) : ℂ) * ((starRingEnd ℂ) (u 2 s) / (Real.sqrt (d_vals s) : ℂ)) =
        (∑ j : Fin 3, u j r * star (u j s)) / ((Real.sqrt (d_vals r) : ℂ) * (Real.sqrt (d_vals s) : ℂ)) := by
      rw [Fin.sum_univ_three]; simp [RCLike.star_def]; ring
    rw [h1, hu_outer r s]
    by_cases hrs : r = s
    · subst hrs
      have hsq : (Real.sqrt (d_vals r) : ℂ) * (Real.sqrt (d_vals r) : ℂ) = (d_vals r : ℂ) := by
        exact_mod_cast Real.mul_self_sqrt (hd_pos r).le
      simp [hsq, diagonal_apply, one_div]
    · simp [hrs, diagonal_apply]
  have h_sum_c : Matrix.vecMulVec (c_vec 0) (star (c_vec 0)) +
      Matrix.vecMulVec (c_vec 1) (star (c_vec 1)) +
      Matrix.vecMulVec (c_vec 2) (star (c_vec 2)) =
      U * diagonal (fun i => ((d_vals i : ℝ) : ℂ)) * Uᴴ := by
    ext r s
    simp only [Matrix.add_apply, Matrix.vecMulVec_apply, Pi.star_apply, c_vec, Matrix.mulVec,
      dotProduct, Matrix.mul_apply, Matrix.diagonal_apply, Matrix.conjTranspose_apply,
      RCLike.star_def]
    have houter : ∑ j : Fin 3, (∑ a : Fin 3, U r a * (u j a * (Real.sqrt (d_vals a) : ℂ))) *
        (starRingEnd ℂ) (∑ b : Fin 3, U s b * (u j b * (Real.sqrt (d_vals b) : ℂ))) =
        ∑ a : Fin 3, ∑ b : Fin 3, U r a * (starRingEnd ℂ) (U s b) *
          ((Real.sqrt (d_vals a) : ℂ) * (Real.sqrt (d_vals b) : ℂ)) *
          (∑ j : Fin 3, u j a * star (u j b)) := by
      simp only [Fin.sum_univ_three, map_add, map_mul, Complex.conj_ofReal, RCLike.star_def]
      ring
    have h_lhs_sum : (∑ x : Fin 3, U r x * (u 0 x * ↑(Real.sqrt (d_vals x)))) *
          (starRingEnd ℂ) (∑ x : Fin 3, U s x * (u 0 x * ↑(Real.sqrt (d_vals x)))) +
        (∑ x : Fin 3, U r x * (u 1 x * ↑(Real.sqrt (d_vals x)))) *
          (starRingEnd ℂ) (∑ x : Fin 3, U s x * (u 1 x * ↑(Real.sqrt (d_vals x)))) +
        (∑ x : Fin 3, U r x * (u 2 x * ↑(Real.sqrt (d_vals x)))) *
          (starRingEnd ℂ) (∑ x : Fin 3, U s x * (u 2 x * ↑(Real.sqrt (d_vals x)))) =
        ∑ j : Fin 3, (∑ a : Fin 3, U r a * (u j a * (Real.sqrt (d_vals a) : ℂ))) *
          (starRingEnd ℂ) (∑ b : Fin 3, U s b * (u j b * (Real.sqrt (d_vals b) : ℂ))) := by
      symm
      exact Fin.sum_univ_three _
    rw [h_lhs_sum, houter]
    have h_inner : ∀ a : Fin 3, ∑ b : Fin 3, U r a * (starRingEnd ℂ) (U s b) *
        ((Real.sqrt (d_vals a) : ℂ) * (Real.sqrt (d_vals b) : ℂ)) *
        (∑ j : Fin 3, u j a * star (u j b)) =
        U r a * (d_vals a : ℂ) * (starRingEnd ℂ) (U s a) := by
      intro a
      have hcon : ∀ b : Fin 3, ∑ j : Fin 3, u j a * star (u j b) = if a = b then 1 else 0 :=
        hu_outer a
      simp only [hcon]
      rw [Finset.sum_eq_single a]
      · have hsq : (Real.sqrt (d_vals a) : ℂ) * (Real.sqrt (d_vals a) : ℂ) = (d_vals a : ℂ) := by
          exact_mod_cast Real.mul_self_sqrt (hd_pos a).le
        simp [hsq]; ring
      · intro b _ hba; simp [Ne.symm hba]
      · intro ha; exact absurd (Finset.mem_univ a) ha
    simp_rw [h_inner]
    refine Finset.sum_congr rfl fun a _ => ?_
    simp [Finset.sum_ite_eq']
  have h_sum_sym : ∑ j : Fin m, symAbsMat (X j) =
      diagonal (fun i => ((![(1 + ε) / 2, ε⁻¹, (1 + ε) / 2] i : ℝ) : ℂ)) := by
    have hterm_sym : ∀ j : Fin m, symAbsMat (X j) =
        if j.1 = 0 then symAbsMat (Y 0 + Y 1)
        else if j.1 = 1 then symAbsMat (Y 2) else 0 := by
      intro j
      by_cases h0 : j.1 = 0
      · simp [X, h0]
      · by_cases h1 : j.1 = 1
        · simp [X, h0, h1]
        · have hXj : X j = 0 := by simp [X, h0, h1]
          simp [h0, h1, hXj, symAbsMat, absMat, CFC.abs_zero]
    have hsplit : ∑ j : Fin m, symAbsMat (X j) = symAbsMat (Y 0 + Y 1) + symAbsMat (Y 2) := by
      simp_rw [hterm_sym]
      exact sum_fin_two_support hm _ _
    rw [hsplit]
    unfold symAbsMat
    rw [← smul_add]
    have hsum_all : (absMat (Y 0 + Y 1) + absMat (Y 0 + Y 1)ᴴ) + (absMat (Y 2) + absMat (Y 2)ᴴ) =
        diagonal (fun i => (((d_vals i)⁻¹ : ℝ) : ℂ)) +
          U * diagonal (fun i => ((d_vals i : ℝ) : ℂ)) * Uᴴ := by
      rw [h_abs_Y01, h_abs_Y01h, h_abs_Y2, h_abs_Y2h]
      have hr : (Matrix.vecMulVec (e_vec 0) (star (e_vec 0)) +
            Matrix.vecMulVec (e_vec 1) (star (e_vec 1))) +
          (Matrix.vecMulVec (c_vec 0) (star (c_vec 0)) +
            Matrix.vecMulVec (c_vec 1) (star (c_vec 1))) +
          (Matrix.vecMulVec (e_vec 2) (star (e_vec 2)) +
            Matrix.vecMulVec (c_vec 2) (star (c_vec 2))) =
          (Matrix.vecMulVec (e_vec 0) (star (e_vec 0)) +
            Matrix.vecMulVec (e_vec 1) (star (e_vec 1)) +
            Matrix.vecMulVec (e_vec 2) (star (e_vec 2))) +
          (Matrix.vecMulVec (c_vec 0) (star (c_vec 0)) +
            Matrix.vecMulVec (c_vec 1) (star (c_vec 1)) +
            Matrix.vecMulVec (c_vec 2) (star (c_vec 2))) := by abel
      rw [hr, h_sum_e, h_sum_c]
    rw [hsum_all]
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [U, d_vals, diagonal_apply, Matrix.mul_apply, Matrix.vecMul, dotProduct,
        Fin.sum_univ_three, Matrix.conjTranspose_apply, Complex.real_smul] <;>
      (push_cast; ring)
  exact ⟨X, hX_sum.symm ▸ hU_mem, h_sum_sym⟩

/-- **Aouichaoui--Lee Proposition 3.2**: for every `0 < ε < 1` and `m ≥ 2`, there exist
`X_0, ..., X_{m-1} ∈ M₃(ℂ)` whose sum is unitary and `λ₂(∑ |X_j|_sym) = (1 + ε) / 2`. -/
theorem prop_3_2_sym_modulus_sharp {ε : ℝ} (hε0 : 0 < ε) (hε1 : ε < 1) {m : ℕ} (hm : 2 ≤ m) :
    ∃ X : Fin m → Matrix (Fin 3) (Fin 3) ℂ,
      (∑ j, X j) ∈ Matrix.unitaryGroup (Fin 3) ℂ ∧
      (by
        rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
        exact Finset.sum_congr rfl fun j _ => (symAbsMat_isHermitian (X j)).eq :
          (∑ j, symAbsMat (X j)).IsHermitian).eigenvalues₀ ⟨1, by simp⟩ = (1 + ε) / 2 := by
  obtain ⟨X, hX_u, hX_sym⟩ := prop_3_2_witness hε0 hm
  refine ⟨X, hX_u, ?_⟩
  have hsym_her : (∑ j, symAbsMat (X j)).IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
    exact Finset.sum_congr rfl fun j _ => (symAbsMat_isHermitian (X j)).eq
  have h_order1 : (1 + ε) / 2 ≤ ε⁻¹ := by
    have h1 : 1 < ε⁻¹ := (one_lt_inv₀ hε0).mpr hε1
    linarith
  let D_sorted : Matrix (Fin 3) (Fin 3) ℂ :=
    diagonal (fun i => ((![ε⁻¹, (1 + ε) / 2, (1 + ε) / 2] i : ℝ) : ℂ))
  have hD_her : D_sorted.IsHermitian := by
    ext i j; by_cases hij : i = j <;> simp [D_sorted, hij, eq_comm]
  have hchar : (∑ j, symAbsMat (X j)).charpoly = D_sorted.charpoly := by
    rw [hX_sym, Matrix.charpoly_diagonal, Matrix.charpoly_diagonal]
    simp only [Fin.prod_univ_three, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val]
    ring
  have hev := eigenvalues₀_eq_of_charpoly hsym_her hD_her hchar
  have hdiag := eigenvalues₀_diagonal_fin3 h_order1 le_rfl
  rw [congrFun hev ⟨1, by simp⟩]
  exact (hdiag ⟨1, by simp⟩).trans rfl

private lemma absMat_reindex {α β : Type*} [Fintype α] [Fintype β] [DecidableEq α] [DecidableEq β]
    (e : α ≃ β) (M : Matrix α α ℂ) :
    absMat (Matrix.reindex e e M) = Matrix.reindex e e (absMat M) := by
  apply absMat_eq_of_sq_eq
  · rw [Matrix.nonneg_iff_posSemidef]
    exact (absMat_posSemidef M).submatrix e.symm
  · rw [show Matrix.reindex e e (absMat M) = Matrix.reindexAlgEquiv ℂ ℂ e (absMat M) from rfl,
      ← map_mul, absMat_mul_self, Matrix.conjTranspose_reindex,
      show Matrix.reindex e e Mᴴ = Matrix.reindexAlgEquiv ℂ ℂ e Mᴴ from rfl,
      show Matrix.reindex e e M = Matrix.reindexAlgEquiv ℂ ℂ e M from rfl, ← map_mul]

private lemma absMat_fromBlocks_diag {d : Type*} [Fintype d] [DecidableEq d] (M : Matrix d d ℂ) :
    absMat (Matrix.fromBlocks M 0 0 M) = Matrix.fromBlocks (absMat M) 0 0 (absMat M) := by
  apply absMat_eq_of_sq_eq
  · rw [Matrix.nonneg_iff_posSemidef, Matrix.posSemidef_iff_dotProduct_mulVec]
    refine ⟨?_, fun v => ?_⟩
    · rw [Matrix.IsHermitian, Matrix.fromBlocks_conjTranspose, (absMat_isHermitian M).eq]
      simp
    · have hv : star v ⬝ᵥ Matrix.fromBlocks (absMat M) 0 0 (absMat M) *ᵥ v =
          star (fun i => v (Sum.inl i)) ⬝ᵥ (absMat M) *ᵥ (fun i => v (Sum.inl i)) +
          star (fun i => v (Sum.inr i)) ⬝ᵥ (absMat M) *ᵥ (fun i => v (Sum.inr i)) := by
        simp [dotProduct, mulVec, Fintype.sum_sum_type, fromBlocks]
      rw [hv]
      exact add_nonneg ((absMat_posSemidef M).dotProduct_mulVec_nonneg _)
        ((absMat_posSemidef M).dotProduct_mulVec_nonneg _)
  · rw [Matrix.fromBlocks_conjTranspose, Matrix.fromBlocks_multiply, Matrix.fromBlocks_multiply]
    simp [absMat_mul_self]

/-- **Aouichaoui--Lee Proposition 3.2 (`d = 6`, `n = 3`)**: for every `0 < ε < 1` and `m ≥ 2`,
the `2 × 2` block-diagonal replication in `M₆(ℂ)` has unitary sum and `λ₃(∑ |Z_j|_sym) = (1 + ε) / 2`. -/
theorem thm_3_1_sharp_dim6 {ε : ℝ} (hε0 : 0 < ε) (hε1 : ε < 1) {m : ℕ} (hm : 2 ≤ m) :
    ∃ Z : Fin m → Matrix (Fin 6) (Fin 6) ℂ,
      (∑ j, Z j) ∈ Matrix.unitaryGroup (Fin 6) ℂ ∧
      (by
        rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
        exact Finset.sum_congr rfl fun j _ => (symAbsMat_isHermitian (Z j)).eq :
          (∑ j, symAbsMat (Z j)).IsHermitian).eigenvalues₀ ⟨2, by simp⟩ = (1 + ε) / 2 := by
  obtain ⟨X, hX_u, hX_sym⟩ := prop_3_2_witness hε0 hm
  let e : Fin 3 ⊕ Fin 3 ≃ Fin 6 := finSumFinEquiv
  let B : Fin m → Matrix (Fin 3 ⊕ Fin 3) (Fin 3 ⊕ Fin 3) ℂ :=
    fun j => Matrix.fromBlocks (X j) 0 0 (X j)
  let Z : Fin m → Matrix (Fin 6) (Fin 6) ℂ := fun j => Matrix.reindex e e (B j)
  have hB_sum : ∑ j : Fin m, B j = Matrix.fromBlocks (∑ j, X j) 0 0 (∑ j, X j) := by
    ext (r | r) (c | c) <;> simp [B, fromBlocks, Matrix.sum_apply]
  have hZ_sum : ∑ j : Fin m, Z j = Matrix.reindex e e (∑ j : Fin m, B j) := by
    simp_rw [Z, show ∀ j, Matrix.reindex e e (B j) = Matrix.reindexAlgEquiv ℂ ℂ e (B j) from fun _ => rfl]
    rw [← map_sum]
    rfl
  have hZ_u : (∑ j : Fin m, Z j) ∈ Matrix.unitaryGroup (Fin 6) ℂ := by
    rw [Matrix.mem_unitaryGroup_iff, hZ_sum, hB_sum]
    have hS_u : (∑ j, X j) * (∑ j, X j)ᴴ = 1 := by
      rw [← star_eq_conjTranspose]
      exact Matrix.mem_unitaryGroup_iff.mp hX_u
    rw [star_eq_conjTranspose, Matrix.conjTranspose_reindex,
      show Matrix.reindex e e (Matrix.fromBlocks (∑ j, X j) 0 0 (∑ j, X j)) =
        Matrix.reindexAlgEquiv ℂ ℂ e (Matrix.fromBlocks (∑ j, X j) 0 0 (∑ j, X j)) from rfl,
      show Matrix.reindex e e (Matrix.fromBlocks (∑ j, X j) 0 0 (∑ j, X j))ᴴ =
        Matrix.reindexAlgEquiv ℂ ℂ e (Matrix.fromBlocks (∑ j, X j) 0 0 (∑ j, X j))ᴴ from rfl,
      ← map_mul, Matrix.fromBlocks_conjTranspose, Matrix.fromBlocks_multiply]
    simp only [Matrix.conjTranspose_zero, Matrix.mul_zero, Matrix.zero_mul, add_zero, zero_add,
      hS_u, Matrix.fromBlocks_one, map_one]
  have hZ_sym_blk : ∀ j : Fin m,
      symAbsMat (Z j) = Matrix.reindex e e (Matrix.fromBlocks (symAbsMat (X j)) 0 0 (symAbsMat (X j))) := by
    intro j
    unfold symAbsMat
    dsimp only [Z, B]
    rw [absMat_reindex, Matrix.conjTranspose_reindex, absMat_reindex,
      absMat_fromBlocks_diag (X j), Matrix.fromBlocks_conjTranspose]
    simp only [Matrix.conjTranspose_zero]
    rw [absMat_fromBlocks_diag (X j)ᴴ]
    ext r c
    simp only [Matrix.smul_apply, Matrix.add_apply, Matrix.reindex_apply]
    cases h1 : e.symm r <;> cases h2 : e.symm c <;>
      simp [fromBlocks, Complex.real_smul, h1, h2] <;>
      try ring
  have hZ_sym : ∑ j : Fin m, symAbsMat (Z j) =
      Matrix.reindex e e (Matrix.fromBlocks
        (diagonal (fun i => ((![(1 + ε) / 2, ε⁻¹, (1 + ε) / 2] i : ℝ) : ℂ))) 0 0
        (diagonal (fun i => ((![(1 + ε) / 2, ε⁻¹, (1 + ε) / 2] i : ℝ) : ℂ)))) := by
    simp_rw [hZ_sym_blk,
      show ∀ M : Matrix (Fin 3 ⊕ Fin 3) (Fin 3 ⊕ Fin 3) ℂ,
        Matrix.reindex e e M = Matrix.reindexAlgEquiv ℂ ℂ e M from fun _ => rfl]
    rw [← map_sum]
    congr 1
    ext (r | r) (c | c) <;> simp [fromBlocks, Matrix.sum_apply, ← hX_sym]
  refine ⟨Z, hZ_u, ?_⟩
  have hsym_her : (∑ j, symAbsMat (Z j)).IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
    exact Finset.sum_congr rfl fun j _ => (symAbsMat_isHermitian (Z j)).eq
  let v6 : Fin 6 → ℝ := ![ε⁻¹, ε⁻¹, (1 + ε) / 2, (1 + ε) / 2, (1 + ε) / 2, (1 + ε) / 2]
  have h_order : (1 + ε) / 2 ≤ ε⁻¹ := by
    have h1 : 1 < ε⁻¹ := (one_lt_inv₀ hε0).mpr hε1
    linarith
  have hv6_val : ∀ k : Fin 6, v6 k = if k.1 < 2 then ε⁻¹ else (1 + ε) / 2 := by
    intro k; fin_cases k <;> rfl
  have hv6_anti : Antitone v6 := by
    intro i j hij
    rw [hv6_val i, hv6_val j]
    by_cases hi : i.1 < 2 <;> by_cases hj : j.1 < 2 <;> simp [hi, hj]
    · exact h_order
    · exact absurd (Nat.lt_of_le_of_lt (Fin.le_def.mp hij) hj) hi
  let D6 : Matrix (Fin 6) (Fin 6) ℂ := diagonal (fun i => (v6 i : ℂ))
  have hD6_her : D6.IsHermitian := by
    ext i j; by_cases hij : i = j <;> simp [D6, hij, eq_comm]
  have hchar : (∑ j, symAbsMat (Z j)).charpoly = D6.charpoly := by
    rw [hZ_sym, Matrix.charpoly_reindex e, Matrix.charpoly_fromBlocks_zero₁₂,
      Matrix.charpoly_diagonal, Matrix.charpoly_diagonal,
      Fin.prod_univ_three, Fin.prod_univ_six]
    have g0 : (![(1 + ε) / 2, ε⁻¹, (1 + ε) / 2] : Fin 3 → ℝ) 0 = (1 + ε) / 2 := rfl
    have g1 : (![(1 + ε) / 2, ε⁻¹, (1 + ε) / 2] : Fin 3 → ℝ) 1 = ε⁻¹ := rfl
    have g2 : (![(1 + ε) / 2, ε⁻¹, (1 + ε) / 2] : Fin 3 → ℝ) 2 = (1 + ε) / 2 := rfl
    have h0 : v6 0 = ε⁻¹ := rfl
    have h1 : v6 1 = ε⁻¹ := rfl
    have h2 : v6 2 = (1 + ε) / 2 := rfl
    have h3 : v6 3 = (1 + ε) / 2 := rfl
    have h4 : v6 4 = (1 + ε) / 2 := rfl
    have h5 : v6 5 = (1 + ε) / 2 := rfl
    rw [g0, g1, g2, h0, h1, h2, h3, h4, h5]
    ring
  have hev := eigenvalues₀_eq_of_charpoly hsym_her hD6_her hchar
  have hdiag := eigenvalues₀_diagonal_of_antitone v6 hv6_anti
  rw [congrFun hev ⟨2, by simp⟩]
  exact (hdiag ⟨2, by simp⟩).trans rfl

end Section3SymmetricModulus

section Section4Prop44

/-- `f(t) = t / (1 + t)` is nonnegative and concave on `[0, ∞)`. -/
def fProp44 (t : ℝ) : ℝ := t / (1 + t)

lemma fProp44_nonneg {t : ℝ} (ht : 0 ≤ t) : 0 ≤ fProp44 t :=
  div_nonneg ht (by linarith)

lemma fProp44_concaveOn : ConcaveOn ℝ (Set.Ici 0) fProp44 := by
  refine ⟨convex_Ici 0, fun x hx y hy a b ha hb hab => ?_⟩
  simp only [Set.mem_Ici] at hx hy
  simp only [smul_eq_mul, fProp44]
  have hx1 : 0 < 1 + x := by linarith
  have hy1 : 0 < 1 + y := by linarith
  have hxy1 : 0 < 1 + (a * x + b * y) := by nlinarith
  rw [← sub_nonneg]
  have hb1 : b = 1 - a := by linarith
  have hxy1' : 1 + (a * x + (1 - a) * y) ≠ 0 := by rw [← hb1]; exact hxy1.ne'
  have hdiff : (a * x + b * y) / (1 + (a * x + b * y)) - (a * (x / (1 + x)) + b * (y / (1 + y))) =
      a * b * (x - y) ^ 2 / ((1 + (a * x + b * y)) * (1 + x) * (1 + y)) := by
    rw [hb1]
    field_simp [hx1.ne', hy1.ne', hxy1']
    ring
  rw [hdiff]
  exact div_nonneg (mul_nonneg (mul_nonneg ha hb) (sq_nonneg _)) (by positivity)

/-- **Aouichaoui--Lee Proposition 4.4**: In `M₂(ℂ)` with `f(t) = t / (1 + t)`
(smooth, strictly increasing, concave on `[0, ∞)` with `f(0) = 0`),
there exist real rank-one projections `A, B` such that NO unitaries `U, V` satisfy
simultaneously `f(A+B) ≤ U f(A) Uᴴ + V f(B) Vᴴ`, `U f(A) Uᴴ ≤ f(A+B)`, and `V f(B) Vᴴ ≤ f(A+B)`. -/
theorem prop_4_4_triple_counterexample :
    ∃ A B : Matrix (Fin 2) (Fin 2) ℂ,
      A.PosSemidef ∧ B.PosSemidef ∧
      ∀ U V : Matrix (Fin 2) (Fin 2) ℂ,
        U ∈ Matrix.unitaryGroup (Fin 2) ℂ → V ∈ Matrix.unitaryGroup (Fin 2) ℂ →
        ¬ (cfc fProp44 (A + B) ≤ U * cfc fProp44 A * Uᴴ + V * cfc fProp44 B * Vᴴ ∧
           U * cfc fProp44 A * Uᴴ ≤ cfc fProp44 (A + B) ∧
           V * cfc fProp44 B * Vᴴ ≤ cfc fProp44 (A + B)) := by
  let A : Matrix (Fin 2) (Fin 2) ℂ := !![1, 0; 0, 0]
  let B : Matrix (Fin 2) (Fin 2) ℂ := (1 / 2 : ℝ) • !![1, 1; 1, 1]
  have hA_psd : A.PosSemidef := by
    have hvec : A = Matrix.vecMulVec ![1, 0] (star ![1, 0]) := by
      ext i j; fin_cases i <;> fin_cases j <;> simp [A, vecMulVec_apply]
    rw [hvec]; exact posSemidef_vecMulVec_self_star _
  have hB_psd : B.PosSemidef := by
    let w : Fin 2 → ℂ := ![((1 / Real.sqrt 2 : ℝ) : ℂ), ((1 / Real.sqrt 2 : ℝ) : ℂ)]
    have hvec : B = Matrix.vecMulVec w (star w) := by
      have h2r : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
        rw [← mul_inv, Real.mul_self_sqrt (by norm_num)]; norm_num
      have h2 : (Real.sqrt 2 : ℂ)⁻¹ * (Real.sqrt 2 : ℂ)⁻¹ = 1 / 2 := by
        rw [← Complex.ofReal_inv, ← Complex.ofReal_mul, h2r]; norm_num
      ext i j; fin_cases i <;> fin_cases j <;>
        simp [B, w, vecMulVec_apply, Complex.real_smul, h2]
    rw [hvec]; exact posSemidef_vecMulVec_self_star w
  have hAB_psd : (A + B).PosSemidef := hA_psd.add hB_psd
  have h_cfc_eq : ∀ {T F Tinv : Matrix (Fin 2) (Fin 2) ℂ}
      (hT : T.PosSemidef) (hinv : Tinv * (1 + T) = 1) (hF : Tinv * T = F),
      cfc fProp44 T = F := by
    intro T F Tinv hT hinv hF
    rw [hT.1.cfc_eq fProp44, IsHermitian.cfc]
    let W := hT.1.eigenvectorUnitary
    have hmul : (1 + T) * (Unitary.conjStarAlgAut ℂ _ W
        (diagonal (RCLike.ofReal ∘ fProp44 ∘ hT.1.eigenvalues))) = T := by
      have h1T : (1 + T) = Unitary.conjStarAlgAut ℂ _ W
          (diagonal (RCLike.ofReal ∘ (fun i => 1 + hT.1.eigenvalues i))) := by
        conv_lhs => rw [hT.1.spectral_theorem]
        rw [← map_one (Unitary.conjStarAlgAut ℂ (Matrix (Fin 2) (Fin 2) ℂ) W), ← map_add]
        congr 1
        ext i j; by_cases hij : i = j <;> simp [hij]
      conv_lhs => rw [h1T, ← map_mul]
      conv_rhs => rw [hT.1.spectral_theorem]
      congr 1
      rw [Matrix.diagonal_mul_diagonal]
      congr 1; ext i
      have hi : 0 ≤ hT.1.eigenvalues i := hT.eigenvalues_nonneg i
      have hne : (1 + hT.1.eigenvalues i : ℝ) ≠ 0 := by linarith
      simp only [Function.comp_def, fProp44]
      exact_mod_cast mul_div_cancel₀ (hT.1.eigenvalues i) hne
    have hsolve := congrArg (Tinv * ·) hmul
    rw [← Matrix.mul_assoc, hinv, Matrix.one_mul, hF] at hsolve
    exact hsolve
  let invA : Matrix (Fin 2) (Fin 2) ℂ := !![(1 / 2 : ℂ), 0; 0, 1]
  have hinvA : invA * (1 + A) = 1 := by
    ext i j; fin_cases i <;> fin_cases j <;> simp [invA, A, Matrix.mul_apply, Matrix.one_apply] <;> norm_num
  have hfA : cfc fProp44 A = (1 / 2 : ℝ) • A := by
    apply h_cfc_eq hA_psd hinvA
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [invA, A, Matrix.mul_apply, Complex.real_smul] <;> norm_num
  let invB : Matrix (Fin 2) (Fin 2) ℂ := !![(3 / 4 : ℂ), -(1 / 4 : ℂ); -(1 / 4 : ℂ), (3 / 4 : ℂ)]
  have hinvB : invB * (1 + B) = 1 := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [invB, B, Matrix.mul_apply, Matrix.one_apply, Complex.real_smul] <;> norm_num
  have hfB : cfc fProp44 B = (1 / 2 : ℝ) • B := by
    apply h_cfc_eq hB_psd hinvB
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [invB, B, Matrix.mul_apply, Complex.real_smul] <;> norm_num
  let F : Matrix (Fin 2) (Fin 2) ℂ := (1 / 7 : ℝ) • !![4, 1; 1, 2]
  let invAB : Matrix (Fin 2) (Fin 2) ℂ := (1 / 7 : ℝ) • !![3, -1; -1, 5]
  have hinvAB : invAB * (1 + (A + B)) = 1 := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [invAB, A, B, Matrix.mul_apply, Matrix.one_apply, Complex.real_smul] <;> norm_num
  have hfAB : cfc fProp44 (A + B) = F := by
    apply h_cfc_eq hAB_psd hinvAB
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [invAB, F, A, B, Matrix.mul_apply, Complex.real_smul] <;> norm_num
  refine ⟨A, B, hA_psd, hB_psd, fun U V hU hV ⟨h_up, h_l1, h_l2⟩ => ?_⟩
  rw [hfA] at h_up h_l1
  rw [hfB] at h_up h_l2
  rw [hfAB] at h_up h_l1 h_l2
  let Finv : Matrix (Fin 2) (Fin 2) ℂ := !![2, -1; -1, 4]
  have hF_inv : Finv * F = 1 ∧ F * Finv = 1 := by
    constructor <;> ext i j <;> fin_cases i <;> fin_cases j <;>
      simp [Finv, F, Matrix.mul_apply, Complex.real_smul] <;> norm_num
  have hFinv_psd : Finv.PosSemidef := by
    rw [Matrix.posSemidef_iff_dotProduct_mulVec]
    refine ⟨by ext i j; fin_cases i <;> fin_cases j <;> simp [Finv], fun x => ?_⟩
    rw [RCLike.nonneg_iff]
    refine ⟨?_, ?_⟩
    · have hq : RCLike.re (star x ⬝ᵥ Finv *ᵥ x) =
          (2 : ℝ) * ‖x 0 - ((1 / 2 : ℝ) : ℂ) * x 1‖ ^ 2 + (7 / 2 : ℝ) * ‖x 1‖ ^ 2 := by
        simp only [Finv, dotProduct, mulVec, Fin.sum_univ_two, Pi.star_apply, RCLike.star_def,
          Matrix.of_apply, Matrix.cons_val_zero, Matrix.cons_val_one]
        have h1 : Complex.re ((starRingEnd ℂ) (x 0) * (2 * x 0 + -1 * x 1) +
            (starRingEnd ℂ) (x 1) * (-1 * x 0 + 4 * x 1)) =
            2 * ((x 0).re ^ 2 + (x 0).im ^ 2) - 2 * ((x 0).re * (x 1).re + (x 0).im * (x 1).im) +
            4 * ((x 1).re ^ 2 + (x 1).im ^ 2) := by
          simp [Complex.mul_re, Complex.add_re, Complex.conj_re, Complex.conj_im]; ring
        have h2 : 2 * ‖x 0 - ((1 / 2 : ℝ) : ℂ) * x 1‖ ^ 2 + 7 / 2 * ‖x 1‖ ^ 2 =
            2 * ((x 0).re ^ 2 + (x 0).im ^ 2) - 2 * ((x 0).re * (x 1).re + (x 0).im * (x 1).im) +
            4 * ((x 1).re ^ 2 + (x 1).im ^ 2) := by
          simp only [Complex.sq_norm, Complex.normSq_apply, Complex.sub_re,
            Complex.sub_im, Complex.mul_re, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im]
          ring
        simpa [RCLike.re_to_complex] using h1.trans h2.symm
      rw [hq]; positivity
    · have hher : Finv.IsHermitian := by ext i j; fin_cases i <;> fin_cases j <;> simp [Finv]
      exact hher.im_star_dotProduct_mulVec_self x
  let W := CFC.sqrt Finv
  have hW_her : W.IsHermitian := (CFC.sqrt_nonneg Finv).posSemidef.isHermitian
  have hW_sq : W * W = Finv := by
    simpa [W] using CFC.sqrt_mul_sqrt_self Finv hFinv_psd.nonneg
  let X := U * ((1 / 2 : ℝ) • A) * Uᴴ
  let Y := V * ((1 / 2 : ℝ) • B) * Vᴴ
  let R := W * X * W
  let S := W * Y * W
  have hW_conj : W * F * W = 1 := by
    have hL : W * (W * F) = 1 := by rw [← Matrix.mul_assoc, hW_sq, hF_inv.1]
    have hR : (W * F) * W = 1 := mul_eq_one_comm.mp hL
    simpa [Matrix.mul_assoc] using hR
  have hR_le_1 : R ≤ 1 := by
    have h := le_conj_of_le h_l1 W
    rwa [hW_her.eq, hW_conj] at h
  have hS_le_1 : S ≤ 1 := by
    have h := le_conj_of_le h_l2 W
    rwa [hW_her.eq, hW_conj] at h
  have h1_le_RS : 1 ≤ R + S := by
    have h := le_conj_of_le h_up W
    have hadd : W * (X + Y) * W = R + S := by
      simp [R, S, Matrix.mul_add, Matrix.add_mul]
    rwa [hW_her.eq, hW_conj, hadd] at h
  have hX_rank1 : ∃ x : Fin 2 → ℂ, X = Matrix.vecMulVec x (star x) := by
    let u : Fin 2 → ℂ := ![((1 / Real.sqrt 2 : ℝ) : ℂ), 0]
    let x := U *ᵥ u
    refine ⟨x, ?_⟩
    have h2r : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
      rw [← mul_inv, Real.mul_self_sqrt (by norm_num)]; norm_num
    have h2 : (Real.sqrt 2 : ℂ)⁻¹ * (Real.sqrt 2 : ℂ)⁻¹ = 1 / 2 := by
      rw [← Complex.ofReal_inv, ← Complex.ofReal_mul, h2r]; norm_num
    have hA_vec : (1 / 2 : ℝ) • A = Matrix.vecMulVec u (star u) := by
      ext i j; fin_cases i <;> fin_cases j <;>
        simp [A, u, vecMulVec_apply, Complex.real_smul, h2]
    rw [show X = U * ((1 / 2 : ℝ) • A) * Uᴴ from rfl, hA_vec]
    ext i j
    simp only [x, Matrix.mul_apply, Matrix.vecMulVec_apply, Matrix.conjTranspose_apply,
      Matrix.mulVec, dotProduct, Pi.star_apply, RCLike.star_def, map_add, map_mul,
      Fin.sum_univ_two]
    ring
  have hY_rank1 : ∃ y : Fin 2 → ℂ, Y = Matrix.vecMulVec y (star y) := by
    let y := V *ᵥ ![(1 / 2 : ℂ), (1 / 2 : ℂ)]
    refine ⟨y, ?_⟩
    have hB_vec : (1 / 2 : ℝ) • B = Matrix.vecMulVec ![(1 / 2 : ℂ), (1 / 2 : ℂ)]
        (star ![(1 / 2 : ℂ), (1 / 2 : ℂ)]) := by
      ext i j; fin_cases i <;> fin_cases j <;>
        simp [B, vecMulVec_apply, Complex.real_smul] <;> norm_num
    rw [show Y = V * ((1 / 2 : ℝ) • B) * Vᴴ from rfl, hB_vec]
    ext i j
    simp only [y, Matrix.mul_apply, Matrix.vecMulVec_apply, Matrix.conjTranspose_apply,
      Matrix.mulVec, dotProduct, Pi.star_apply, RCLike.star_def, map_add, map_mul,
      Fin.sum_univ_two]
    ring
  have h_rank1_trace : ∀ {M : Matrix (Fin 2) (Fin 2) ℂ} (v : Fin 2 → ℂ),
      M = Matrix.vecMulVec v (star v) → M ≤ 1 → RCLike.re M.trace ≤ 1 := by
    intro M v hMv hM1
    have hM_her : M.IsHermitian := by
      rw [hMv]; exact (posSemidef_vecMulVec_self_star v).isHermitian
    have hq := (le_iff_re_dotProduct_le hM_her Matrix.isHermitian_one).mp hM1 v
    have hquad_M : RCLike.re (star v ⬝ᵥ M *ᵥ v) = (RCLike.re (star v ⬝ᵥ v)) ^ 2 := by
      have hdot : star v ⬝ᵥ M *ᵥ v = (star v ⬝ᵥ v) * (star v ⬝ᵥ v) := by
        rw [hMv]
        simp [vecMulVec_apply, dotProduct, mulVec, Fin.sum_univ_two]
        ring
      have him : Complex.im (star v ⬝ᵥ v) = 0 := by
        simp [dotProduct, Fin.sum_univ_two, Complex.conj_mul', ← Complex.ofReal_pow]
      change Complex.re _ = Complex.re _ ^ 2
      rw [hdot, Complex.mul_re, him, mul_zero, sub_zero, ← sq]
    have htr : RCLike.re M.trace = RCLike.re (star v ⬝ᵥ v) := by
      rw [hMv]
      simp [Matrix.trace, vecMulVec_apply, dotProduct, Fin.sum_univ_two, mul_comm]
    have h_one : RCLike.re (star v ⬝ᵥ (1 : Matrix (Fin 2) (Fin 2) ℂ) *ᵥ v) =
        RCLike.re (star v ⬝ᵥ v) := by simp
    rw [hquad_M, h_one] at hq
    rw [htr]
    nlinarith
  obtain ⟨x, hx⟩ := hX_rank1
  obtain ⟨y, hy⟩ := hY_rank1
  have hW_sym : ∀ a b : Fin 2, (starRingEnd ℂ) (W a b) = W b a := fun a b => by
    simpa [RCLike.star_def] using congrFun (congrFun hW_her.eq b) a
  have hR_vec : R = Matrix.vecMulVec (W *ᵥ x) (star (W *ᵥ x)) := by
    rw [show R = W * X * W from rfl, hx]
    ext i j
    simp only [Matrix.mul_apply, Matrix.vecMulVec_apply, Matrix.mulVec, dotProduct,
      Pi.star_apply, RCLike.star_def, map_add, map_mul, Fin.sum_univ_two]
    have h0 : (starRingEnd ℂ) (W j 0) = W 0 j := hW_sym j 0
    have h1 : (starRingEnd ℂ) (W j 1) = W 1 j := hW_sym j 1
    rw [h0, h1]
    ring
  have hS_vec : S = Matrix.vecMulVec (W *ᵥ y) (star (W *ᵥ y)) := by
    rw [show S = W * Y * W from rfl, hy]
    ext i j
    simp only [Matrix.mul_apply, Matrix.vecMulVec_apply, Matrix.mulVec, dotProduct,
      Pi.star_apply, RCLike.star_def, map_add, map_mul, Fin.sum_univ_two]
    have h0 : (starRingEnd ℂ) (W j 0) = W 0 j := hW_sym j 0
    have h1 : (starRingEnd ℂ) (W j 1) = W 1 j := hW_sym j 1
    rw [h0, h1]
    ring
  have htrR : RCLike.re R.trace ≤ 1 := h_rank1_trace (W *ᵥ x) hR_vec hR_le_1
  have htrS : RCLike.re S.trace ≤ 1 := h_rank1_trace (W *ᵥ y) hS_vec hS_le_1
  have hRS_1_psd : (R + S - 1).PosSemidef := (sub_nonneg.mpr h1_le_RS).posSemidef
  have htr_1_le : (2 : ℝ) ≤ RCLike.re (R + S).trace := by
    have hnn := (RCLike.nonneg_iff.mp hRS_1_psd.trace_nonneg).1
    have htr1 : RCLike.re (1 : Matrix (Fin 2) (Fin 2) ℂ).trace = 2 := by
      simp [Matrix.trace, Matrix.one_apply]
    simp only [Matrix.trace_sub, map_sub, htr1, sub_nonneg] at hnn
    exact hnn
  have htr_RS_eq_2 : RCLike.re (R + S - 1).trace = 0 := by
    have htr1 : RCLike.re (1 : Matrix (Fin 2) (Fin 2) ℂ).trace = 2 := by
      simp [Matrix.trace, Matrix.one_apply]
    simp only [Matrix.trace_sub, Matrix.trace_add, map_sub, map_add, htr1] at htr_1_le ⊢
    linarith
  have him_RS : Complex.im (R + S - 1).trace = 0 :=
    (RCLike.nonneg_iff.mp hRS_1_psd.trace_nonneg).2
  have htr_zero : (R + S - 1).trace = 0 := Complex.ext htr_RS_eq_2 him_RS
  have hRS_eq_1 : R + S = 1 :=
    sub_eq_zero.mp (hRS_1_psd.trace_eq_zero_iff.mp htr_zero)
  have hXY_eq_F : X + Y = F := by
    have hmul : (F * W) * (R + S) * (W * F) = (F * W) * 1 * (W * F) := by rw [hRS_eq_1]
    have hFW_W : (F * W) * W = 1 := by rw [Matrix.mul_assoc, hW_sq, hF_inv.2]
    have hW_WF : W * (W * F) = 1 := by rw [← Matrix.mul_assoc, hW_sq, hF_inv.1]
    have h_lhs : (F * W) * (R + S) * (W * F) = X + Y := by
      calc
        (F * W) * (R + S) * (W * F) = (F * W) * (W * (X + Y) * W) * (W * F) := by
            simp [R, S, Matrix.mul_add, Matrix.add_mul]
        _ = ((F * W) * W) * (X + Y) * (W * (W * F)) := by simp [Matrix.mul_assoc]
        _ = 1 * (X + Y) * 1 := by rw [hFW_W, hW_WF]
        _ = X + Y := by simp
    have h_rhs : (F * W) * (1 : Matrix (Fin 2) (Fin 2) ℂ) * (W * F) = F := by
      calc
        (F * W) * 1 * (W * F) = F * (W * (W * F)) := by simp [Matrix.mul_assoc]
        _ = F * 1 := by rw [hW_WF]
        _ = F := Matrix.mul_one F
    rw [h_lhs, h_rhs] at hmul
    exact hmul
  have htr_contra := congrArg Matrix.trace hXY_eq_F
  have htrX : X.trace = (1 / 2 : ℂ) := by
    have hU1 : Uᴴ * U = 1 := Matrix.mem_unitaryGroup_iff'.mp hU
    calc
      X.trace = (U * ((1 / 2 : ℝ) • A) * Uᴴ).trace := rfl
      _ = (Uᴴ * (U * ((1 / 2 : ℝ) • A))).trace := Matrix.trace_mul_comm _ _
      _ = ((Uᴴ * U) * ((1 / 2 : ℝ) • A)).trace := by rw [Matrix.mul_assoc]
      _ = ((1 / 2 : ℝ) • A).trace := by rw [hU1, Matrix.one_mul]
      _ = 1 / 2 := by simp [A, Matrix.trace]
  have htrY : Y.trace = (1 / 2 : ℂ) := by
    have hV1 : Vᴴ * V = 1 := Matrix.mem_unitaryGroup_iff'.mp hV
    calc
      Y.trace = (V * ((1 / 2 : ℝ) • B) * Vᴴ).trace := rfl
      _ = (Vᴴ * (V * ((1 / 2 : ℝ) • B))).trace := Matrix.trace_mul_comm _ _
      _ = ((Vᴴ * V) * ((1 / 2 : ℝ) • B)).trace := by rw [Matrix.mul_assoc]
      _ = ((1 / 2 : ℝ) • B).trace := by rw [hV1, Matrix.one_mul]
      _ = 1 / 2 := by simp [B, Matrix.trace]; norm_num
  have htrF : F.trace = (6 / 7 : ℂ) := by
    simp [F, Matrix.trace, RCLike.real_smul_eq_coe_smul]; norm_num
  rw [Matrix.trace_add, htrX, htrY, htrF] at htr_contra
  norm_num at htr_contra

end Section4Prop44

section Section5BlockRadius

open scoped Matrix.Norms.L2Operator

private lemma re_ofReal_mul_star_self (r : ℝ) (z : ℂ) :
    Complex.re ((r : ℂ) * (star z * z)) = r * ‖z‖ ^ 2 := by
  have h : (r : ℂ) * (star z * z) = ((r * ‖z‖ ^ 2 : ℝ) : ℂ) := by
    rw [RCLike.star_def, Complex.conj_mul', ← Complex.ofReal_pow, ← Complex.ofReal_mul]
  rw [h, Complex.ofReal_re]

/-- **Aouichaoui--Lee Theorem 5.1** (answering Bourin--Lee 2022 Question 2.5):
for every `r > 0` and `ε > 0`, there exist `A, B ∈ M₃⁺(ℂ)` and normal `N ∈ M₃(ℂ)` with
`[[A, N], [Nᴴ, B]] ≥ 0`, `σ(N) ⊆ {z : ‖z‖ ≤ r}`, and
`λ₁([[A, N], [Nᴴ, B]]) > λ₁(A + B) + r - ε`. -/
theorem thm_5_1_block_radius_sharp {r ε : ℝ} (hr : 0 < r) (hε : 0 < ε) :
    ∃ A B N : Matrix (Fin 3) (Fin 3) ℂ,
      A.PosSemidef ∧ B.PosSemidef ∧ IsStarNormal N ∧
      (Matrix.fromBlocks A N Nᴴ B).PosSemidef ∧
      (∀ z ∈ spectrum ℂ N, ‖z‖ ≤ r) ∧
      ∃ (hBlk : (Matrix.fromBlocks A N Nᴴ B).IsHermitian) (hSum : (A + B).IsHermitian),
        hSum.eigenvalues₀ ⟨0, by simp⟩ + r - ε < hBlk.eigenvalues₀ ⟨0, by simp⟩ := by
  let T : ℝ := max 3 (2 * r / ε + 1)
  have hT2 : 2 < T := lt_of_lt_of_le (by norm_num) (le_max_left 3 _)
  have hT0 : 0 < T := by linarith
  have hT_eps : 2 * r / ε < T := lt_of_lt_of_le (by linarith) (le_max_right 3 _)
  let U : Matrix (Fin 3) (Fin 3) ℂ := !![0, 1, 0; 0, 0, 1; 1, 0, 0]
  have hU_mem : U ∈ Matrix.unitaryGroup (Fin 3) ℂ := by
    rw [Matrix.mem_unitaryGroup_iff]
    ext i j; fin_cases i <;> fin_cases j <;> simp [U, Matrix.mul_apply, Fin.sum_univ_three]
  have hU_mem' : Uᴴ * U = 1 := Matrix.mem_unitaryGroup_iff'.mp hU_mem
  have hU_norm : ‖U‖ ≤ 1 := by
    have hsq : ‖U‖ * ‖U‖ = ‖(1 : Matrix (Fin 3) (Fin 3) ℂ)‖ := by
      have h := Matrix.l2_opNorm_conjTranspose_mul_self U
      simpa [hU_mem'] using h.symm
    rw [norm_one] at hsq
    nlinarith [norm_nonneg U]
  let A_T : Matrix (Fin 3) (Fin 3) ℂ := diagonal (fun i => ((![T, 2 / T, T / 2] i : ℝ) : ℂ))
  let B_T : Matrix (Fin 3) (Fin 3) ℂ := diagonal (fun i => ((![2 / T, T, T / 2] i : ℝ) : ℂ))
  let A := r • A_T
  let B := r • B_T
  let N := r • U
  have hA_psd : A.PosSemidef := by
    rw [← Matrix.nonneg_iff_posSemidef]
    refine smul_nonneg hr.le ?_
    rw [Matrix.nonneg_iff_posSemidef, posSemidef_diagonal_iff]
    intro i; fin_cases i <;> simp [Complex.nonneg_iff] <;> positivity
  have hB_psd : B.PosSemidef := by
    rw [← Matrix.nonneg_iff_posSemidef]
    refine smul_nonneg hr.le ?_
    rw [Matrix.nonneg_iff_posSemidef, posSemidef_diagonal_iff]
    intro i; fin_cases i <;> simp [Complex.nonneg_iff] <;> positivity
  have hN_normal : IsStarNormal N := by
    refine ⟨?_⟩
    have hU1 : Uᴴ * U = 1 := hU_mem'
    have hU2 : U * Uᴴ = 1 := by
      simpa [star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hU_mem
    change Nᴴ * N = N * Nᴴ
    simp only [N, RCLike.real_smul_eq_coe_smul (K := ℂ), Matrix.conjTranspose_smul,
      RCLike.star_def, Complex.conj_ofReal, Algebra.smul_mul_assoc, Algebra.mul_smul_comm,
      smul_smul, hU1, hU2]
    rw [mul_comm]
  have hN_spec : ∀ z ∈ spectrum ℂ N, ‖z‖ ≤ r := by
    intro z hz
    have hz_le : ‖z‖ ≤ ‖N‖ := spectrum.norm_le_norm_of_mem hz
    have hN_norm : ‖N‖ ≤ r := by
      calc
        ‖N‖ = ‖(r : ℂ) • U‖ := by
          rw [show N = (r : ℂ) • U from RCLike.real_smul_eq_coe_smul (K := ℂ) r U]
        _ ≤ ‖(r : ℂ)‖ * ‖U‖ := norm_smul_le _ _
        _ = r * ‖U‖ := by simp [Complex.norm_real, Real.norm_of_nonneg hr.le]
        _ ≤ r * 1 := mul_le_mul_of_nonneg_left hU_norm hr.le
        _ = r := mul_one r
    exact hz_le.trans hN_norm
  have hBlk_her : (Matrix.fromBlocks A N Nᴴ B).IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.fromBlocks_conjTranspose, hA_psd.isHermitian.eq,
      hB_psd.isHermitian.eq, Matrix.conjTranspose_conjTranspose]
  have hBlk_psd : (Matrix.fromBlocks A N Nᴴ B).PosSemidef := by
    rw [posSemidef_iff_re_dotProduct_nonneg hBlk_her]
    intro z
    let x := fun i => z (Sum.inl i)
    let y := fun i => z (Sum.inr i)
    have hform : RCLike.re (star z ⬝ᵥ Matrix.fromBlocks A N Nᴴ B *ᵥ z) =
        r * (T * ‖x 0‖ ^ 2 + 2 * Complex.re (star (x 0) * y 1) + T * ‖y 1‖ ^ 2 +
             (2 / T) * ‖x 1‖ ^ 2 + 2 * Complex.re (star (x 1) * y 2) + (T / 2) * ‖y 2‖ ^ 2 +
             (T / 2) * ‖x 2‖ ^ 2 + 2 * Complex.re (star (x 2) * y 0) + (2 / T) * ‖y 0‖ ^ 2) := by
      have hdot : star z ⬝ᵥ Matrix.fromBlocks A N Nᴴ B *ᵥ z =
          (r : ℂ) * (star x ⬝ᵥ A_T *ᵥ x + star y ⬝ᵥ B_T *ᵥ y +
            star x ⬝ᵥ U *ᵥ y + star y ⬝ᵥ Uᴴ *ᵥ x) := by
        simp only [dotProduct, mulVec, Fintype.sum_sum_type, fromBlocks, Matrix.of_apply,
          Sum.elim_inl, Sum.elim_inr, A, B, N, Matrix.smul_apply, Matrix.conjTranspose_smul,
          star_trivial, Complex.real_smul, Fin.sum_univ_three, x, y, Pi.star_apply]
        ring
      rw [hdot, rclike_re_ofReal_mul]
      congr 1
      have hU_x_y : star x ⬝ᵥ U *ᵥ y = star (x 0) * y 1 + star (x 1) * y 2 + star (x 2) * y 0 := by
        simp [dotProduct, mulVec, U, Fin.sum_univ_three]
      have hUh_y_x : star y ⬝ᵥ Uᴴ *ᵥ x = star (star (x 0) * y 1 + star (x 1) * y 2 + star (x 2) * y 0) := by
        simp [dotProduct, mulVec, U, Matrix.conjTranspose_apply, Fin.sum_univ_three]; ring
      have hAT : Complex.re (star x ⬝ᵥ A_T *ᵥ x) =
          T * ‖x 0‖ ^ 2 + (2 / T) * ‖x 1‖ ^ 2 + (T / 2) * ‖x 2‖ ^ 2 := by
        have hsum_eq : star x ⬝ᵥ A_T *ᵥ x =
            (T : ℂ) * (star (x 0) * x 0) + ((2 / T : ℝ) : ℂ) * (star (x 1) * x 1) +
            ((T / 2 : ℝ) : ℂ) * (star (x 2) * x 2) := by
          simp [A_T, dotProduct, mulVec, diagonal_apply, Fin.sum_univ_three]
          ring
        rw [hsum_eq, Complex.add_re, Complex.add_re,
          re_ofReal_mul_star_self, re_ofReal_mul_star_self, re_ofReal_mul_star_self]
      have hBT : Complex.re (star y ⬝ᵥ B_T *ᵥ y) =
          (2 / T) * ‖y 0‖ ^ 2 + T * ‖y 1‖ ^ 2 + (T / 2) * ‖y 2‖ ^ 2 := by
        have hsum_eq : star y ⬝ᵥ B_T *ᵥ y =
            ((2 / T : ℝ) : ℂ) * (star (y 0) * y 0) + (T : ℂ) * (star (y 1) * y 1) +
            ((T / 2 : ℝ) : ℂ) * (star (y 2) * y 2) := by
          simp [B_T, dotProduct, mulVec, diagonal_apply, Fin.sum_univ_three]
          ring
        rw [hsum_eq, Complex.add_re, Complex.add_re,
          re_ofReal_mul_star_self, re_ofReal_mul_star_self, re_ofReal_mul_star_self]
      have hcross : Complex.re (star x ⬝ᵥ U *ᵥ y + star y ⬝ᵥ Uᴴ *ᵥ x) =
          2 * Complex.re (star (x 0) * y 1) + 2 * Complex.re (star (x 1) * y 2) +
          2 * Complex.re (star (x 2) * y 0) := by
        rw [hU_x_y, hUh_y_x, Complex.add_re, RCLike.star_def, Complex.conj_re]
        simp only [Complex.add_re]; ring
      have hsum : Complex.re (star x ⬝ᵥ A_T *ᵥ x + star y ⬝ᵥ B_T *ᵥ y +
          (star x ⬝ᵥ U *ᵥ y + star y ⬝ᵥ Uᴴ *ᵥ x)) =
          Complex.re (star x ⬝ᵥ A_T *ᵥ x) + Complex.re (star y ⬝ᵥ B_T *ᵥ y) +
          Complex.re (star x ⬝ᵥ U *ᵥ y + star y ⬝ᵥ Uᴴ *ᵥ x) := by simp
      change Complex.re (star x ⬝ᵥ A_T *ᵥ x + star y ⬝ᵥ B_T *ᵥ y + star x ⬝ᵥ U *ᵥ y + star y ⬝ᵥ Uᴴ *ᵥ x) = _
      rw [show star x ⬝ᵥ A_T *ᵥ x + star y ⬝ᵥ B_T *ᵥ y + star x ⬝ᵥ U *ᵥ y + star y ⬝ᵥ Uᴴ *ᵥ x =
          star x ⬝ᵥ A_T *ᵥ x + star y ⬝ᵥ B_T *ᵥ y + (star x ⬝ᵥ U *ᵥ y + star y ⬝ᵥ Uᴴ *ᵥ x) by ring,
        hsum, hAT, hBT, hcross]
      ring
    rw [hform]
    refine mul_nonneg hr.le ?_
    have hb1 : 0 ≤ T * ‖x 0‖ ^ 2 + 2 * Complex.re (star (x 0) * y 1) + T * ‖y 1‖ ^ 2 := by
      have hcs : - (‖x 0‖ * ‖y 1‖) ≤ Complex.re (star (x 0) * y 1) := by
        have h := Complex.abs_re_le_norm (star (x 0) * y 1)
        rw [norm_mul, norm_star] at h
        linarith [neg_le_abs (Complex.re (star (x 0) * y 1))]
      nlinarith [sq_nonneg (‖x 0‖ - ‖y 1‖), sq_nonneg ‖x 0‖, sq_nonneg ‖y 1‖]
    have hb2 : 0 ≤ (2 / T) * ‖x 1‖ ^ 2 + 2 * Complex.re (star (x 1) * y 2) + (T / 2) * ‖y 2‖ ^ 2 := by
      have hcs : - (‖x 1‖ * ‖y 2‖) ≤ Complex.re (star (x 1) * y 2) := by
        have h := Complex.abs_re_le_norm (star (x 1) * y 2)
        rw [norm_mul, norm_star] at h
        linarith [neg_le_abs (Complex.re (star (x 1) * y 2))]
      have h1 : Real.sqrt (2 / T) ^ 2 = 2 / T := Real.sq_sqrt (by positivity)
      have h2 : Real.sqrt (T / 2) ^ 2 = T / 2 := Real.sq_sqrt (by positivity)
      have h12 : Real.sqrt (2 / T) * Real.sqrt (T / 2) = 1 := by
        rw [← Real.sqrt_mul (by positivity)]
        have : (2 / T) * (T / 2) = 1 := by field_simp [hT0.ne']
        rw [this, Real.sqrt_one]
      have hsq2 : 0 ≤ (2 / T) * ‖x 1‖ ^ 2 - 2 * (‖x 1‖ * ‖y 2‖) + (T / 2) * ‖y 2‖ ^ 2 := by
        calc
          0 ≤ (Real.sqrt (2 / T) * ‖x 1‖ - Real.sqrt (T / 2) * ‖y 2‖) ^ 2 := sq_nonneg _
          _ = Real.sqrt (2 / T) ^ 2 * ‖x 1‖ ^ 2 -
              2 * (Real.sqrt (2 / T) * Real.sqrt (T / 2)) * (‖x 1‖ * ‖y 2‖) +
              Real.sqrt (T / 2) ^ 2 * ‖y 2‖ ^ 2 := by ring
          _ = (2 / T) * ‖x 1‖ ^ 2 - 2 * (‖x 1‖ * ‖y 2‖) + (T / 2) * ‖y 2‖ ^ 2 := by
              rw [h1, h2, h12]; ring
      linarith
    have hb3 : 0 ≤ (T / 2) * ‖x 2‖ ^ 2 + 2 * Complex.re (star (x 2) * y 0) + (2 / T) * ‖y 0‖ ^ 2 := by
      have hcs : - (‖x 2‖ * ‖y 0‖) ≤ Complex.re (star (x 2) * y 0) := by
        have h := Complex.abs_re_le_norm (star (x 2) * y 0)
        rw [norm_mul, norm_star] at h
        linarith [neg_le_abs (Complex.re (star (x 2) * y 0))]
      have h1 : Real.sqrt (T / 2) ^ 2 = T / 2 := Real.sq_sqrt (by positivity)
      have h2 : Real.sqrt (2 / T) ^ 2 = 2 / T := Real.sq_sqrt (by positivity)
      have h12 : Real.sqrt (T / 2) * Real.sqrt (2 / T) = 1 := by
        rw [← Real.sqrt_mul (by positivity)]
        have : (T / 2) * (2 / T) = 1 := by field_simp [hT0.ne']
        rw [this, Real.sqrt_one]
      have hsq3 : 0 ≤ (T / 2) * ‖x 2‖ ^ 2 - 2 * (‖x 2‖ * ‖y 0‖) + (2 / T) * ‖y 0‖ ^ 2 := by
        calc
          0 ≤ (Real.sqrt (T / 2) * ‖x 2‖ - Real.sqrt (2 / T) * ‖y 0‖) ^ 2 := sq_nonneg _
          _ = Real.sqrt (T / 2) ^ 2 * ‖x 2‖ ^ 2 -
              2 * (Real.sqrt (T / 2) * Real.sqrt (2 / T)) * (‖x 2‖ * ‖y 0‖) +
              Real.sqrt (2 / T) ^ 2 * ‖y 0‖ ^ 2 := by ring
          _ = (T / 2) * ‖x 2‖ ^ 2 - 2 * (‖x 2‖ * ‖y 0‖) + (2 / T) * ‖y 0‖ ^ 2 := by
              rw [h1, h2, h12]; ring
      linarith
    linarith
  have hSum_her : (A + B).IsHermitian := hA_psd.isHermitian.add hB_psd.isHermitian
  refine ⟨A, B, N, hA_psd, hB_psd, hN_normal, hBlk_psd, hN_spec, hBlk_her, hSum_her, ?_⟩
  let v : Fin 3 ⊕ Fin 3 → ℂ := Sum.elim ![(1 / Real.sqrt 2 : ℝ), 0, 0] ![0, (1 / Real.sqrt 2 : ℝ), 0]
  have h2r : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
    rw [← mul_inv, Real.mul_self_sqrt (by norm_num)]; norm_num
  have hv_unit : RCLike.re (star v ⬝ᵥ v) = 1 := by
    have hdot : star v ⬝ᵥ v = (((Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ +
        (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ : ℝ) : ℂ) := by
      simp only [v, dotProduct, Fintype.sum_sum_type, Sum.elim_inl, Sum.elim_inr, Pi.star_apply,
        RCLike.star_def, Fin.sum_univ_three, Matrix.cons_val_zero, Matrix.cons_val_one,
        Matrix.cons_val, Complex.conj_ofReal]
      push_cast; simp [one_div]
    rw [hdot, rclike_re_ofReal, h2r]; norm_num
  have hBlk_lower : r * (T + 1) ≤ hBlk_her.eigenvalues₀ ⟨0, by simp⟩ := by
    have hray := re_dotProduct_le_eigenvalues₀_zero_of_unit hBlk_her hv_unit
    have hval : RCLike.re (star v ⬝ᵥ Matrix.fromBlocks A N Nᴴ B *ᵥ v) = r * (T + 1) := by
      have hdot : star v ⬝ᵥ Matrix.fromBlocks A N Nᴴ B *ᵥ v = ((r * (T + 1) : ℝ) : ℂ) := by
        simp only [v, dotProduct, mulVec, Fintype.sum_sum_type, fromBlocks, Sum.elim_inl,
          Sum.elim_inr, Pi.star_apply, RCLike.star_def, Fin.sum_univ_three, A, B, N, A_T, B_T, U,
          Matrix.smul_apply, Matrix.diagonal_apply, Matrix.of_apply, Matrix.conjTranspose_smul,
          star_trivial, Complex.real_smul, Matrix.conjTranspose_apply, Complex.conj_ofReal,
          Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val, zero_mul, mul_zero,
          add_zero, zero_add, mul_one]
        have h2c : (Real.sqrt 2 : ℂ)⁻¹ * (Real.sqrt 2 : ℂ)⁻¹ = 1 / 2 := by
          rw [← Complex.ofReal_inv, ← Complex.ofReal_mul, h2r]; norm_num
        simp only [map_zero, mul_zero, zero_mul, add_zero, zero_add, map_one, one_mul, one_div]
        push_cast
        ring_nf
        rw [show (Real.sqrt 2 : ℂ)⁻¹ ^ 2 = 1 / 2 by rw [sq, h2c]]
        ring
      rw [hdot, rclike_re_ofReal]
    linarith
  have hSum_upper : hSum_her.eigenvalues₀ ⟨0, by simp⟩ ≤ r * (T + 2 / T) := by
    have h_le : A + B ≤ (r * (T + 2 / T)) • (1 : Matrix (Fin 3) (Fin 3) ℂ) := by
      rw [Matrix.le_iff, Matrix.posSemidef_iff_dotProduct_mulVec]
      refine ⟨(by
        rw [Matrix.IsHermitian, Matrix.conjTranspose_sub, Matrix.conjTranspose_smul,
          Matrix.conjTranspose_one, hSum_her.eq, star_trivial]),
        fun w => ?_⟩
      have hAB_diag : A + B = diagonal (fun i => ((r * ![T + 2 / T, T + 2 / T, T] i : ℝ) : ℂ)) := by
        ext i j; fin_cases i <;> fin_cases j <;>
          simp [A, B, A_T, B_T, Complex.real_smul] <;>
          (push_cast; ring)
      rw [hAB_diag, RCLike.nonneg_iff]
      refine ⟨?_, ?_⟩
      · have hre : RCLike.re (star w ⬝ᵥ
            ((r * (T + 2 / T)) • (1 : Matrix (Fin 3) (Fin 3) ℂ) -
              diagonal (fun i => ((r * ![T + 2 / T, T + 2 / T, T] i : ℝ) : ℂ))) *ᵥ w) =
            (r * (2 / T)) * ‖w 2‖ ^ 2 := by
          have hsub : star w ⬝ᵥ
              ((r * (T + 2 / T)) • (1 : Matrix (Fin 3) (Fin 3) ℂ) -
                diagonal (fun i => ((r * ![T + 2 / T, T + 2 / T, T] i : ℝ) : ℂ))) *ᵥ w =
              ((r * (2 / T) : ℝ) : ℂ) * (star (w 2) * w 2) := by
            simp [dotProduct, mulVec, diagonal_apply, Fin.sum_univ_three, Complex.real_smul]
            push_cast
            ring
          change Complex.re _ = _
          rw [hsub, re_ofReal_mul_star_self]
        rw [hre]; positivity
      · have hher : ((r * (T + 2 / T)) • (1 : Matrix (Fin 3) (Fin 3) ℂ) - (A + B)).IsHermitian := by
          rw [Matrix.IsHermitian, Matrix.conjTranspose_sub, Matrix.conjTranspose_smul,
            Matrix.conjTranspose_one, hSum_her.eq, star_trivial]
        rw [← hAB_diag]
        exact hher.im_star_dotProduct_mulVec_self w
    exact eigenvalues₀_le_of_le_smul_one hSum_her h_le ⟨0, by simp⟩
  have hgap : r - ε < r * (1 - 2 / T) := by
    have h2rT : r * (2 / T) < ε := by
      rw [← mul_div_assoc, div_lt_iff₀ hT0]
      have h := hT_eps
      rw [div_lt_iff₀ hε] at h
      linarith
    linarith [show r * (1 - 2 / T) = r - r * (2 / T) by ring]
  nlinarith

end Section5BlockRadius

end MatrixAnalysis
