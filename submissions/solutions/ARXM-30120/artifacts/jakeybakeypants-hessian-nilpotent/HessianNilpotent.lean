import Mathlib.Algebra.MvPolynomial.PDeriv
import Mathlib.Algebra.MvPolynomial.Nilpotent
import Mathlib.Algebra.Polynomial.Roots
import Mathlib.RingTheory.MvPowerSeries.Derivative
import Mathlib.RingTheory.MvPowerSeries.Substitution
import Mathlib.RingTheory.MvPowerSeries.NoZeroDivisors
import Mathlib.LinearAlgebra.Matrix.Charpoly.Coeff
import Mathlib.Data.Complex.Basic
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Ring

/-!
# Hessian Nilpotent Polynomials and Open Problems for ARXM-30120

Formalization resolving Open Problem 4.8(a) (`\label{slf-prob}`) and
Open Problem 5.2 (`\label{pVC-prob}`) of Wenhua Zhao,
*Some Properties of and Open Problems on Hessian Nilpotent Polynomials*
(arXiv:0704.1689v2, *Ann. Polon. Math.* 93 (2008), 135--162).

## Main Results

1. **Open Problem 4.8(a) — Polynomial Case (`polynomial_selfInverting_isHN`):**
   Every self-inverting polynomial `P : MvPolynomial (Fin n) R` over a commutative
   integral domain `R` of characteristic zero is Hessian nilpotent (`(polyHessian P) ^ n = 0`).
   Note: this also follows from Proposition 1.1 of de Bondt (2006) cited in arXiv:0704.1689v2;
   we provide a self-contained algebraic proof.

2. **Open Problem 4.8(a) — Formal Power Series Counterexample (`powerSeries_selfInverting_not_isHN`):**
   For `n = 3` over `ℂ`, the formal power series
     `ce48 = (X₀ - i X₁ + X₂² (1 + X₀ + i X₁)⁻¹)³`
   has order `≥ 3` (hence zero Hessian at the origin), satisfies both the gradient
   isotropy equation `∑ i, (∂ᵢ P)² = 0` and exact compositional self-inversion
   `F(G(z)) = z`, `G(F(z)) = z` for `F(z) = z - ∇P(z)`, `G(z) = z + ∇P(z)`,
   yet has nonzero trace `Tr(Hes ce48) = 6 u² (1 + X₀ + i X₁)⁻¹ ≠ 0`,
   so `Hes(ce48)` is NOT nilpotent.

3. **Open Problem 5.2 — HN Formal Power Series Vanishing Counterexample (`powerSeries_hn_vanishing_counterexample`):**
   For `n = 4` over `ℂ`, the formal power series
     `ce52 = X₂ (X₀ + i X₁)² + (X₂ + i X₃)³ (1 - (X₂ + i X₃))⁻¹`
   is NOT a polynomial, has order `≥ 3`, is Hessian nilpotent (`(fpsHessian ce52) ^ 4 = 0`
   and `∀ m ≥ 1, Δ^m(ce52^m) = 0`), yet violates the Vanishing Conjecture for every
   `m : ℕ`: `Δ^m(ce52^(m+1)) ≠ 0` (with exact closed form for `m ≥ 2`).
-/

noncomputable section

open scoped Matrix

namespace HessianNilpotent

/-! ### Part 1: Self-Inverting Polynomials are Hessian Nilpotent -/

section PolynomialCase

open MvPolynomial

/-- Gradient vector of a multivariate polynomial. -/
def polyGrad {R : Type*} [CommRing R] {n : ℕ} (P : MvPolynomial (Fin n) R) :
    Fin n → MvPolynomial (Fin n) R :=
  fun i => pderiv i P

/-- Hessian matrix `(∂ᵢ ∂ⱼ P)` of a multivariate polynomial. -/
def polyHessian {R : Type*} [CommRing R] {n : ℕ} (P : MvPolynomial (Fin n) R) :
    Matrix (Fin n) (Fin n) (MvPolynomial (Fin n) R) :=
  fun i j => pderiv i (pderiv j P)

/-- A polynomial `P` is Hessian nilpotent (HN) if its Hessian matrix is nilpotent. -/
def PolyIsHN {R : Type*} [CommRing R] {n : ℕ} (P : MvPolynomial (Fin n) R) : Prop :=
  IsNilpotent (polyHessian P)

/-- Self-inversion condition for `P`: the map `G(z) = z + ∇P(z)` leaves `∇P` invariant
(equivalently `F(G(z)) = z` for `F(z) = z - ∇P(z)`). -/
def PolyIsSelfInverting {R : Type*} [CommRing R] {n : ℕ} (P : MvPolynomial (Fin n) R) : Prop :=
  ∀ i : Fin n, aeval (fun j => X j + pderiv j P) (pderiv i P) = pderiv i P

/-- Mutual inverse condition `F(G(z)) = z` implies `PolyIsSelfInverting P`. -/
theorem polyIsSelfInverting_of_right_inv {R : Type*} [CommRing R] {n : ℕ}
    (P : MvPolynomial (Fin n) R)
    (hFG : ∀ i : Fin n, aeval (fun j => X j + pderiv j P) (X i - pderiv i P) = X i) :
    PolyIsSelfInverting P := by
  intro i
  have h := hFG i
  rw [map_sub, aeval_X] at h
  calc
    aeval (fun j => X j + pderiv j P) (pderiv i P)
        = (X i + pderiv i P) - (X i + pderiv i P - aeval (fun j => X j + pderiv j P) (pderiv i P)) := by
          ring
    _ = (X i + pderiv i P) - X i := by rw [h]
    _ = pderiv i P := by ring

lemma mvpoly_pderiv_comm {R : Type*} [CommRing R] {σ : Type*} (i j : σ)
    (p : MvPolynomial σ R) : pderiv i (pderiv j p) = pderiv j (pderiv i p) := by
  classical
  ext d
  by_cases hij : i = j
  · subst hij; rfl
  · simp only [coeff_pderiv, add_right_comm, Finsupp.add_apply,
      Finsupp.single_eq_of_ne hij, Finsupp.single_eq_of_ne (Ne.symm hij), add_zero]
    ring

lemma mvpoly_pderiv_aeval {R S : Type*} [CommRing R] [CommRing S] [Algebra R S]
    {n : ℕ} {τ : Type*} (g : Fin n → MvPolynomial τ S) (p : MvPolynomial (Fin n) R) (m : τ) :
    pderiv m (aeval g p) =
      ∑ j : Fin n, aeval g (pderiv j p) * pderiv m (g j) := by
  classical
  induction p using MvPolynomial.induction_on with
  | C a =>
    simp
  | add p q hp hq =>
    simp only [map_add, hp, hq, add_mul, Finset.sum_add_distrib]
  | mul_X p k hp =>
    have hsingle : (∑ x : Fin n, aeval g p * (aeval g (pderiv x (X k : MvPolynomial (Fin n) R)) * pderiv m (g x))) =
        aeval g p * pderiv m (g k) := by
      rw [Finset.sum_eq_single k]
      · simp
      · intro x _ hxk
        simp [pderiv_X_of_ne (Ne.symm hxk)]
      · intro hk
        exact absurd (Finset.mem_univ k) hk
    have hLHS : pderiv m (aeval g (p * X k)) =
        (∑ x : Fin n, aeval g (pderiv x p) * (g k * pderiv m (g x))) +
          aeval g p * pderiv m (g k) := by
      rw [map_mul, aeval_X, pderiv_mul, hp, Finset.sum_mul, add_left_inj]
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [mul_assoc, mul_comm (pderiv m (g x)) (g k)]
    have hRHS : (∑ x : Fin n, aeval g (pderiv x (p * X k)) * pderiv m (g x)) =
        (∑ x : Fin n, aeval g (pderiv x p) * (g k * pderiv m (g x))) +
          aeval g p * pderiv m (g k) := by
      have hterm : ∀ x : Fin n,
          aeval g (pderiv x (p * X k)) * pderiv m (g x) =
            aeval g (pderiv x p) * (g k * pderiv m (g x)) +
              aeval g p * (aeval g (pderiv x (X k : MvPolynomial (Fin n) R)) * pderiv m (g x)) := by
        intro x
        rw [pderiv_mul, map_add, map_mul, map_mul, aeval_X, add_mul, mul_assoc, mul_assoc]
      simp_rw [hterm, Finset.sum_add_distrib]
      rw [hsingle]
    rw [hLHS, hRHS]

private lemma poly_orbit_iterate {R : Type*} [CommRing R] {n : ℕ}
    (P : MvPolynomial (Fin n) R) (hSI : PolyIsSelfInverting P) (k : ℕ) :
    ∀ q : MvPolynomial (Fin n) R,
      ((aeval (fun j => X j + pderiv j P))^[k]) q =
        aeval (fun j => X j + C (k : R) * pderiv j P) q := by
  induction k with
  | zero =>
    intro q
    simp [aeval_X_left_apply]
  | succ k ih =>
    intro q
    rw [Function.iterate_succ_apply', ih]
    let Φ : MvPolynomial (Fin n) R →ₐ[R] MvPolynomial (Fin n) R :=
      aeval (fun j => X j + pderiv j P)
    have hcomp : Φ.comp
        (aeval (fun j => X j + C (k : R) * pderiv j P) :
          MvPolynomial (Fin n) R →ₐ[R] MvPolynomial (Fin n) R) =
        aeval (fun j => X j + C ((k + 1 : ℕ) : R) * pderiv j P) := by
      apply MvPolynomial.algHom_ext
      intro j
      rw [AlgHom.coe_comp, Function.comp_apply, aeval_X, map_add, map_mul]
      have hCk : Φ (C (k : R)) = C (k : R) := by
        rw [← MvPolynomial.algebraMap_eq]
        exact Φ.commutes (k : R)
      have hx : Φ (X j) = X j + pderiv j P := by simp [Φ]
      rw [hx, hSI j, hCk, Nat.cast_succ, map_add, map_one, aeval_X]
      ring
    exact AlgHom.congr_fun hcomp q

private lemma charpoly_eq_X_pow_of_charpolyRev_eq_one {S : Type*} [CommRing S] [Nontrivial S]
    {m : ℕ} (M : Matrix (Fin m) (Fin m) S) (hrev : M.charpolyRev = 1) :
    M.charpoly = Polynomial.X ^ m := by
  have hrev' : M.charpoly.reverse = 1 := by
    rw [Matrix.reverse_charpoly, hrev]
  have hdeg : M.charpoly.natDegree = m := by
    simp
  ext k
  by_cases hk : k ≤ m
  · have hcoeff : M.charpoly.coeff k = M.charpoly.reverse.coeff (m - k) := by
      rw [Polynomial.coeff_reverse, hdeg, Polynomial.revAt_le (Nat.sub_le m k)]
      rw [show m - (m - k) = k by omega]
    rw [hcoeff, hrev', Polynomial.coeff_one, Polynomial.coeff_X_pow]
    by_cases hkm : k = m
    · subst hkm; simp
    · have hsub : m - k ≠ 0 := by omega
      simp [hkm, hsub]
  · have hlt : M.charpoly.natDegree < k := by omega
    rw [Polynomial.coeff_eq_zero_of_natDegree_lt hlt, Polynomial.coeff_X_pow,
      if_neg (by omega)]

/-- **Open Problem 4.8(a), Polynomial Case:**
Every self-inverting polynomial `P` in `n` variables over a commutative integral domain
of characteristic `0` is Hessian nilpotent, with `(polyHessian P) ^ n = 0`. -/
theorem polynomial_selfInverting_isHN {R : Type*} [CommRing R] [IsDomain R] [CharZero R]
    {n : ℕ} (P : MvPolynomial (Fin n) R) (hSI : PolyIsSelfInverting P) :
    (polyHessian P) ^ n = 0 ∧ PolyIsHN P := by
  let Gt : Fin n → MvPolynomial (Fin n) (Polynomial R) :=
    fun j => X j + C Polynomial.X * map Polynomial.C (pderiv j P)
  have h_gt_eq : ∀ i : Fin n, aeval Gt (pderiv i P) = map Polynomial.C (pderiv i P) := by
    intro i
    let diff : MvPolynomial (Fin n) (Polynomial R) :=
      aeval Gt (pderiv i P) - map Polynomial.C (pderiv i P)
    suffices h0 : diff = 0 by exact sub_eq_zero.mp h0
    apply MvPolynomial.ext
    intro d
    change coeffAddMonoidHom d diff = coeffAddMonoidHom d 0
    rw [(coeffAddMonoidHom d).map_zero]
    apply Polynomial.eq_zero_of_infinite_isRoot
    have hinf : Set.Infinite (Set.range (Nat.cast : ℕ → R)) :=
      Set.infinite_range_of_injective Nat.cast_injective
    refine hinf.mono ?_
    rintro r ⟨k, rfl⟩
    change Polynomial.eval (k : R) (coeffAddMonoidHom d diff) = 0
    have heval_diff : map (Polynomial.evalRingHom (k : R)) diff = 0 := by
      dsimp [diff]
      rw [map_sub]
      have h1 : map (Polynomial.evalRingHom (k : R)) (aeval Gt (pderiv i P)) =
          aeval (fun j => X j + C (k : R) * pderiv j P) (pderiv i P) := by
        rw [map_aeval]
        have halg : (map (Polynomial.evalRingHom (k : R))).comp
            (algebraMap R (MvPolynomial (Fin n) (Polynomial R))) =
            algebraMap R (MvPolynomial (Fin n) R) := by
          refine RingHom.ext fun x => ?_
          rw [RingHom.comp_apply, IsScalarTower.algebraMap_apply R (Polynomial R)
            (MvPolynomial (Fin n) (Polynomial R)), MvPolynomial.algebraMap_eq, map_C,
            Polynomial.algebraMap_eq, Polynomial.coe_evalRingHom, Polynomial.eval_C,
            ← MvPolynomial.algebraMap_eq]
        rw [halg]
        have hfun : (fun j => map (Polynomial.evalRingHom (k : R)) (Gt j)) =
            (fun j => X j + C (k : R) * pderiv j P) := by
          funext j
          have hc : (Polynomial.evalRingHom (k : R)).comp Polynomial.C = RingHom.id R := by
            ext x; simp
          dsimp [Gt]
          rw [map_add, map_mul, map_X, map_C, map_map, hc, map_id,
            Polynomial.coe_evalRingHom, Polynomial.eval_X]
        change aeval (fun j => map (Polynomial.evalRingHom (k : R)) (Gt j)) (pderiv i P) =
          aeval (fun j => X j + C (k : R) * pderiv j P) (pderiv i P)
        rw [hfun]
      have h2 : map (Polynomial.evalRingHom (k : R)) (map Polynomial.C (pderiv i P)) =
          pderiv i P := by
        rw [map_map]
        have hc : (Polynomial.evalRingHom (k : R)).comp Polynomial.C = RingHom.id R := by
          ext x; simp
        rw [hc, map_id]
      have h3 : aeval (fun j => X j + C (k : R) * pderiv j P) (pderiv i P) = pderiv i P := by
        rw [← poly_orbit_iterate P hSI k]
        clear h1 h2
        induction k with
        | zero => rfl
        | succ k ihk => rw [Function.iterate_succ_apply', ihk, hSI i]
      rw [h1, h2, h3, sub_self]
    have hc_eval := congr_arg (coeffAddMonoidHom d) heval_diff
    rw [(coeffAddMonoidHom d).map_zero] at hc_eval
    dsimp [coeffAddMonoidHom] at hc_eval
    rw [coeff_map] at hc_eval
    exact hc_eval
  let A : Matrix (Fin n) (Fin n) (MvPolynomial (Fin n) (Polynomial R)) :=
    (polyHessian P).map (map Polynomial.C)
  let B : Matrix (Fin n) (Fin n) (MvPolynomial (Fin n) (Polynomial R)) :=
    (polyHessian P).map (aeval Gt)
  let cX : MvPolynomial (Fin n) (Polynomial R) := C Polynomial.X
  have hBA : B * (1 + cX • A) = A := by
    apply Matrix.ext
    intro i m
    have hdiff := congr_arg (pderiv m) (h_gt_eq i)
    rw [mvpoly_pderiv_aeval, pderiv_map] at hdiff
    simp only [Matrix.mul_apply, Matrix.add_apply, Matrix.one_apply, Matrix.smul_apply,
      Matrix.map_apply, smul_eq_mul, A, B, polyHessian]
    rw [mvpoly_pderiv_comm i m P, ← hdiff]
    refine Finset.sum_congr rfl fun j _ => ?_
    have hcomm : pderiv j (pderiv i P) = pderiv i (pderiv j P) := mvpoly_pderiv_comm j i P
    have hcomm2 : pderiv m (pderiv j P) = pderiv j (pderiv m P) := mvpoly_pderiv_comm m j P
    have hpj : pderiv m (Gt j) = (if j = m then 1 else 0) + cX * map Polynomial.C (pderiv j (pderiv m P)) := by
      dsimp [Gt, cX]
      rw [map_add, pderiv_X, pderiv_C_mul, pderiv_map, hcomm2]
      by_cases hjm : j = m
      · subst hjm; simp
      · simp [hjm]
    rw [hcomm, hpj]
  have hinv : (1 - cX • B) * (1 + cX • A) = 1 := by
    calc
      (1 - cX • B) * (1 + cX • A)
          = (1 + cX • A) - cX • (B * (1 + cX • A)) := by
            rw [sub_mul, one_mul, Matrix.smul_mul]
      _ = (1 + cX • A) - cX • A := by rw [hBA]
      _ = 1 := by simp
  have hdet_mul : (1 - cX • B).det * (1 + cX • A).det = 1 := by
    rw [← Matrix.det_mul, hinv, Matrix.det_one]
  have hunit : IsUnit ((1 + cX • A).det) :=
    IsUnit.of_mul_eq_one_right _ hdet_mul
  obtain ⟨p, hp_unit, hp_eq⟩ := isUnit_iff_eq_C_of_isReduced.mp hunit
  obtain ⟨r, _, hr_eq⟩ := Polynomial.isUnit_iff.mp hp_unit
  have hdet_C : (1 + cX • A).det = C (Polynomial.C r) := by
    rw [hp_eq, hr_eq]
  have hr1 : r = 1 := by
    have h0 := congr_arg (map (Polynomial.evalRingHom (0 : R))) hdet_C
    rw [RingHom.map_det] at h0
    change ((1 + cX • A).map (map (Polynomial.evalRingHom (0 : R)))).det =
      (map (Polynomial.evalRingHom (0 : R))) (C (Polynomial.C r)) at h0
    have hcX0 : map (Polynomial.evalRingHom (0 : R)) cX = 0 := by
      simp [cX, Polynomial.coe_evalRingHom]
    have hmat0 : (1 + cX • A).map (map (Polynomial.evalRingHom (0 : R))) = 1 := by
      apply Matrix.ext
      intro i j
      by_cases hij : i = j <;> simp [hij, Matrix.one_apply, hcX0]
    rw [hmat0, Matrix.det_one] at h0
    have h0' : (1 : MvPolynomial (Fin n) R) = C r := by
      simpa [map_C, Polynomial.coe_evalRingHom] using h0
    simpa using congr_arg MvPolynomial.constantCoeff h0'.symm
  have hdet1 : (1 + cX • A).det = 1 := by
    rw [hdet_C, hr1, map_one, map_one]
  let φ : Polynomial R →+* Polynomial (MvPolynomial (Fin n) R) :=
    Polynomial.eval₂RingHom (Polynomial.C.comp MvPolynomial.C) (-Polynomial.X)
  let ψ : MvPolynomial (Fin n) (Polynomial R) →+* Polynomial (MvPolynomial (Fin n) R) :=
    eval₂Hom φ (fun j => Polynomial.C (X j))
  have hψ_mapC : ∀ q : MvPolynomial (Fin n) R, ψ (map Polynomial.C q) = Polynomial.C q := by
    intro q
    induction q using MvPolynomial.induction_on with
    | C a =>
      simp [ψ, φ, map_C]
    | add p q hp hq =>
      simp [map_add, hp, hq]
    | mul_X p j hp =>
      simp [map_mul, map_X, hp, ψ]
  have hψ_CX : ψ cX = -Polynomial.X := by
    simp [ψ, φ, cX]
  have hrev1 : (polyHessian P).charpolyRev = 1 := by
    have hmap := congr_arg ψ hdet1
    rw [RingHom.map_det, map_one] at hmap
    change ((1 + cX • A).map ψ).det = 1 at hmap
    have hmat : (1 + cX • A).map ψ =
        1 - (Polynomial.X : Polynomial (MvPolynomial (Fin n) R)) • (polyHessian P).map Polynomial.C := by
      apply Matrix.ext
      intro i j
      simp only [Matrix.map_apply, Matrix.add_apply, Matrix.sub_apply, Matrix.one_apply,
        Matrix.smul_apply, smul_eq_mul, A, map_add, map_mul, hψ_CX, hψ_mapC]
      by_cases hij : i = j
      · subst hij; simp [sub_eq_add_neg]; ring
      · simp [hij, sub_eq_add_neg]; ring
    rw [hmat] at hmap
    exact hmap
  have hchar : (polyHessian P).charpoly = Polynomial.X ^ n :=
    charpoly_eq_X_pow_of_charpolyRev_eq_one (polyHessian P) hrev1
  have hpow : (polyHessian P) ^ n = 0 := by
    have hca := Matrix.aeval_self_charpoly (polyHessian P)
    rw [hchar, map_pow, Polynomial.aeval_X] at hca
    exact hca
  exact ⟨hpow, ⟨n, hpow⟩⟩

end PolynomialCase

/-! ### Part 2: Counterexample to Open Problem 4.8(a) for Formal Power Series -/

section PowerSeriesSelfInvertingCounterexample

open MvPowerSeries

/-- Hessian matrix `(∂ᵢ ∂ⱼ P)` of a multivariate formal power series over `ℂ`. -/
def fpsHessian {n : ℕ} (P : MvPowerSeries (Fin n) ℂ) :
    Matrix (Fin n) (Fin n) (MvPowerSeries (Fin n) ℂ) :=
  fun i j => pderiv (R := ℂ) i (pderiv (R := ℂ) j P)

/-- Sum of squares of partial derivatives `⟨∇P, ∇P⟩ = ∑ i, (∂ᵢ P)²`. -/
def fpsGradSq {n : ℕ} (P : MvPowerSeries (Fin n) ℂ) : MvPowerSeries (Fin n) ℂ :=
  ∑ i : Fin n, (pderiv (R := ℂ) i P) ^ 2

/-- Formal compositional self-inversion of `F(z) = z - ∇P(z)` and `G(z) = z + ∇P(z)`. -/
def FpsIsSelfInverting {n : ℕ} (P : MvPowerSeries (Fin n) ℂ) : Prop :=
  HasSubst (fun j : Fin n => X j - pderiv (R := ℂ) j P) ∧
  HasSubst (fun j : Fin n => X j + pderiv (R := ℂ) j P) ∧
  (∀ i : Fin n, subst (fun j : Fin n => X j + pderiv (R := ℂ) j P) (X i - pderiv (R := ℂ) i P) = X i) ∧
  (∀ i : Fin n, subst (fun j : Fin n => X j - pderiv (R := ℂ) j P) (X i + pderiv (R := ℂ) i P) = X i)

lemma mvps_pderiv_comm {R : Type*} [CommRing R] {σ : Type*} (i j : σ)
    (f : MvPowerSeries σ R) : pderiv (R := R) i (pderiv (R := R) j f) = pderiv (R := R) j (pderiv (R := R) i f) := by
  classical
  ext d
  by_cases hij : i = j
  · subst hij; rfl
  · simp only [coeff_pderiv, add_right_comm, Finsupp.add_apply,
      Finsupp.single_eq_of_ne hij, Finsupp.single_eq_of_ne (Ne.symm hij), add_zero]
    ring

private lemma mvps_pderiv_C_mul {R : Type*} [CommRing R] {σ : Type*} (i : σ) (c : R)
    (f : MvPowerSeries σ R) : pderiv (R := R) i (C c * f) = C c * pderiv (R := R) i f := by
  rw [← smul_eq_C_mul, Derivation.map_smul, smul_eq_C_mul]

private lemma mvps_pderiv_mul {R : Type*} [CommRing R] {σ : Type*} (i : σ)
    (f g : MvPowerSeries σ R) :
    pderiv (R := R) i (f * g) = f * pderiv (R := R) i g + g * pderiv (R := R) i f := by
  rw [Derivation.leibniz, smul_eq_mul, smul_eq_mul]

private lemma mvps_coeff_X_mul_eq_zero {R : Type*} [CommRing R] {σ : Type*} [DecidableEq σ]
    {d : σ →₀ ℕ} {i : σ} (hd : d i = 0) (f : MvPowerSeries σ R) :
    coeff d (X i * f) = 0 := by
  rw [X_def, coeff_monomial_mul, if_neg]
  intro h
  have := h i
  simp [hd] at this

private lemma mvps_coeff_add_single_X_mul {R : Type*} [CommRing R] {σ : Type*} [DecidableEq σ]
    (d : σ →₀ ℕ) (i : σ) (f : MvPowerSeries σ R) :
    coeff (d + Finsupp.single i 1) (X i * f) = coeff d f := by
  rw [X_def, add_comm d (Finsupp.single i 1), coeff_add_monomial_mul, one_mul]

/-- Auxiliary null-coordinate variables in `ℂ[[z₀, z₁, z₂]]`. -/
def x3 : MvPowerSeries (Fin 3) ℂ := X 0 + C Complex.I * X 1
def y3 : MvPowerSeries (Fin 3) ℂ := X 0 - C Complex.I * X 1
def w3 : MvPowerSeries (Fin 3) ℂ := X 2
def u3 : MvPowerSeries (Fin 3) ℂ := y3 + w3 ^ 2 * (1 + x3)⁻¹

/-- Explicit 3-variable self-inverting formal power series that is NOT Hessian nilpotent. -/
def ce48 : MvPowerSeries (Fin 3) ℂ := u3 ^ 3

private lemma const_x3 : constantCoeff x3 = 0 := by
  simp [x3, constantCoeff_X, constantCoeff_C]

private lemma const_y3 : constantCoeff y3 = 0 := by
  simp [y3, constantCoeff_X, constantCoeff_C]

private lemma const_w3 : constantCoeff w3 = 0 := by
  simp [w3, constantCoeff_X]

private lemma const_one_add_x3 : constantCoeff (1 + x3) ≠ 0 := by
  simp [const_x3, constantCoeff_one]

private lemma const_u3 : constantCoeff u3 = 0 := by
  simp [u3, const_y3, const_w3, map_pow, map_add, map_mul]

private lemma pderiv_x3_0 : pderiv (R := ℂ) 0 x3 = 1 := by
  simp [x3, pderiv_X_self, pderiv_X_of_ne]

private lemma pderiv_x3_1 : pderiv (R := ℂ) 1 x3 = C Complex.I := by
  simp [x3, pderiv_X_self, pderiv_X_of_ne]

private lemma pderiv_x3_2 : pderiv (R := ℂ) 2 x3 = 0 := by
  simp [x3, pderiv_X_of_ne]

private lemma pderiv_y3_0 : pderiv (R := ℂ) 0 y3 = 1 := by
  simp [y3, pderiv_X_self, pderiv_X_of_ne]

private lemma pderiv_y3_1 : pderiv (R := ℂ) 1 y3 = -C Complex.I := by
  simp [y3, pderiv_X_self, pderiv_X_of_ne]

private lemma pderiv_y3_2 : pderiv (R := ℂ) 2 y3 = 0 := by
  simp [y3, pderiv_X_of_ne]

private lemma pderiv_inv1x_0 : pderiv (R := ℂ) 0 (1 + x3)⁻¹ = -(1 + x3)⁻¹ ^ 2 := by
  rw [pderiv_inv', map_add, pderiv_one, zero_add, pderiv_x3_0, mul_one]

private lemma pderiv_inv1x_1 : pderiv (R := ℂ) 1 (1 + x3)⁻¹ = -C Complex.I * (1 + x3)⁻¹ ^ 2 := by
  rw [pderiv_inv', map_add, pderiv_one, zero_add, pderiv_x3_1]
  ring

private lemma pderiv_inv1x_2 : pderiv (R := ℂ) 2 (1 + x3)⁻¹ = 0 := by
  rw [pderiv_inv', map_add, pderiv_one, zero_add, pderiv_x3_2, mul_zero]

private lemma pderiv_u3_0 : pderiv (R := ℂ) 0 u3 = 1 - (w3 * (1 + x3)⁻¹) ^ 2 := by
  dsimp [u3]
  rw [map_add, pderiv_y3_0, mvps_pderiv_mul, pderiv_pow,
    show pderiv (R := ℂ) 0 w3 = 0 by simp [w3, pderiv_X_of_ne], mul_zero, mul_zero,
    add_zero, pderiv_inv1x_0]
  ring

private lemma pderiv_u3_1 : pderiv (R := ℂ) 1 u3 = -C Complex.I * (1 + (w3 * (1 + x3)⁻¹) ^ 2) := by
  dsimp [u3]
  rw [map_add, pderiv_y3_1, mvps_pderiv_mul, pderiv_pow,
    show pderiv (R := ℂ) 1 w3 = 0 by simp [w3, pderiv_X_of_ne], mul_zero, mul_zero,
    add_zero, pderiv_inv1x_1]
  have hI : C Complex.I * C Complex.I = (-1 : MvPowerSeries (Fin 3) ℂ) := by
    rw [← map_mul, Complex.I_mul_I, map_neg, map_one]
  calc
    -C Complex.I + w3 ^ 2 * (-C Complex.I * (1 + x3)⁻¹ ^ 2)
        = -C Complex.I * (1 + (w3 * (1 + x3)⁻¹) ^ 2) := by ring

private lemma pderiv_u3_2 : pderiv (R := ℂ) 2 u3 = 2 * (w3 * (1 + x3)⁻¹) := by
  dsimp [u3]
  rw [map_add, pderiv_y3_2, zero_add, mvps_pderiv_mul, pderiv_inv1x_2, mul_zero, zero_add,
    pderiv_pow, show pderiv (R := ℂ) 2 w3 = 1 by simp [w3, pderiv_X_self]]
  ring

private lemma ce48_subst_aux (s : ℂ) :
    let g : Fin 3 → MvPowerSeries (Fin 3) ℂ := fun j => X j + C s * pderiv (R := ℂ) j ce48
    HasSubst g ∧
      subst g (w3 * (1 + x3)⁻¹) = w3 * (1 + x3)⁻¹ ∧
      subst g u3 = u3 ∧
      ∀ i : Fin 3, subst g (pderiv (R := ℂ) i ce48) = pderiv (R := ℂ) i ce48 := by
  intro g
  have hconst : ∀ j : Fin 3, constantCoeff (g j) = 0 := by
    intro j
    have hpj : constantCoeff (pderiv (R := ℂ) j ce48) = 0 := by
      dsimp [ce48]
      rw [pderiv_pow]
      simp [const_u3]
    simp [g, constantCoeff_X, hpj]
  have hg : HasSubst g := hasSubst_of_constantCoeff_zero hconst
  let R3 : MvPowerSeries (Fin 3) ℂ := w3 * (1 + x3)⁻¹
  let f : MvPowerSeries (Fin 3) ℂ := C s * (3 * u3 ^ 2)
  have hderiv : ∀ j : Fin 3, C s * pderiv (R := ℂ) j ce48 = f * pderiv (R := ℂ) j u3 := by
    intro j
    dsimp [ce48, f]
    rw [pderiv_pow]
    ring
  have hg0 : g 0 = X 0 + f * (1 - R3 ^ 2) := by
    dsimp [g]; rw [hderiv 0, pderiv_u3_0]
  have hg1 : g 1 = X 1 + f * (-C Complex.I * (1 + R3 ^ 2)) := by
    dsimp [g]; rw [hderiv 1, pderiv_u3_1]
  have hg2 : g 2 = X 2 + f * (2 * R3) := by
    dsimp [g]; rw [hderiv 2, pderiv_u3_2]
  have hI2 : C Complex.I * C Complex.I = (-1 : MvPowerSeries (Fin 3) ℂ) := by
    rw [← map_mul, Complex.I_mul_I, map_neg, map_one]
  have hsx : subst g x3 = x3 + 2 * f := by
    dsimp [x3]
    rw [subst_add hg, subst_mul hg, subst_C, subst_X hg, subst_X hg, hg0, hg1]
    calc
      X 0 + f * (1 - R3 ^ 2) + C Complex.I * (X 1 + f * (-C Complex.I * (1 + R3 ^ 2)))
          = X 0 + C Complex.I * X 1 + f * (1 - R3 ^ 2) - (C Complex.I * C Complex.I) * f * (1 + R3 ^ 2) := by ring
      _ = X 0 + C Complex.I * X 1 + f * (1 - R3 ^ 2) - (-1) * f * (1 + R3 ^ 2) := by rw [hI2]
      _ = x3 + 2 * f := by dsimp [x3]; ring
  have hsy : subst g y3 = y3 - 2 * f * R3 ^ 2 := by
    dsimp [y3]
    rw [subst_sub hg, subst_mul hg, subst_C, subst_X hg, subst_X hg, hg0, hg1]
    calc
      X 0 + f * (1 - R3 ^ 2) - C Complex.I * (X 1 + f * (-C Complex.I * (1 + R3 ^ 2)))
          = X 0 - C Complex.I * X 1 + f * (1 - R3 ^ 2) + (C Complex.I * C Complex.I) * f * (1 + R3 ^ 2) := by ring
      _ = X 0 - C Complex.I * X 1 + f * (1 - R3 ^ 2) + (-1) * f * (1 + R3 ^ 2) := by rw [hI2]
      _ = y3 - 2 * f * R3 ^ 2 := by dsimp [y3]; ring
  have hsw : subst g w3 = w3 + 2 * f * R3 := by
    dsimp [w3]
    rw [subst_X hg, hg2]
    ring
  have hinv_cancel : (1 + x3) * (1 + x3)⁻¹ = 1 :=
    MvPowerSeries.mul_inv_cancel _ const_one_add_x3
  have hs_inv_mul : (1 + subst g x3) * subst g (1 + x3)⁻¹ = 1 := by
    have h := congr_arg (substAlgHom hg) hinv_cancel
    simp only [substAlgHom_apply, map_mul, map_add, map_one] at h
    exact h
  have hw_eq : w3 = R3 * (1 + x3) := by
    dsimp [R3]
    rw [mul_assoc, MvPowerSeries.inv_mul_cancel _ const_one_add_x3, mul_one]
  have hsR : subst g R3 = R3 := by
    dsimp [R3]
    rw [subst_mul hg, hsw]
    calc
      (w3 + 2 * f * R3) * subst g (1 + x3)⁻¹
          = (R3 * (1 + x3) + 2 * f * R3) * subst g (1 + x3)⁻¹ := by rw [← hw_eq]
      _ = R3 * ((1 + (x3 + 2 * f)) * subst g (1 + x3)⁻¹) := by ring
      _ = R3 * ((1 + subst g x3) * subst g (1 + x3)⁻¹) := by rw [← hsx]
      _ = R3 * 1 := by rw [hs_inv_mul]
      _ = R3 := mul_one R3
  have hsu : subst g u3 = u3 := by
    have hu_eq : u3 = y3 + w3 * R3 := by
      dsimp [u3, R3]; ring
    rw [hu_eq, subst_add hg, subst_mul hg, hsy, hsw, hsR]
    ring
  have hsp : ∀ i : Fin 3, subst g (pderiv (R := ℂ) i ce48) = pderiv (R := ℂ) i ce48 := by
    intro i
    fin_cases i <;> dsimp
    · have hp0 : pderiv (R := ℂ) 0 ce48 = 3 * u3 ^ 2 * (1 - R3 ^ 2) := by
        dsimp [ce48]; rw [pderiv_pow, pderiv_u3_0]; ring
      rw [hp0, ← substAlgHom_apply hg, map_mul, map_mul, map_ofNat, map_pow, map_sub,
        map_one, map_pow, substAlgHom_apply hg, substAlgHom_apply hg, hsu, hsR]
    · have hp1 : pderiv (R := ℂ) 1 ce48 = 3 * u3 ^ 2 * (-C Complex.I * (1 + R3 ^ 2)) := by
        dsimp [ce48]; rw [pderiv_pow, pderiv_u3_1]; ring
      rw [hp1, ← substAlgHom_apply hg, map_mul, map_mul, map_ofNat, map_pow, map_mul,
        map_neg, substAlgHom_apply hg (C Complex.I), subst_C, map_add, map_one, map_pow,
        substAlgHom_apply hg, substAlgHom_apply hg, hsu, hsR]
    · have hp2 : pderiv (R := ℂ) 2 ce48 = 3 * u3 ^ 2 * (2 * R3) := by
        dsimp [ce48]; rw [pderiv_pow, pderiv_u3_2]; ring
      rw [hp2, ← substAlgHom_apply hg, map_mul, map_mul, map_ofNat, map_pow, map_mul,
        map_ofNat, substAlgHom_apply hg, substAlgHom_apply hg, hsu, hsR]
  exact ⟨hg, hsR, hsu, hsp⟩

/-- **Open Problem 4.8(a), Formal Power Series Counterexample:**
`ce48` in `ℂ[[z₀, z₁, z₂]]` has order `≥ 3` (hence zero Hessian at `0`), is self-inverting
(both compositionally and via `⟨∇P, ∇P⟩ = 0`), yet has nonzero Hessian trace and is NOT
Hessian nilpotent. -/
theorem powerSeries_selfInverting_not_isHN :
    3 ≤ ce48.order ∧
    (∀ i j : Fin 3, constantCoeff (fpsHessian ce48 i j) = 0) ∧
    fpsGradSq ce48 = 0 ∧
    FpsIsSelfInverting ce48 ∧
    (fpsHessian ce48).trace = 6 * u3 ^ 2 * (1 + x3)⁻¹ ∧
    (fpsHessian ce48).trace ≠ 0 ∧
    ¬ IsNilpotent (fpsHessian ce48) := by
  have hord : 3 ≤ ce48.order := by
    dsimp [ce48]
    exact le_order_pow_of_constantCoeff_eq_zero 3 const_u3
  have hhes0 : ∀ i j : Fin 3, constantCoeff (fpsHessian ce48 i j) = 0 := by
    intro i j
    have hcoeff : ∀ d : Fin 3 →₀ ℕ, coeff d (pderiv (R := ℂ) i (pderiv (R := ℂ) j ce48)) =
        coeff (d + Finsupp.single i 1 + Finsupp.single j 1) ce48 *
          (((d + Finsupp.single i 1 : Fin 3 →₀ ℕ) j : ℂ) + 1) * ((d i : ℂ) + 1) := by
      intro d
      rw [coeff_pderiv]
      rw [coeff_pderiv]
    dsimp [fpsHessian]
    rw [← coeff_zero_eq_constantCoeff_apply, hcoeff 0]
    have hdeg_lt : ((0 + Finsupp.single i 1 + Finsupp.single j 1 : Fin 3 →₀ ℕ).degree : ℕ∞) <
        ce48.order := by
      have hdeg2 : (0 + Finsupp.single i 1 + Finsupp.single j 1 : Fin 3 →₀ ℕ).degree = 2 := by
        rw [zero_add, map_add, Finsupp.degree_single, Finsupp.degree_single]
      rw [hdeg2]
      exact lt_of_lt_of_le (by norm_num) hord
    rw [coeff_of_lt_order hdeg_lt, zero_mul, zero_mul]
  have hI2 : C Complex.I * C Complex.I = (-1 : MvPowerSeries (Fin 3) ℂ) := by
    rw [← map_mul, Complex.I_mul_I, map_neg, map_one]
  have hI_sq : (C Complex.I : MvPowerSeries (Fin 3) ℂ) ^ 2 = -1 := by
    rw [sq, hI2]
  have hgradSq : fpsGradSq ce48 = 0 := by
    dsimp [fpsGradSq]
    rw [Fin.sum_univ_three]
    have hp0 : pderiv (R := ℂ) 0 ce48 = 3 * u3 ^ 2 * (1 - (w3 * (1 + x3)⁻¹) ^ 2) := by
      dsimp [ce48]; rw [pderiv_pow, pderiv_u3_0]; ring
    have hp1 : pderiv (R := ℂ) 1 ce48 = 3 * u3 ^ 2 * (-C Complex.I * (1 + (w3 * (1 + x3)⁻¹) ^ 2)) := by
      dsimp [ce48]; rw [pderiv_pow, pderiv_u3_1]; ring
    have hp2 : pderiv (R := ℂ) 2 ce48 = 3 * u3 ^ 2 * (2 * (w3 * (1 + x3)⁻¹)) := by
      dsimp [ce48]; rw [pderiv_pow, pderiv_u3_2]; ring
    rw [hp0, hp1, hp2]
    ring_nf
    rw [hI_sq]
    ring
  have hpos := ce48_subst_aux 1
  have hneg := ce48_subst_aux (-1)
  have hSI : FpsIsSelfInverting ce48 := by
    have hF_eq : (fun j : Fin 3 => X j - pderiv (R := ℂ) j ce48) =
        (fun j : Fin 3 => X j + C (-1 : ℂ) * pderiv (R := ℂ) j ce48) := by
      funext j; simp [sub_eq_add_neg]
    have hG_eq : (fun j : Fin 3 => X j + pderiv (R := ℂ) j ce48) =
        (fun j : Fin 3 => X j + C (1 : ℂ) * pderiv (R := ℂ) j ce48) := by
      funext j; simp
    refine ⟨hF_eq ▸ hneg.1, hG_eq ▸ hpos.1, ?_, ?_⟩
    · intro i
      rw [hG_eq, subst_sub (hG_eq ▸ hpos.1), subst_X (hG_eq ▸ hpos.1)]
      have hsp := hpos.2.2.2 i
      rw [show (fun j : Fin 3 => X j + C (1 : ℂ) * pderiv (R := ℂ) j ce48) =
        (fun j : Fin 3 => X j + pderiv (R := ℂ) j ce48) by funext j; simp] at hsp
      rw [← hG_eq, hsp, map_one, one_mul, add_sub_cancel_right]
    · intro i
      rw [hF_eq, subst_add (hF_eq ▸ hneg.1), subst_X (hF_eq ▸ hneg.1)]
      have hsp := hneg.2.2.2 i
      rw [show (fun j : Fin 3 => X j + C (-1 : ℂ) * pderiv (R := ℂ) j ce48) =
        (fun j : Fin 3 => X j - pderiv (R := ℂ) j ce48) by funext j; simp [sub_eq_add_neg]] at hsp
      rw [← hF_eq, hsp, map_neg, map_one]
      ring
  have htrace : (fpsHessian ce48).trace = 6 * u3 ^ 2 * (1 + x3)⁻¹ := by
    dsimp [Matrix.trace, fpsHessian]
    rw [Fin.sum_univ_three]
    have hp0 : pderiv (R := ℂ) 0 ce48 = 3 * u3 ^ 2 * (1 - (w3 * (1 + x3)⁻¹) ^ 2) := by
      dsimp [ce48]; rw [pderiv_pow, pderiv_u3_0]; ring
    have hp1 : pderiv (R := ℂ) 1 ce48 = 3 * u3 ^ 2 * (-C Complex.I * (1 + (w3 * (1 + x3)⁻¹) ^ 2)) := by
      dsimp [ce48]; rw [pderiv_pow, pderiv_u3_1]; ring
    have hp2 : pderiv (R := ℂ) 2 ce48 = 3 * u3 ^ 2 * (2 * (w3 * (1 + x3)⁻¹)) := by
      dsimp [ce48]; rw [pderiv_pow, pderiv_u3_2]; ring
    have hp3u2 : ∀ j : Fin 3, pderiv (R := ℂ) j (3 * u3 ^ 2) = 6 * u3 * pderiv (R := ℂ) j u3 := by
      intro j
      rw [mvps_pderiv_mul, show pderiv (R := ℂ) j (3 : MvPowerSeries (Fin 3) ℂ) = 0 by
        rw [← map_ofNat C 3, pderiv_C], pderiv_pow]
      ring
    have d00 : pderiv (R := ℂ) 0 (pderiv (R := ℂ) 0 ce48) =
        6 * u3 * (1 - (w3 * (1 + x3)⁻¹) ^ 2) ^ 2 +
          6 * u3 ^ 2 * w3 ^ 2 * (1 + x3)⁻¹ ^ 3 := by
      rw [hp0, mvps_pderiv_mul, hp3u2 0, pderiv_u3_0, map_sub, pderiv_one, zero_sub,
        pderiv_pow, mvps_pderiv_mul, show pderiv (R := ℂ) 0 w3 = 0 by simp [w3, pderiv_X_of_ne],
        mul_zero, add_zero, pderiv_inv1x_0]
      ring
    have d11 : pderiv (R := ℂ) 1 (pderiv (R := ℂ) 1 ce48) =
        -6 * u3 * (1 + (w3 * (1 + x3)⁻¹) ^ 2) ^ 2 -
          6 * u3 ^ 2 * w3 ^ 2 * (1 + x3)⁻¹ ^ 3 := by
      rw [hp1, mvps_pderiv_mul, hp3u2 1, pderiv_u3_1, mvps_pderiv_mul, map_neg, pderiv_C, neg_zero,
        map_add, pderiv_one, pderiv_pow, mvps_pderiv_mul,
        show pderiv (R := ℂ) 1 w3 = 0 by simp [w3, pderiv_X_of_ne], pderiv_inv1x_1]
      ring_nf
      rw [hI_sq]
      ring
    have d22 : pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 ce48) =
        24 * u3 * (w3 * (1 + x3)⁻¹) ^ 2 + 6 * u3 ^ 2 * (1 + x3)⁻¹ := by
      rw [hp2, mvps_pderiv_mul, hp3u2 2, pderiv_u3_2, mvps_pderiv_mul,
        show pderiv (R := ℂ) 2 (2 : MvPowerSeries (Fin 3) ℂ) = 0 by rw [← map_ofNat C 2, pderiv_C],
        mvps_pderiv_mul, pderiv_inv1x_2,
        show pderiv (R := ℂ) 2 w3 = 1 by simp [w3, pderiv_X_self]]
      ring
    rw [d00, d11, d22]
    ring
  have hu3_ne : u3 ≠ 0 := by
    intro h
    have hc := congr_arg (coeff (Finsupp.single 2 2)) h
    have hc_u : coeff (Finsupp.single 2 2) u3 = 1 := by
      dsimp [u3, y3, w3]
      rw [map_add, map_sub, coeff_X, if_neg (by
        intro he
        have := congr_arg (fun f : Fin 3 →₀ ℕ => f 0) he
        simp at this), coeff_C_mul, coeff_X, if_neg (by
        intro he
        have := congr_arg (fun f : Fin 3 →₀ ℕ => f 1) he
        simp at this), mul_zero, sub_zero, zero_add,
        X_pow_eq, coeff_monomial_mul, if_pos le_rfl, tsub_self, one_mul,
        coeff_zero_eq_constantCoeff_apply, constantCoeff_inv,
        show constantCoeff (1 + x3) = 1 by simp [const_x3], inv_one]
    rw [hc_u, map_zero] at hc
    exact one_ne_zero hc
  have hinv_ne : (1 + x3)⁻¹ ≠ 0 := by
    intro h
    have hmul := MvPowerSeries.mul_inv_cancel _ const_one_add_x3
    rw [h, mul_zero] at hmul
    exact one_ne_zero hmul.symm
  have h6_ne : (6 : MvPowerSeries (Fin 3) ℂ) ≠ 0 := by
    intro h
    have hc := congr_arg constantCoeff h
    rw [← map_ofNat C 6, constantCoeff_C, map_zero] at hc
    norm_num at hc
  have htr_ne : (fpsHessian ce48).trace ≠ 0 := by
    rw [htrace]
    exact mul_ne_zero (mul_ne_zero h6_ne (pow_ne_zero 2 hu3_ne)) hinv_ne
  have hnot_nil : ¬ IsNilpotent (fpsHessian ce48) := by
    intro hnil
    have htr_nil : IsNilpotent (fpsHessian ce48).trace :=
      Matrix.isNilpotent_trace_of_isNilpotent hnil
    obtain ⟨k, hk⟩ := htr_nil
    have hzero : ∀ {z : MvPowerSeries (Fin 3) ℂ}, ∀ k : ℕ, z ^ k = 0 → z = 0 := by
      intro z k hzk
      induction k with
      | zero =>
        rw [pow_zero] at hzk
        exact absurd hzk one_ne_zero
      | succ k ih =>
        rw [pow_succ] at hzk
        rcases mul_eq_zero.mp hzk with h | h
        · exact ih h
        · exact h
    exact htr_ne (hzero k hk)
  exact ⟨hord, hhes0, hgradSq, hSI, htrace, htr_ne, hnot_nil⟩

end PowerSeriesSelfInvertingCounterexample

/-! ### Part 3: HN Formal Power Series Violating the Vanishing Conjecture (Open Problem 5.2) -/

section VanishingConjectureFPSCounterexample

open MvPowerSeries

/-- Formal Laplace operator `Δ = ∑ i, ∂ᵢ²` on `ℂ[[z₀, z₁, z₂, z₃]]`. -/
def fpsLaplacian : MvPowerSeries (Fin 4) ℂ →ₗ[ℂ] MvPowerSeries (Fin 4) ℂ :=
  ∑ i : Fin 4, (pderiv (R := ℂ) i).toLinearMap ∘ₗ (pderiv (R := ℂ) i).toLinearMap

/-- Sub-Laplacian on coordinates `(0, 1)`. -/
def fpsLap01 : MvPowerSeries (Fin 4) ℂ →ₗ[ℂ] MvPowerSeries (Fin 4) ℂ :=
  (pderiv (R := ℂ) 0).toLinearMap ∘ₗ (pderiv (R := ℂ) 0).toLinearMap +
  (pderiv (R := ℂ) 1).toLinearMap ∘ₗ (pderiv (R := ℂ) 1).toLinearMap

/-- Sub-Laplacian on coordinates `(2, 3)`. -/
def fpsLap23 : MvPowerSeries (Fin 4) ℂ →ₗ[ℂ] MvPowerSeries (Fin 4) ℂ :=
  (pderiv (R := ℂ) 2).toLinearMap ∘ₗ (pderiv (R := ℂ) 2).toLinearMap +
  (pderiv (R := ℂ) 3).toLinearMap ∘ₗ (pderiv (R := ℂ) 3).toLinearMap

lemma fpsLaplacian_eq_add (f : MvPowerSeries (Fin 4) ℂ) :
    fpsLaplacian f = fpsLap01 f + fpsLap23 f := by
  dsimp [fpsLaplacian, fpsLap01, fpsLap23]
  simp only [LinearMap.add_apply, LinearMap.coe_comp, Function.comp_apply,
    Fin.sum_univ_four]
  change (pderiv (R := ℂ) 0 (pderiv (R := ℂ) 0 f) + pderiv (R := ℂ) 1 (pderiv (R := ℂ) 1 f) +
      pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 f) + pderiv (R := ℂ) 3 (pderiv (R := ℂ) 3 f)) =
    (pderiv (R := ℂ) 0 (pderiv (R := ℂ) 0 f) + pderiv (R := ℂ) 1 (pderiv (R := ℂ) 1 f)) +
      (pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 f) + pderiv (R := ℂ) 3 (pderiv (R := ℂ) 3 f))
  ring

/-- Null coordinates `x = z₀ + i z₁` and `w = z₂ + i z₃` in `ℂ[[z₀, z₁, z₂, z₃]]`. -/
def x4 : MvPowerSeries (Fin 4) ℂ := X 0 + C Complex.I * X 1
def w4 : MvPowerSeries (Fin 4) ℂ := X 2 + C Complex.I * X 3
def psi52 : MvPowerSeries (Fin 4) ℂ := w4 ^ 3 * (1 - w4)⁻¹

/-- Explicit 4-variable HN non-polynomial formal power series violating VC for all `m`. -/
def ce52 : MvPowerSeries (Fin 4) ℂ := X 2 * x4 ^ 2 + psi52

private lemma const_x4 : constantCoeff x4 = 0 := by
  simp [x4, constantCoeff_X, constantCoeff_C]

private lemma const_w4 : constantCoeff w4 = 0 := by
  simp [w4, constantCoeff_X, constantCoeff_C]

private lemma const_one_sub_w4 : constantCoeff (1 - w4) = 1 := by
  simp [const_w4, constantCoeff_one]

private lemma const_one_sub_w4_ne : constantCoeff (1 - w4) ≠ 0 := by
  rw [const_one_sub_w4]; exact one_ne_zero

private lemma pderiv_x4_0 : pderiv (R := ℂ) 0 x4 = 1 := by
  simp [x4, pderiv_X_self, pderiv_X_of_ne]

private lemma pderiv_x4_1 : pderiv (R := ℂ) 1 x4 = C Complex.I := by
  simp [x4, pderiv_X_self, pderiv_X_of_ne]

private lemma pderiv_x4_2 : pderiv (R := ℂ) 2 x4 = 0 := by
  simp [x4, pderiv_X_of_ne]

private lemma pderiv_x4_3 : pderiv (R := ℂ) 3 x4 = 0 := by
  simp [x4, pderiv_X_of_ne]

private lemma pderiv_w4_0 : pderiv (R := ℂ) 0 w4 = 0 := by
  simp [w4, pderiv_X_of_ne]

private lemma pderiv_w4_1 : pderiv (R := ℂ) 1 w4 = 0 := by
  simp [w4, pderiv_X_of_ne]

private lemma pderiv_w4_2 : pderiv (R := ℂ) 2 w4 = 1 := by
  simp [w4, pderiv_X_self, pderiv_X_of_ne]

private lemma pderiv_w4_3 : pderiv (R := ℂ) 3 w4 = C Complex.I := by
  simp [w4, pderiv_X_self, pderiv_X_of_ne]

private lemma pderiv_psi52_0 : pderiv (R := ℂ) 0 psi52 = 0 := by
  dsimp [psi52]
  rw [mvps_pderiv_mul, pderiv_pow, pderiv_w4_0, mul_zero, mul_zero, add_zero,
    pderiv_inv', map_sub, pderiv_one, zero_sub, pderiv_w4_0, neg_zero, mul_zero, mul_zero]

private lemma pderiv_psi52_1 : pderiv (R := ℂ) 1 psi52 = 0 := by
  dsimp [psi52]
  rw [mvps_pderiv_mul, pderiv_pow, pderiv_w4_1, mul_zero, mul_zero, add_zero,
    pderiv_inv', map_sub, pderiv_one, zero_sub, pderiv_w4_1, neg_zero, mul_zero, mul_zero]

private lemma pderiv_psi52_3 : pderiv (R := ℂ) 3 psi52 = C Complex.I * pderiv (R := ℂ) 2 psi52 := by
  dsimp [psi52]
  rw [mvps_pderiv_mul, pderiv_pow, pderiv_w4_3, pderiv_inv', map_sub, pderiv_one, zero_sub,
    pderiv_w4_3]
  rw [mvps_pderiv_mul, pderiv_pow, pderiv_w4_2, pderiv_inv', map_sub, pderiv_one, zero_sub,
    pderiv_w4_2]
  ring

private lemma coeff_inv_one_sub_w4_single2 (k : ℕ) :
    coeff (Finsupp.single 2 k) (1 - w4)⁻¹ = 1 := by
  induction k with
  | zero =>
    rw [Finsupp.single_zero, coeff_zero_eq_constantCoeff_apply, constantCoeff_inv,
      const_one_sub_w4, inv_one]
  | succ k ih =>
    have hmul := MvPowerSeries.mul_inv_cancel _ const_one_sub_w4_ne
    have hc := congr_arg (coeff (Finsupp.single 2 (k + 1))) hmul
    have h1 : coeff (Finsupp.single 2 (k + 1)) (1 : MvPowerSeries (Fin 4) ℂ) = 0 := by
      rw [coeff_one, if_neg]
      intro h
      have := congr_arg (fun d : Fin 4 →₀ ℕ => d 2) h
      simp at this
    have hdecomp : (1 - w4) * (1 - w4)⁻¹ =
        (1 - w4)⁻¹ - X 2 * (1 - w4)⁻¹ - C Complex.I * (X 3 * (1 - w4)⁻¹) := by
      dsimp [w4]; ring
    rw [hdecomp, map_sub, map_sub, coeff_C_mul, mvps_coeff_X_mul_eq_zero (i := 3) (by simp),
      mul_zero, sub_zero, h1, show Finsupp.single (2 : Fin 4) (k + 1) =
        Finsupp.single 2 k + Finsupp.single 2 1 by rw [Finsupp.single_add],
      mvps_coeff_add_single_X_mul, sub_eq_zero] at hc
    rw [Finsupp.single_add, hc, ih]

private lemma coeff_w4_pow_mul_single2 (m n : ℕ) (g : MvPowerSeries (Fin 4) ℂ) :
    coeff (Finsupp.single 2 (n + m)) (w4 ^ m * g) = coeff (Finsupp.single 2 n) g := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [pow_succ', mul_assoc, show w4 * (w4 ^ m * g) =
      X 2 * (w4 ^ m * g) + C Complex.I * (X 3 * (w4 ^ m * g)) by dsimp [w4]; ring,
      map_add, coeff_C_mul, mvps_coeff_X_mul_eq_zero (i := 3) (by simp), mul_zero, add_zero,
      show Finsupp.single (2 : Fin 4) (n + (m + 1)) =
        Finsupp.single 2 (n + m) + Finsupp.single 2 1 by
          rw [← add_assoc, Finsupp.single_add],
      mvps_coeff_add_single_X_mul, ih]

private lemma coeff_psi52_single2 (k : ℕ) :
    coeff (Finsupp.single 2 (k + 3)) psi52 = 1 := by
  dsimp [psi52]
  rw [coeff_w4_pow_mul_single2 3 k _, coeff_inv_one_sub_w4_single2]

private lemma coeff_ce52_single2 (k : ℕ) :
    coeff (Finsupp.single 2 (k + 3)) ce52 = 1 := by
  dsimp [ce52]
  have hzero : coeff (Finsupp.single 2 (k + 3)) (X 2 * x4 ^ 2) = 0 := by
    have hrewrite : X 2 * x4 ^ 2 =
        X 0 * (X 2 * (X 0 + 2 * C Complex.I * X 1)) + X 1 * (C (Complex.I ^ 2) * X 2 * X 1) := by
      dsimp [x4]; rw [map_pow]; ring
    rw [hrewrite, map_add, mvps_coeff_X_mul_eq_zero (i := 0) (by simp),
      mvps_coeff_X_mul_eq_zero (i := 1) (by simp), add_zero]
  rw [map_add, hzero, zero_add, coeff_psi52_single2]

/-- `ce52` is NOT a polynomial. -/
theorem ce52_not_polynomial :
    ∀ q : MvPolynomial (Fin 4) ℂ, (q : MvPowerSeries (Fin 4) ℂ) ≠ ce52 := by
  intro q hq
  let N : ℕ := (q.support.sup fun d => d 2) + 3
  have hnot : Finsupp.single 2 N ∉ q.support := by
    intro hmem
    have hle : N ≤ q.support.sup fun d => d 2 := by
      have h := Finset.le_sup (f := fun d : Fin 4 →₀ ℕ => d 2) hmem
      simpa using h
    dsimp [N] at hle
    omega
  have hq0 : coeff (Finsupp.single 2 N) (q : MvPowerSeries (Fin 4) ℂ) = 0 := by
    rw [MvPolynomial.coeff_coe, MvPolynomial.notMem_support_iff.mp hnot]
  have h1 : coeff (Finsupp.single 2 N) ce52 = 1 := coeff_ce52_single2 _
  rw [hq, h1] at hq0
  exact one_ne_zero hq0

/-- `ce52` has order at least `3` (hence `o(ce52) ≥ 2` and `(Hes ce52)(0) = 0`). -/
theorem ce52_order_ge_three : 3 ≤ ce52.order := by
  dsimp [ce52]
  refine le_trans (le_min ?_ ?_) min_order_le_add
  · have hX2 : (1 : ℕ∞) ≤ (X 2 : MvPowerSeries (Fin 4) ℂ).order :=
      one_le_order_iff_constCoeff_eq_zero.mpr (constantCoeff_X 2)
    have hx4 : (2 : ℕ∞) ≤ (x4 ^ 2).order :=
      le_order_pow_of_constantCoeff_eq_zero 2 const_x4
    exact le_trans (by norm_num) (le_trans (add_le_add hX2 hx4) order_mul_ge)
  · have hw3 : (3 : ℕ∞) ≤ (w4 ^ 3).order :=
      le_order_pow_of_constantCoeff_eq_zero 3 const_w4
    exact le_trans (le_add_right hw3) order_mul_ge

/-- `(Hes ce52) ^ 4 = 0` identically in `M₄(ℂ[[z₀, z₁, z₂, z₃]])`. -/
theorem ce52_hessian_pow_four : (fpsHessian ce52) ^ 4 = 0 := by
  let ψ₂ := pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 psi52)
  have hzero2' : ∀ i : Fin 4, pderiv (R := ℂ) i (2 : MvPowerSeries (Fin 4) ℂ) = 0 := fun i => by
    rw [← map_ofNat C 2, pderiv_C]
  have hp0 : pderiv (R := ℂ) 0 ce52 = 2 * X 2 * x4 := by
    dsimp [ce52]
    rw [map_add, pderiv_psi52_0, add_zero, mvps_pderiv_mul, pderiv_X_of_ne (by decide),
      pderiv_pow, pderiv_x4_0]
    ring
  have hp1 : pderiv (R := ℂ) 1 ce52 = 2 * C Complex.I * X 2 * x4 := by
    dsimp [ce52]
    rw [map_add, pderiv_psi52_1, add_zero, mvps_pderiv_mul, pderiv_X_of_ne (by decide),
      pderiv_pow, pderiv_x4_1]
    ring
  have hp2 : pderiv (R := ℂ) 2 ce52 = x4 ^ 2 + pderiv (R := ℂ) 2 psi52 := by
    dsimp [ce52]
    rw [map_add, mvps_pderiv_mul, pderiv_X_self, pderiv_pow, pderiv_x4_2]
    ring
  have hp3 : pderiv (R := ℂ) 3 ce52 = C Complex.I * pderiv (R := ℂ) 2 psi52 := by
    dsimp [ce52]
    rw [map_add, pderiv_psi52_3, mvps_pderiv_mul, pderiv_X_of_ne (by decide),
      pderiv_pow, pderiv_x4_3]
    ring
  have d0_p2 : pderiv (R := ℂ) 0 (pderiv (R := ℂ) 2 psi52) = 0 := by
    rw [mvps_pderiv_comm, pderiv_psi52_0, map_zero]
  have d1_p2 : pderiv (R := ℂ) 1 (pderiv (R := ℂ) 2 psi52) = 0 := by
    rw [mvps_pderiv_comm, pderiv_psi52_1, map_zero]
  have d3_p2 : pderiv (R := ℂ) 3 (pderiv (R := ℂ) 2 psi52) = C Complex.I * ψ₂ := by
    rw [mvps_pderiv_comm, pderiv_psi52_3, mvps_pderiv_C_mul]
  let H := fpsHessian ce52
  have hI2 : C Complex.I * C Complex.I = (-1 : MvPowerSeries (Fin 4) ℂ) := by
    rw [← map_mul, Complex.I_mul_I, map_neg, map_one]
  have hI_sq : (C Complex.I : MvPowerSeries (Fin 4) ℂ) ^ 2 = -1 := by
    rw [sq, hI2]
  have hH_entries :
      H 0 0 = 2 * X 2 ∧ H 0 1 = 2 * C Complex.I * X 2 ∧ H 0 2 = 2 * x4 ∧ H 0 3 = 0 ∧
      H 1 0 = 2 * C Complex.I * X 2 ∧ H 1 1 = -2 * X 2 ∧ H 1 2 = 2 * C Complex.I * x4 ∧ H 1 3 = 0 ∧
      H 2 0 = 2 * x4 ∧ H 2 1 = 2 * C Complex.I * x4 ∧ H 2 2 = ψ₂ ∧ H 2 3 = C Complex.I * ψ₂ ∧
      H 3 0 = 0 ∧ H 3 1 = 0 ∧ H 3 2 = C Complex.I * ψ₂ ∧ H 3 3 = -ψ₂ := by
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
      dsimp [H, fpsHessian, ψ₂]
    · rw [hp0, mvps_pderiv_mul, pderiv_x4_0, mvps_pderiv_mul, hzero2' 0,
        pderiv_X_of_ne (by decide)]; ring
    · rw [hp1, mvps_pderiv_mul, pderiv_x4_0, mvps_pderiv_mul, mvps_pderiv_mul, hzero2' 0,
        pderiv_C, pderiv_X_of_ne (by decide)]; ring
    · rw [hp2, map_add, d0_p2, pderiv_pow, pderiv_x4_0]; ring
    · rw [hp3, mvps_pderiv_C_mul, d0_p2, mul_zero]
    · rw [hp0, mvps_pderiv_mul, pderiv_x4_1, mvps_pderiv_mul, hzero2' 1,
        pderiv_X_of_ne (by decide)]; ring
    · rw [hp1, mvps_pderiv_mul, pderiv_x4_1, mvps_pderiv_mul, mvps_pderiv_mul, hzero2' 1,
        pderiv_C, pderiv_X_of_ne (by decide)]
      ring_nf; rw [hI_sq]; ring
    · rw [hp2, map_add, d1_p2, pderiv_pow, pderiv_x4_1]; ring
    · rw [hp3, mvps_pderiv_C_mul, d1_p2, mul_zero]
    · rw [hp0, mvps_pderiv_mul, pderiv_x4_2, mvps_pderiv_mul, hzero2' 2, pderiv_X_self]; ring
    · rw [hp1, mvps_pderiv_mul, pderiv_x4_2, mvps_pderiv_mul, mvps_pderiv_mul,
        hzero2' 2, pderiv_C, pderiv_X_self]; ring
    · rw [hp2, map_add, pderiv_pow, pderiv_x4_2]; ring
    · rw [hp3, mvps_pderiv_C_mul]
    · rw [hp0, mvps_pderiv_mul, pderiv_x4_3, mvps_pderiv_mul, hzero2' 3,
        pderiv_X_of_ne (by decide)]; ring
    · rw [hp1, mvps_pderiv_mul, pderiv_x4_3, mvps_pderiv_mul, mvps_pderiv_mul,
        hzero2' 3, pderiv_C, pderiv_X_of_ne (by decide)]; ring
    · rw [hp2, map_add, pderiv_pow, pderiv_x4_3, d3_p2]; ring
    · rw [hp3, mvps_pderiv_C_mul, d3_p2]
      calc C Complex.I * (C Complex.I * ψ₂) = (C Complex.I * C Complex.I) * ψ₂ := by ring
        _ = -ψ₂ := by rw [hI2]; ring
  rcases hH_entries with ⟨h00, h01, h02, h03, h10, h11, h12, h13,
    h20, h21, h22, h23, h30, h31, h32, h33⟩
  let H2 := H * H
  have hH2_entries :
      H2 0 0 = 4 * x4 ^ 2 ∧ H2 0 1 = 4 * C Complex.I * x4 ^ 2 ∧
      H2 0 2 = 2 * x4 * ψ₂ ∧ H2 0 3 = 2 * C Complex.I * x4 * ψ₂ ∧
      H2 1 0 = 4 * C Complex.I * x4 ^ 2 ∧ H2 1 1 = -4 * x4 ^ 2 ∧
      H2 1 2 = 2 * C Complex.I * x4 * ψ₂ ∧ H2 1 3 = -2 * x4 * ψ₂ ∧
      H2 2 0 = 2 * x4 * ψ₂ ∧ H2 2 1 = 2 * C Complex.I * x4 * ψ₂ ∧
      H2 2 2 = 0 ∧ H2 2 3 = 0 ∧
      H2 3 0 = 2 * C Complex.I * x4 * ψ₂ ∧ H2 3 1 = -2 * x4 * ψ₂ ∧
      H2 3 2 = 0 ∧ H2 3 3 = 0 := by
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
      dsimp [H2] <;>
      simp only [Matrix.mul_apply, Fin.sum_univ_four,
        h00, h01, h02, h03, h10, h11, h12, h13, h20, h21, h22, h23, h30, h31, h32, h33] <;>
      (ring_nf; try (simp only [hI_sq]; ring))
  rcases hH2_entries with ⟨k00, k01, k02, k03, k10, k11, k12, k13,
    k20, k21, k22, k23, k30, k31, k32, k33⟩
  have hH4_eq : H ^ 4 = H2 * H2 := by
    dsimp [H2]
    rw [pow_succ, pow_succ, pow_succ, pow_one]
    simp only [mul_assoc]
  rw [hH4_eq]
  apply Matrix.ext
  intro i j
  fin_cases i <;> fin_cases j <;> dsimp <;>
    simp only [Matrix.mul_apply, Fin.sum_univ_four,
      k00, k01, k02, k03, k10, k11, k12, k13, k20, k21, k22, k23, k30, k31, k32, k33] <;>
    (ring_nf; try (simp only [hI_sq]; ring))

/-- Isotropic Cauchy-Riemann-type conditions for coordinates `(0, 1)` and `(2, 3)`. -/
def IsIso01 (f : MvPowerSeries (Fin 4) ℂ) : Prop :=
  pderiv (R := ℂ) 1 f = C Complex.I * pderiv (R := ℂ) 0 f

def IsIso23 (f : MvPowerSeries (Fin 4) ℂ) : Prop :=
  pderiv (R := ℂ) 3 f = C Complex.I * pderiv (R := ℂ) 2 f

private lemma isIso01_zero : IsIso01 0 := by simp [IsIso01]
private lemma isIso01_one : IsIso01 1 := by simp [IsIso01]
private lemma isIso23_zero : IsIso23 0 := by simp [IsIso23]
private lemma isIso23_one : IsIso23 1 := by simp [IsIso23]

private lemma isIso01_X2 : IsIso01 (X 2) := by
  simp [IsIso01, pderiv_X_of_ne]

private lemma isIso01_x4 : IsIso01 x4 := by
  dsimp [IsIso01]; rw [pderiv_x4_0, pderiv_x4_1, mul_one]

private lemma isIso23_x4 : IsIso23 x4 := by
  dsimp [IsIso23]; rw [pderiv_x4_2, pderiv_x4_3, mul_zero]

private lemma isIso01_psi52 : IsIso01 psi52 := by
  dsimp [IsIso01]; rw [pderiv_psi52_0, pderiv_psi52_1, mul_zero]

private lemma isIso23_psi52 : IsIso23 psi52 := pderiv_psi52_3

private lemma isIso01_mul {f g : MvPowerSeries (Fin 4) ℂ} (hf : IsIso01 f) (hg : IsIso01 g) :
    IsIso01 (f * g) := by
  dsimp [IsIso01] at *; rw [mvps_pderiv_mul, mvps_pderiv_mul, hf, hg]; ring

private lemma isIso23_mul {f g : MvPowerSeries (Fin 4) ℂ} (hf : IsIso23 f) (hg : IsIso23 g) :
    IsIso23 (f * g) := by
  dsimp [IsIso23] at *; rw [mvps_pderiv_mul, mvps_pderiv_mul, hf, hg]; ring

private lemma isIso01_pow {f : MvPowerSeries (Fin 4) ℂ} (hf : IsIso01 f) (k : ℕ) :
    IsIso01 (f ^ k) := by
  induction k with
  | zero => simpa using isIso01_one
  | succ k ih => rw [pow_succ]; exact isIso01_mul ih hf

private lemma isIso23_pow {f : MvPowerSeries (Fin 4) ℂ} (hf : IsIso23 f) (k : ℕ) :
    IsIso23 (f ^ k) := by
  induction k with
  | zero => simpa using isIso23_one
  | succ k ih => rw [pow_succ]; exact isIso23_mul ih hf

private lemma isIso01_pderiv2 {f : MvPowerSeries (Fin 4) ℂ} (hf : IsIso01 f) :
    IsIso01 (pderiv (R := ℂ) 2 f) := by
  dsimp [IsIso01] at *
  rw [mvps_pderiv_comm 1 2 f, mvps_pderiv_comm 0 2 f, hf, mvps_pderiv_C_mul]

private lemma isIso23_pderiv2 {f : MvPowerSeries (Fin 4) ℂ} (hf : IsIso23 f) :
    IsIso23 (pderiv (R := ℂ) 2 f) := by
  dsimp [IsIso23] at *
  rw [mvps_pderiv_comm 3 2 f, hf, mvps_pderiv_C_mul]

private lemma fpsLap01_eq_zero {f : MvPowerSeries (Fin 4) ℂ} (hf : IsIso01 f) :
    fpsLap01 f = 0 := by
  dsimp [fpsLap01, IsIso01] at *
  rw [hf, mvps_pderiv_C_mul, mvps_pderiv_comm 1 0 f, hf, mvps_pderiv_C_mul]
  have hI2 : C Complex.I * C Complex.I = (-1 : MvPowerSeries (Fin 4) ℂ) := by
    rw [← map_mul, Complex.I_mul_I, map_neg, map_one]
  rw [← mul_assoc, hI2]
  ring

private lemma fpsLap23_eq_zero {f : MvPowerSeries (Fin 4) ℂ} (hf : IsIso23 f) :
    fpsLap23 f = 0 := by
  dsimp [fpsLap23, IsIso23] at *
  rw [hf, mvps_pderiv_C_mul, mvps_pderiv_comm 3 2 f, hf, mvps_pderiv_C_mul]
  have hI2 : C Complex.I * C Complex.I = (-1 : MvPowerSeries (Fin 4) ℂ) := by
    rw [← map_mul, Complex.I_mul_I, map_neg, map_one]
  rw [← mul_assoc, hI2]
  ring

private lemma fpsLaplacian_X2_pow_mul_zero (F : MvPowerSeries (Fin 4) ℂ)
    (h01 : IsIso01 F) (h23 : IsIso23 F) :
    fpsLaplacian (X 2 ^ 0 * F) = 0 := by
  rw [pow_zero, one_mul, fpsLaplacian_eq_add, fpsLap01_eq_zero h01, fpsLap23_eq_zero h23, add_zero]

private lemma fpsLaplacian_X2_mul (F : MvPowerSeries (Fin 4) ℂ)
    (h01 : IsIso01 F) (h23 : IsIso23 F) :
    fpsLaplacian (X 2 * F) = (2 : ℂ) • pderiv (R := ℂ) 2 F := by
  have h01' : IsIso01 (X 2 * F) := isIso01_mul isIso01_X2 h01
  rw [fpsLaplacian_eq_add, fpsLap01_eq_zero h01', zero_add]
  dsimp [fpsLap23]
  have d2 : pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 (X 2 * F)) =
      (2 : ℂ) • pderiv (R := ℂ) 2 F + X 2 * pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 F) := by
    rw [mvps_pderiv_mul, pderiv_X_self, mul_one, map_add, mvps_pderiv_mul, pderiv_X_self, mul_one,
      smul_eq_C_mul, map_ofNat C 2]
    ring
  have d3 : pderiv (R := ℂ) 3 (pderiv (R := ℂ) 3 (X 2 * F)) = -(X 2 * pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 F)) := by
    rw [mvps_pderiv_mul, pderiv_X_of_ne (by decide), mul_zero, add_zero]
    rw [mvps_pderiv_mul, pderiv_X_of_ne (by decide), mul_zero, add_zero]
    have h23' : pderiv (R := ℂ) 3 (pderiv (R := ℂ) 3 F) = -pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 F) := by
      rw [h23, mvps_pderiv_C_mul, mvps_pderiv_comm 3 2 F, h23, mvps_pderiv_C_mul, ← mul_assoc]
      have hI2 : C Complex.I * C Complex.I = (-1 : MvPowerSeries (Fin 4) ℂ) := by
        rw [← map_mul, Complex.I_mul_I, map_neg, map_one]
      rw [hI2]; ring
    rw [h23']; ring
  rw [d2, d3]; ring

private lemma fpsLaplacian_X2_succ_succ_mul (b : ℕ) (F : MvPowerSeries (Fin 4) ℂ)
    (h01 : IsIso01 F) (h23 : IsIso23 F) :
    fpsLaplacian (X 2 ^ (b + 2) * F) =
      (((b + 2 : ℕ) : ℂ) * ((b + 1 : ℕ) : ℂ)) • (X 2 ^ b * F) +
      (2 * ((b + 2 : ℕ) : ℂ)) • (X 2 ^ (b + 1) * pderiv (R := ℂ) 2 F) := by
  have h01' : IsIso01 (X 2 ^ (b + 2) * F) := isIso01_mul (isIso01_pow isIso01_X2 _) h01
  rw [fpsLaplacian_eq_add, fpsLap01_eq_zero h01', zero_add]
  dsimp [fpsLap23]
  have d3 : pderiv (R := ℂ) 3 (pderiv (R := ℂ) 3 (X 2 ^ (b + 2) * F)) =
      -(X 2 ^ (b + 2) * pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 F)) := by
    have p3x : pderiv (R := ℂ) 3 (X 2 ^ (b + 2) : MvPowerSeries (Fin 4) ℂ) = 0 := by
      rw [pderiv_pow, pderiv_X_of_ne (by decide), mul_zero]
    rw [mvps_pderiv_mul, p3x, mul_zero, add_zero, mvps_pderiv_mul, p3x, mul_zero, add_zero]
    have h23' : pderiv (R := ℂ) 3 (pderiv (R := ℂ) 3 F) = -pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 F) := by
      rw [h23, mvps_pderiv_C_mul, mvps_pderiv_comm 3 2 F, h23, mvps_pderiv_C_mul, ← mul_assoc]
      have hI2 : C Complex.I * C Complex.I = (-1 : MvPowerSeries (Fin 4) ℂ) := by
        rw [← map_mul, Complex.I_mul_I, map_neg, map_one]
      rw [hI2]; ring
    rw [h23']; ring
  have d2 : pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 (X 2 ^ (b + 2) * F)) =
      (((b + 2 : ℕ) : ℂ) * ((b + 1 : ℕ) : ℂ)) • (X 2 ^ b * F) +
      (2 * ((b + 2 : ℕ) : ℂ)) • (X 2 ^ (b + 1) * pderiv (R := ℂ) 2 F) +
      X 2 ^ (b + 2) * pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 F) := by
    have h1 : pderiv (R := ℂ) 2 (X 2 ^ (b + 2) * F) =
        ((b + 2 : ℕ) : MvPowerSeries (Fin 4) ℂ) * X 2 ^ (b + 1) * F +
          X 2 ^ (b + 2) * pderiv (R := ℂ) 2 F := by
      rw [mvps_pderiv_mul, pderiv_pow, pderiv_X_self, mul_one,
        show b + 2 - 1 = b + 1 by omega]
      ring
    have p2_nat : pderiv (R := ℂ) 2 ((b + 2 : ℕ) : MvPowerSeries (Fin 4) ℂ) = 0 := by
      rw [← map_natCast C (b + 2), pderiv_C]
    have h1a : pderiv (R := ℂ) 2 (((b + 2 : ℕ) : MvPowerSeries (Fin 4) ℂ) * X 2 ^ (b + 1) * F) =
        ((b + 2 : ℕ) : MvPowerSeries (Fin 4) ℂ) * ((b + 1 : ℕ) : MvPowerSeries (Fin 4) ℂ) *
          X 2 ^ b * F +
        ((b + 2 : ℕ) : MvPowerSeries (Fin 4) ℂ) * X 2 ^ (b + 1) * pderiv (R := ℂ) 2 F := by
      rw [mvps_pderiv_mul, mvps_pderiv_mul, p2_nat, mul_zero, add_zero, pderiv_pow, pderiv_X_self,
        mul_one, show b + 1 - 1 = b by omega]
      ring
    have h1b : pderiv (R := ℂ) 2 (X 2 ^ (b + 2) * pderiv (R := ℂ) 2 F) =
        ((b + 2 : ℕ) : MvPowerSeries (Fin 4) ℂ) * X 2 ^ (b + 1) * pderiv (R := ℂ) 2 F +
          X 2 ^ (b + 2) * pderiv (R := ℂ) 2 (pderiv (R := ℂ) 2 F) := by
      rw [mvps_pderiv_mul, pderiv_pow, pderiv_X_self, mul_one, show b + 2 - 1 = b + 1 by omega]
      ring
    rw [h1, map_add, h1a, h1b]
    simp only [smul_eq_C_mul, map_mul, map_natCast, map_ofNat]
    push_cast
    ring
  rw [d2, d3]; ring

private lemma linearMap_iterate_add {M : Type*} [AddCommMonoid M] [Module ℂ M] (L : M →ₗ[ℂ] M) :
    ∀ m : ℕ, ∀ x y : M, (L^[m]) (x + y) = (L^[m]) x + (L^[m]) y
  | 0, x, y => rfl
  | m + 1, x, y => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply',
      Function.iterate_succ_apply', linearMap_iterate_add L m x y, L.map_add]

private lemma linearMap_iterate_smul {M : Type*} [AddCommMonoid M] [Module ℂ M]
    (L : M →ₗ[ℂ] M) :
    ∀ m : ℕ, ∀ (c : ℂ) (x : M), (L^[m]) (c • x) = c • (L^[m]) x
  | 0, c, x => rfl
  | m + 1, c, x => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply',
      linearMap_iterate_smul L m c x, L.map_smul]

private lemma linearMap_iterate_zero {M : Type*} [AddCommMonoid M] [Module ℂ M] (L : M →ₗ[ℂ] M) :
    ∀ m : ℕ, (L^[m]) 0 = 0
  | 0 => rfl
  | m + 1 => by rw [Function.iterate_succ_apply', linearMap_iterate_zero L m, L.map_zero]

private lemma linearMap_iterate_sum {M : Type*} [AddCommMonoid M] [Module ℂ M] {ι : Type*}
    (s : Finset ι) (L : M →ₗ[ℂ] M) (f : ι → M) (m : ℕ) :
    (L^[m]) (∑ i ∈ s, f i) = ∑ i ∈ s, (L^[m]) (f i) := by
  classical
  induction s using Finset.induction with
  | empty => simp
  | insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha, linearMap_iterate_add, ih]

private lemma lap_pow_X2_mul_eq_zero_of_lt :
    ∀ m a : ℕ, ∀ F : MvPowerSeries (Fin 4) ℂ,
      a < m → IsIso01 F → IsIso23 F → (fpsLaplacian^[m]) (X 2 ^ a * F) = 0 := by
  intro m
  induction m with
  | zero =>
    intro a _ ha _ _
    omega
  | succ m ih =>
    intro a F ham h01 h23
    rcases a with _ | _ | b
    · rw [Function.iterate_succ_apply, fpsLaplacian_X2_pow_mul_zero F h01 h23,
        linearMap_iterate_zero]
    · rw [Function.iterate_succ_apply, pow_one, fpsLaplacian_X2_mul F h01 h23,
        linearMap_iterate_smul, ← one_mul (pderiv (R := ℂ) 2 F), ← pow_zero (X 2)]
      rw [ih 0 (pderiv (R := ℂ) 2 F) (by omega) (isIso01_pderiv2 h01) (isIso23_pderiv2 h23), smul_zero]
    · rw [Function.iterate_succ_apply, fpsLaplacian_X2_succ_succ_mul b F h01 h23,
        linearMap_iterate_add, linearMap_iterate_smul, linearMap_iterate_smul]
      rw [ih b F (by omega) h01 h23,
        ih (b + 1) (pderiv (R := ℂ) 2 F) (by omega) (isIso01_pderiv2 h01) (isIso23_pderiv2 h23),
        smul_zero, smul_zero, add_zero]

private lemma lap_pow_X2_mul_eq :
    ∀ a : ℕ, ∀ F : MvPowerSeries (Fin 4) ℂ,
      IsIso01 F → IsIso23 F →
      (fpsLaplacian^[a]) (X 2 ^ a * F) =
        ((2 ^ a * a.factorial : ℕ) : ℂ) • (((pderiv (R := ℂ) 2)^[a]) F) := by
  intro a
  induction a using Nat.strong_induction_on with
  | h a ih =>
    intro F h01 h23
    rcases a with _ | _ | b
    · simp
    · simp only [Nat.zero_add, pow_one, Nat.factorial_one, mul_one, Function.iterate_one,
        Nat.cast_ofNat]
      exact fpsLaplacian_X2_mul F h01 h23
    · rw [Function.iterate_succ_apply, fpsLaplacian_X2_succ_succ_mul b F h01 h23,
        linearMap_iterate_add, linearMap_iterate_smul, linearMap_iterate_smul]
      have hzero : (fpsLaplacian^[b + 1]) (X 2 ^ b * F) = 0 :=
        lap_pow_X2_mul_eq_zero_of_lt (b + 1) b F (Nat.lt_succ_self b) h01 h23
      have hrec := ih (b + 1) (Nat.lt_succ_self (b + 1)) (pderiv (R := ℂ) 2 F)
        (isIso01_pderiv2 h01) (isIso23_pderiv2 h23)
      rw [hzero, smul_zero, zero_add, hrec, ← Function.iterate_succ_apply, smul_smul]
      congr 1
      have hnat : (2 * ((b + 2 : ℕ) : ℂ)) * ((2 ^ (b + 1) * (b + 1).factorial : ℕ) : ℂ) =
          ((2 ^ (b + 2) * (b + 2).factorial : ℕ) : ℂ) := by
        rw [show (2 * ((b + 2 : ℕ) : ℂ)) = ((2 * (b + 2) : ℕ) : ℂ) by push_cast; ring,
          ← Nat.cast_mul]
        congr 1
        rw [pow_succ _ (b + 1), Nat.factorial_succ (b + 1)]
        ring
      exact hnat

private lemma lap_pow_X2_mul_of_D2_zero :
    ∀ m a : ℕ, ∀ F : MvPowerSeries (Fin 4) ℂ,
      a < 2 * m → IsIso01 F → IsIso23 F → pderiv (R := ℂ) 2 F = 0 →
      (fpsLaplacian^[m]) (X 2 ^ a * F) = 0 := by
  intro m
  induction m with
  | zero =>
    intro a _ ha _ _ _
    omega
  | succ m ih =>
    intro a F ham h01 h23 hD2
    rcases a with _ | _ | b
    · rw [Function.iterate_succ_apply, fpsLaplacian_X2_pow_mul_zero F h01 h23,
        linearMap_iterate_zero]
    · rw [Function.iterate_succ_apply, pow_one, fpsLaplacian_X2_mul F h01 h23, hD2, smul_zero,
        linearMap_iterate_zero]
    · rw [Function.iterate_succ_apply, fpsLaplacian_X2_succ_succ_mul b F h01 h23, hD2,
        mul_zero, smul_zero, add_zero, linearMap_iterate_smul,
        ih b F (by omega) h01 h23 hD2, smul_zero]

private lemma ce52_pow_expand (N : ℕ) :
    ce52 ^ N = ∑ a ∈ Finset.range (N + 1),
      (N.choose a : ℂ) • (X 2 ^ a * (x4 ^ (2 * a) * psi52 ^ (N - a))) := by
  dsimp [ce52]
  rw [add_pow]
  refine Finset.sum_congr rfl fun a ha => ?_
  rw [Finset.mem_range] at ha
  rw [mul_pow, ← pow_mul, mul_comm 2 a]
  rw [smul_eq_C_mul, ← map_natCast C]
  ring

private lemma pderiv2_iter_x4_pow_mul (k : ℕ) (f : MvPowerSeries (Fin 4) ℂ) :
    ∀ m : ℕ, ((pderiv (R := ℂ) 2)^[m]) (x4 ^ k * f) = x4 ^ k * ((pderiv (R := ℂ) 2)^[m]) f
  | 0 => rfl
  | m + 1 => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply',
      pderiv2_iter_x4_pow_mul k f m, mvps_pderiv_mul, pderiv_pow, pderiv_x4_2, mul_zero,
      mul_zero, add_zero]

/-- `ce52` satisfies the Laplacian criterion of Hessian nilpotency (`Δ^m(ce52^m) = 0` for all `m ≥ 1`). -/
theorem ce52_laplacian_pow_self_eq_zero :
    ∀ m : ℕ, 1 ≤ m → (fpsLaplacian^[m]) (ce52 ^ m) = 0 := by
  intro m hm
  rw [ce52_pow_expand m, linearMap_iterate_sum]
  refine Finset.sum_eq_zero fun a ha => ?_
  rw [Finset.mem_range, Nat.lt_succ_iff] at ha
  rw [linearMap_iterate_smul]
  have hF01 : IsIso01 (x4 ^ (2 * a) * psi52 ^ (m - a)) :=
    isIso01_mul (isIso01_pow isIso01_x4 _) (isIso01_pow isIso01_psi52 _)
  have hF23 : IsIso23 (x4 ^ (2 * a) * psi52 ^ (m - a)) :=
    isIso23_mul (isIso23_pow isIso23_x4 _) (isIso23_pow isIso23_psi52 _)
  rcases eq_or_lt_of_le ha with rfl | hlt
  · have hD2 : pderiv (R := ℂ) 2 (x4 ^ (2 * a) * psi52 ^ (a - a)) = 0 := by
      simp only [Nat.sub_self, pow_zero, mul_one]
      rw [pderiv_pow, pderiv_x4_2, mul_zero]
    rw [lap_pow_X2_mul_of_D2_zero a a _ (by omega) hF01 hF23 hD2, smul_zero]
  · rw [lap_pow_X2_mul_eq_zero_of_lt m a _ hlt hF01 hF23, smul_zero]

/-- Exact closed formula for `Δ^m(ce52^(m+1))` for all `m ≥ 2`. -/
theorem ce52_laplacian_pow_succ_formula {m : ℕ} (hm : 2 ≤ m) :
    (fpsLaplacian^[m]) (ce52 ^ (m + 1)) =
      ((2 ^ m * (m + 1).factorial : ℕ) : ℂ) • (x4 ^ (2 * m) * ((pderiv (R := ℂ) 2)^[m]) psi52) := by
  rw [ce52_pow_expand (m + 1), linearMap_iterate_sum]
  rw [Finset.sum_eq_single m]
  · rw [linearMap_iterate_smul]
    have hF01 : IsIso01 (x4 ^ (2 * m) * psi52 ^ (m + 1 - m)) :=
      isIso01_mul (isIso01_pow isIso01_x4 _) (isIso01_pow isIso01_psi52 _)
    have hF23 : IsIso23 (x4 ^ (2 * m) * psi52 ^ (m + 1 - m)) :=
      isIso23_mul (isIso23_pow isIso23_x4 _) (isIso23_pow isIso23_psi52 _)
    rw [lap_pow_X2_mul_eq m _ hF01 hF23, show m + 1 - m = 1 by omega, pow_one,
      pderiv2_iter_x4_pow_mul, smul_smul]
    congr 1
    rw [Nat.choose_succ_self_right, Nat.factorial_succ]
    push_cast
    ring
  · intro a ha hne
    rw [Finset.mem_range, Nat.lt_succ_iff] at ha
    rw [linearMap_iterate_smul]
    have hF01 : IsIso01 (x4 ^ (2 * a) * psi52 ^ (m + 1 - a)) :=
      isIso01_mul (isIso01_pow isIso01_x4 _) (isIso01_pow isIso01_psi52 _)
    have hF23 : IsIso23 (x4 ^ (2 * a) * psi52 ^ (m + 1 - a)) :=
      isIso23_mul (isIso23_pow isIso23_x4 _) (isIso23_pow isIso23_psi52 _)
    have hcases : a < m ∨ a = m + 1 := by omega
    rcases hcases with hlt | rfl
    · rw [lap_pow_X2_mul_eq_zero_of_lt m a _ hlt hF01 hF23, smul_zero]
    · have hD2 : pderiv (R := ℂ) 2 (x4 ^ (2 * (m + 1)) * psi52 ^ (m + 1 - (m + 1))) = 0 := by
        simp only [Nat.sub_self, pow_zero, mul_one]
        rw [pderiv_pow, pderiv_x4_2, mul_zero]
      rw [lap_pow_X2_mul_of_D2_zero m (m + 1) _ (by omega) hF01 hF23 hD2, smul_zero]
  · intro hm_not
    exact absurd (Finset.mem_range.mpr (by omega)) hm_not

private lemma coeff_pderiv2_iter_single2 (m k : ℕ) (f : MvPowerSeries (Fin 4) ℂ) :
    coeff (Finsupp.single 2 k) (((pderiv (R := ℂ) 2)^[m]) f) =
      coeff (Finsupp.single 2 (k + m)) f *
        ∏ j ∈ Finset.range m, ((k + j + 1 : ℕ) : ℂ) := by
  induction m generalizing k with
  | zero => simp
  | succ m ih =>
    rw [Function.iterate_succ_apply', coeff_pderiv]
    rw [Finsupp.single_eq_same, ← Finsupp.single_add]
    rw [ih (k + 1), Finset.prod_range_succ']
    have hidx : k + 1 + m = k + (m + 1) := by omega
    rw [hidx, mul_assoc]
    congr 1
    congr 1
    · refine Finset.prod_congr rfl fun j _ => ?_
      push_cast; ring
    · push_cast; ring

private lemma pderiv2_iter_psi52_ne_zero (m : ℕ) :
    ((pderiv (R := ℂ) 2)^[m]) psi52 ≠ 0 := by
  intro h0
  have hc := congr_arg (coeff (Finsupp.single 2 3)) h0
  rw [coeff_pderiv2_iter_single2 m 3 psi52, show 3 + m = m + 3 by omega,
    coeff_psi52_single2 m, one_mul, map_zero] at hc
  have hprod : (∏ j ∈ Finset.range m, ((3 + j + 1 : ℕ) : ℂ)) ≠ 0 := by
    rw [Finset.prod_ne_zero_iff]
    intro j _
    exact Nat.cast_ne_zero.mpr (by omega)
  exact hprod hc

/-- **Open Problem 5.2 Resolution:**
`ce52` is a non-polynomial formal power series in `ℂ[[z₀, z₁, z₂, z₃]]` of order `≥ 3`
that is Hessian nilpotent (`(fpsHessian ce52)^4 = 0` and `Δ^m(ce52^m) = 0` for all `m ≥ 1`),
yet violates the Vanishing Conjecture for every `m : ℕ`: `Δ^m(ce52^(m+1)) ≠ 0`. -/
theorem powerSeries_hn_vanishing_counterexample :
    (∀ q : MvPolynomial (Fin 4) ℂ, (q : MvPowerSeries (Fin 4) ℂ) ≠ ce52) ∧
    3 ≤ ce52.order ∧
    (fpsHessian ce52) ^ 4 = 0 ∧
    (∀ m : ℕ, 1 ≤ m → (fpsLaplacian^[m]) (ce52 ^ m) = 0) ∧
    (∀ m : ℕ, (fpsLaplacian^[m]) (ce52 ^ (m + 1)) ≠ 0) := by
  refine ⟨ce52_not_polynomial, ce52_order_ge_three, ce52_hessian_pow_four,
    ce52_laplacian_pow_self_eq_zero, ?_⟩
  intro m
  rcases m with _ | _ | m'
  · -- m = 0
    simp only [Function.iterate_zero, id_eq, zero_add, pow_one]
    intro h0
    have hc := congr_arg (coeff (Finsupp.single 2 3)) h0
    rw [show Finsupp.single (2 : Fin 4) 3 = Finsupp.single 2 (0 + 3) by rfl,
      coeff_ce52_single2 0, map_zero] at hc
    exact one_ne_zero hc
  · -- m = 1
    simp only [Function.iterate_one, Nat.reduceAdd]
    have hF01_2 : IsIso01 (x4 ^ 4) := isIso01_pow isIso01_x4 4
    have hF23_2 : IsIso23 (x4 ^ 4) := isIso23_pow isIso23_x4 4
    have hF01_1 : IsIso01 (x4 ^ 2 * psi52) := isIso01_mul (isIso01_pow isIso01_x4 2) isIso01_psi52
    have hF23_1 : IsIso23 (x4 ^ 2 * psi52) := isIso23_mul (isIso23_pow isIso23_x4 2) isIso23_psi52
    have hF01_0 : IsIso01 (psi52 ^ 2) := isIso01_pow isIso01_psi52 2
    have hF23_0 : IsIso23 (psi52 ^ 2) := isIso23_pow isIso23_psi52 2
    have hexp : ce52 ^ 2 = X 2 ^ 2 * x4 ^ 4 + (2 : ℂ) • (X 2 * (x4 ^ 2 * psi52)) +
        X 2 ^ 0 * psi52 ^ 2 := by
      dsimp [ce52]; rw [smul_eq_C_mul, map_ofNat C 2]; ring
    have hlap1 : fpsLaplacian (ce52 ^ 2) =
        (2 : ℂ) • x4 ^ 4 + (4 : ℂ) • (x4 ^ 2 * pderiv (R := ℂ) 2 psi52) := by
      have hp2_term : pderiv (R := ℂ) 2 (x4 ^ 2 * psi52) = x4 ^ 2 * pderiv (R := ℂ) 2 psi52 := by
        rw [mvps_pderiv_mul, pderiv_pow, pderiv_x4_2, mul_zero, mul_zero, add_zero]
      have hlap_x2_2 := fpsLaplacian_X2_succ_succ_mul 0 (x4 ^ 4) hF01_2 hF23_2
      rw [hexp, fpsLaplacian.map_add, fpsLaplacian.map_add, fpsLaplacian.map_smul,
        fpsLaplacian_X2_pow_mul_zero _ hF01_0 hF23_0, add_zero,
        fpsLaplacian_X2_mul _ hF01_1 hF23_1, hp2_term,
        hlap_x2_2, pderiv_pow, pderiv_x4_2, mul_zero, mul_zero, smul_zero, add_zero]
      simp only [zero_add, Nat.cast_ofNat, pow_zero, one_mul]
      rw [smul_smul]
      norm_num
    intro h0
    have hc := congr_arg (coeff (Finsupp.single 0 4)) h0
    rw [hlap1, map_add, coeff_smul, coeff_smul, map_zero] at hc
    have hc1 : coeff (Finsupp.single 0 4) (x4 ^ 4) = 1 := by
      have hx4_pow : x4 ^ 4 = X 0 ^ 4 + X 1 * (4 * C Complex.I * X 0 ^ 3 +
          6 * C (Complex.I ^ 2) * X 0 ^ 2 * X 1 + 4 * C (Complex.I ^ 3) * X 0 * X 1 ^ 2 +
          C (Complex.I ^ 4) * X 1 ^ 3) := by
        dsimp [x4]; simp only [map_pow]; ring
      rw [hx4_pow, map_add, mvps_coeff_X_mul_eq_zero (i := 1) (by simp), add_zero,
        coeff_X_pow, if_pos rfl]
    have hc2 : coeff (Finsupp.single 0 4) (x4 ^ 2 * pderiv (R := ℂ) 2 psi52) = 0 := by
      have hp2_w : ∃ g : MvPowerSeries (Fin 4) ℂ, pderiv (R := ℂ) 2 psi52 = w4 * g := by
        refine ⟨3 * w4 * (1 - w4)⁻¹ + w4 ^ 2 * (1 - w4)⁻¹ ^ 2, ?_⟩
        dsimp [psi52]
        rw [mvps_pderiv_mul, pderiv_pow, pderiv_w4_2, pderiv_inv', map_sub, pderiv_one,
          zero_sub, pderiv_w4_2]
        ring
      obtain ⟨g, hg⟩ := hp2_w
      rw [hg, show x4 ^ 2 * (w4 * g) = X 2 * (x4 ^ 2 * g) + C Complex.I * (X 3 * (x4 ^ 2 * g)) by
        dsimp [w4]; ring, map_add, coeff_C_mul, mvps_coeff_X_mul_eq_zero (i := 2) (by simp),
        mvps_coeff_X_mul_eq_zero (i := 3) (by simp), mul_zero, add_zero]
    rw [hc1, hc2, mul_one, mul_zero, add_zero] at hc
    norm_num at hc
  · -- m = m' + 2 ≥ 2
    rw [ce52_laplacian_pow_succ_formula (m := m' + 2) (by omega), smul_eq_C_mul]
    have hcoeff_ne : (C (((2 ^ (m' + 2) * (m' + 2 + 1).factorial : ℕ) : ℂ)) :
        MvPowerSeries (Fin 4) ℂ) ≠ 0 := by
      intro h0
      have := congr_arg constantCoeff h0
      rw [constantCoeff_C, map_zero] at this
      have hnat : 2 ^ (m' + 2) * (m' + 2 + 1).factorial ≠ 0 :=
        mul_ne_zero (pow_ne_zero _ (by norm_num)) (Nat.factorial_ne_zero _)
      exact Nat.cast_ne_zero.mpr hnat this
    have hx_ne : x4 ≠ 0 := by
      intro h0
      have hc := congr_arg (coeff (Finsupp.single 0 1)) h0
      have h1 : coeff (Finsupp.single 0 1) x4 = 1 := by
        dsimp [x4]
        rw [map_add, coeff_C_mul, coeff_X, coeff_X, if_pos rfl, if_neg (by
          intro he
          have := congr_arg (fun d : Fin 4 →₀ ℕ => d 1) he
          simp at this), mul_zero, add_zero]
      rw [h1, map_zero] at hc
      exact one_ne_zero hc
    exact mul_ne_zero hcoeff_ne
      (mul_ne_zero (pow_ne_zero _ hx_ne) (pderiv2_iter_psi52_ne_zero (m' + 2)))

end VanishingConjectureFPSCounterexample

/-! ### Part 4: Master Packaging Theorems for ARXM-30120 -/

/-- **Combined Resolution of Open Problem 4.8(a) (`slf-prob`) of arXiv:0704.1689v2:**
(1) Every self-inverting polynomial over a characteristic-0 integral domain is Hessian nilpotent.
(2) Over `ℂ[[z₀, z₁, z₂]]`, there exists an explicit self-inverting formal power series of
    order `≥ 3` that is NOT Hessian nilpotent. -/
theorem openProblem_4_8_a :
    (∀ (R : Type) [CommRing R] [IsDomain R] [CharZero R] (n : ℕ) (P : MvPolynomial (Fin n) R),
      PolyIsSelfInverting P → (polyHessian P) ^ n = 0 ∧ PolyIsHN P) ∧
    (∃ P : MvPowerSeries (Fin 3) ℂ,
      3 ≤ P.order ∧ FpsIsSelfInverting P ∧ fpsGradSq P = 0 ∧ ¬ IsNilpotent (fpsHessian P)) :=
  ⟨fun _ _ _ _ _ P hSI => polynomial_selfInverting_isHN P hSI,
   ce48, powerSeries_selfInverting_not_isHN.1, powerSeries_selfInverting_not_isHN.2.2.2.1,
   powerSeries_selfInverting_not_isHN.2.2.1, powerSeries_selfInverting_not_isHN.2.2.2.2.2.2⟩

/-- **Resolution of Open Problem 5.2 (`pVC-prob`) of arXiv:0704.1689v2:**
There exists an explicit non-polynomial formal power series `P ∈ ℂ[[z₀, z₁, z₂, z₃]]` of
order `≥ 3` that is Hessian nilpotent (`(fpsHessian P)^4 = 0` and `∀ m ≥ 1, Δ^m(P^m) = 0`),
yet fails the Vanishing Conjecture for every `m : ℕ`: `Δ^m(P^(m+1)) ≠ 0`. -/
theorem openProblem_5_2 :
    ∃ P : MvPowerSeries (Fin 4) ℂ,
      (∀ q : MvPolynomial (Fin 4) ℂ, (q : MvPowerSeries (Fin 4) ℂ) ≠ P) ∧
      3 ≤ P.order ∧
      (fpsHessian P) ^ 4 = 0 ∧
      (∀ m : ℕ, 1 ≤ m → (fpsLaplacian^[m]) (P ^ m) = 0) ∧
      (∀ m : ℕ, (fpsLaplacian^[m]) (P ^ (m + 1)) ≠ 0) :=
  ⟨ce52, powerSeries_hn_vanishing_counterexample⟩

#print axioms polynomial_selfInverting_isHN
#print axioms powerSeries_selfInverting_not_isHN
#print axioms powerSeries_hn_vanishing_counterexample
#print axioms openProblem_4_8_a
#print axioms openProblem_5_2

end HessianNilpotent
