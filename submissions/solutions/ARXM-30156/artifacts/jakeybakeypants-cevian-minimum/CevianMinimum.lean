import Mathlib

/-!
# Smarandache, "Nine Solved and Nine Open Problems in Elementary Geometry" (arXiv:1003.2153)
## Open Problem 3.2, simplex reading: the inequality core

For a point `P` inside a `d`-simplex with barycentric coordinates `l i > 0`, `∑ l i = 1`
(`n = d + 1` vertices), the cevian through the vertex `A i` meets the opposite facet at `A' i`
and `PA i / PA' i = (1 - l i) / l i` (proved on paper in `proof.md`).  This file checks the
resulting optimisation problem:

* `cevian_sum_ge`      : `n * (n - 1) ≤ ∑ (1 - l i) / l i`
* `cevian_sum_eq_iff`  : equality iff every `l i = 1 / n` (the centroid)
* `cevian_prod_ge`     : `(n - 1) ^ n ≤ ∏ (1 - l i) / l i`
* `cevian_prod_eq_iff` : for `n ≥ 3`, equality iff every `l i = 1 / n`
* `chord_ratio_mul_ge_one_core` : the norm inequality behind the centrally symmetric case
  (Theorem C of `proof.md`).
-/

open Finset

namespace SmarandacheCevian

variable {ι : Type*} [Fintype ι]

/-- Tangent-line bound: `(1 - x)/x ≥ 2n - 1 - n² x` for `x > 0`. -/
lemma term_ge (n x : ℝ) (hx : 0 < x) : 2 * n - 1 - n ^ 2 * x ≤ (1 - x) / x := by
  rw [le_div_iff₀ hx]
  nlinarith [sq_nonneg (n * x - 1)]

lemma term_eq (n x : ℝ) (hx : 0 < x) (h : (1 - x) / x = 2 * n - 1 - n ^ 2 * x) :
    n * x = 1 := by
  rw [div_eq_iff hx.ne'] at h
  have : (n * x - 1) ^ 2 = 0 := by nlinarith
  have := pow_eq_zero_iff (two_ne_zero) |>.mp this
  linarith

/-- **Sum bound.** `E ≥ n (n - 1)`. -/
theorem cevian_sum_ge (l : ι → ℝ) (hpos : ∀ i, 0 < l i) (hsum : ∑ i, l i = 1) :
    (Fintype.card ι : ℝ) * (Fintype.card ι - 1) ≤ ∑ i, (1 - l i) / l i := by
  set n : ℝ := (Fintype.card ι : ℝ) with hn
  have h1 : ∑ i : ι, (2 * n - 1 - n ^ 2 * l i) = n * (n - 1) := by
    rw [Finset.sum_sub_distrib, ← Finset.mul_sum, hsum, Finset.sum_const, Finset.card_univ,
      nsmul_eq_mul]
    ring
  rw [← h1]
  exact Finset.sum_le_sum fun i _ => term_ge n (l i) (hpos i)

/-- **Sum bound, equality case.** `E = n (n - 1)` exactly at the centroid. -/
theorem cevian_sum_eq_iff (l : ι → ℝ) (hpos : ∀ i, 0 < l i) (hsum : ∑ i, l i = 1) :
    ∑ i, (1 - l i) / l i = (Fintype.card ι : ℝ) * (Fintype.card ι - 1) ↔
      ∀ i, l i = 1 / (Fintype.card ι : ℝ) := by
  set n : ℝ := (Fintype.card ι : ℝ) with hn
  have h1 : ∑ i : ι, (2 * n - 1 - n ^ 2 * l i) = n * (n - 1) := by
    rw [Finset.sum_sub_distrib, ← Finset.mul_sum, hsum, Finset.sum_const, Finset.card_univ,
      nsmul_eq_mul]
    ring
  constructor
  · intro h i
    have h2 : ∑ i : ι, ((1 - l i) / l i - (2 * n - 1 - n ^ 2 * l i)) = 0 := by
      rw [Finset.sum_sub_distrib, h, h1, sub_self]
    have h3 := (Finset.sum_eq_zero_iff_of_nonneg
      (fun i _ => sub_nonneg.mpr (term_ge n (l i) (hpos i)))).mp h2 i (Finset.mem_univ i)
    have h4 := term_eq n (l i) (hpos i) (sub_eq_zero.mp h3)
    have hn0 : n ≠ 0 := by
      rintro h0
      rw [h0, zero_mul] at h4
      exact zero_ne_one h4
    field_simp
    linarith
  · intro h
    have hne : Nonempty ι := by
      by_contra hc
      rw [not_nonempty_iff] at hc
      simp at hsum
    have hn0 : n ≠ 0 := by
      rw [hn]
      exact_mod_cast Fintype.card_ne_zero
    have : ∀ i : ι, (1 - l i) / l i = n - 1 := by
      intro i
      rw [h i]
      field_simp
    rw [Finset.sum_congr rfl fun i _ => this i, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]

variable [DecidableEq ι]

/-- `(x ^ (1/d)) ^ n = x ^ (1/d) * x` when `d = n - 1 > 0`. -/
lemma root_pow (n : ℕ) (hn : 2 ≤ n) (x : ℝ) (hx : 0 < x) :
    (x ^ (1 / ((n : ℝ) - 1))) ^ n = x ^ (1 / ((n : ℝ) - 1)) * x := by
  have hd0 : (0 : ℝ) < (n : ℝ) - 1 := by
    have : (2 : ℝ) ≤ (n : ℝ) := by exact_mod_cast hn
    linarith
  have hcast : ((n - 1 : ℕ) : ℝ) = (n : ℝ) - 1 := by
    rw [Nat.cast_sub (by omega), Nat.cast_one]
  have hone : 1 / ((n : ℝ) - 1) * ((n : ℝ) - 1) = 1 := by field_simp
  have h1 : (x ^ (1 / ((n : ℝ) - 1))) ^ (n - 1) = x := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul hx.le, hcast, hone, Real.rpow_one]
  have h2 : (x ^ (1 / ((n : ℝ) - 1))) ^ n = (x ^ (1 / ((n : ℝ) - 1))) ^ (n - 1 + 1) := by
    congr 1
    omega
  rw [h2, pow_succ', h1]

lemma weight_sum (hcard : 2 ≤ Fintype.card ι) (i : ι) :
    ∑ _j ∈ univ.erase i, (1 / ((Fintype.card ι : ℝ) - 1)) = 1 := by
  have hd0 : (0 : ℝ) < (Fintype.card ι : ℝ) - 1 := by
    have : (2 : ℝ) ≤ (Fintype.card ι : ℝ) := by exact_mod_cast hcard
    linarith
  rw [Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ i), Finset.card_univ,
    nsmul_eq_mul, Nat.cast_sub (by omega), Nat.cast_one]
  exact mul_one_div_cancel hd0.ne'

lemma erase_sum (l : ι → ℝ) (hsum : ∑ i, l i = 1) (i : ι) :
    ∑ j ∈ univ.erase i, (1 / ((Fintype.card ι : ℝ) - 1)) * l j
      = (1 - l i) / ((Fintype.card ι : ℝ) - 1) := by
  rw [← Finset.mul_sum, Finset.sum_erase_eq_sub (Finset.mem_univ i), hsum]
  ring

lemma erase_prod (l : ι → ℝ) (hpos : ∀ i, 0 < l i) (i : ι) :
    ∏ j ∈ univ.erase i, l j ^ (1 / ((Fintype.card ι : ℝ) - 1))
      = (∏ j, l j ^ (1 / ((Fintype.card ι : ℝ) - 1))) / l i ^ (1 / ((Fintype.card ι : ℝ) - 1)) := by
  rw [eq_div_iff (Real.rpow_pos_of_pos (hpos i) _).ne', mul_comm]
  exact Finset.mul_prod_erase univ (fun j => l j ^ (1 / ((Fintype.card ι : ℝ) - 1)))
    (Finset.mem_univ i)

/-- AM-GM on the other `n - 1` coordinates, in the form used below:
with `g j = l j ^ (1/(n-1))` and `G = ∏ g j`, `(n - 1) * G / g i ^ n ≤ (1 - l i) / l i`. -/
lemma term_prod_ge (l : ι → ℝ) (hpos : ∀ i, 0 < l i) (hsum : ∑ i, l i = 1)
    (hcard : 2 ≤ Fintype.card ι) (i : ι) :
    ((Fintype.card ι : ℝ) - 1) * (∏ j, l j ^ (1 / ((Fintype.card ι : ℝ) - 1)))
        / (l i ^ (1 / ((Fintype.card ι : ℝ) - 1))) ^ Fintype.card ι
      ≤ (1 - l i) / l i := by
  have hd0 : (0 : ℝ) < (Fintype.card ι : ℝ) - 1 := by
    have : (2 : ℝ) ≤ (Fintype.card ι : ℝ) := by exact_mod_cast hcard
    linarith
  have hgi := Real.rpow_pos_of_pos (hpos i) (1 / ((Fintype.card ι : ℝ) - 1))
  have amgm := Real.geom_mean_le_arith_mean_weighted (univ.erase i)
    (fun _ => 1 / ((Fintype.card ι : ℝ) - 1)) l
    (fun _ _ => by positivity) (weight_sum hcard i) (fun j _ => (hpos j).le)
  rw [erase_sum l hsum i, erase_prod l hpos i, div_le_div_iff₀ hgi hd0] at amgm
  rw [root_pow _ hcard _ (hpos i), div_le_div_iff₀ (mul_pos hgi (hpos i)) (hpos i)]
  nlinarith [hpos i, hgi, mul_le_mul_of_nonneg_right amgm (hpos i).le]

omit [DecidableEq ι] in
lemma prod_lower (l : ι → ℝ) (hpos : ∀ i, 0 < l i) :
    ∏ i, (((Fintype.card ι : ℝ) - 1) * (∏ j, l j ^ (1 / ((Fintype.card ι : ℝ) - 1)))
        / (l i ^ (1 / ((Fintype.card ι : ℝ) - 1))) ^ Fintype.card ι)
      = ((Fintype.card ι : ℝ) - 1) ^ Fintype.card ι := by
  have hG : (∏ j, l j ^ (1 / ((Fintype.card ι : ℝ) - 1))) ≠ 0 :=
    (Finset.prod_pos fun j _ => Real.rpow_pos_of_pos (hpos j) _).ne'
  rw [Finset.prod_div_distrib, Finset.prod_const, Finset.card_univ, Finset.prod_pow, mul_pow]
  field_simp

/-- **Product bound.** `F ≥ (n - 1) ^ n`. -/
theorem cevian_prod_ge (l : ι → ℝ) (hpos : ∀ i, 0 < l i) (hsum : ∑ i, l i = 1) :
    ((Fintype.card ι : ℝ) - 1) ^ Fintype.card ι ≤ ∏ i, (1 - l i) / l i := by
  have hle : ∀ i, l i ≤ 1 := fun i => by
    rw [← hsum]
    exact Finset.single_le_sum (fun j _ => (hpos j).le) (Finset.mem_univ i)
  by_cases hcard : 2 ≤ Fintype.card ι
  · rw [← prod_lower l hpos]
    refine Finset.prod_le_prod₀ (fun i _ => ?_) (fun i _ => term_prod_ge l hpos hsum hcard i)
    have hd0 : (0 : ℝ) ≤ (Fintype.card ι : ℝ) - 1 := by
      have : (2 : ℝ) ≤ (Fintype.card ι : ℝ) := by exact_mod_cast hcard
      linarith
    have := fun j => Real.rpow_pos_of_pos (hpos j) (1 / ((Fintype.card ι : ℝ) - 1))
    have hG := Finset.prod_pos (s := univ) fun j _ => this j
    exact div_nonneg (mul_nonneg hd0 hG.le) (pow_pos (this i) _).le
  · have hne : Nonempty ι := by
      by_contra hc
      rw [not_nonempty_iff] at hc
      simp at hsum
    have h1 : Fintype.card ι = 1 := by
      have := Fintype.card_pos (α := ι)
      omega
    rw [h1]
    simp only [Nat.cast_one, sub_self, pow_one]
    exact Finset.prod_nonneg fun i _ => div_nonneg (by linarith [hle i]) (hpos i).le

omit [DecidableEq ι] in
/-- At the centroid the product equals `(n - 1) ^ n`. -/
theorem cevian_prod_centroid (l : ι → ℝ) (h : ∀ i, l i = 1 / (Fintype.card ι : ℝ))
    (hsum : ∑ i, l i = 1) :
    ∏ i, (1 - l i) / l i = ((Fintype.card ι : ℝ) - 1) ^ Fintype.card ι := by
  have hne : Nonempty ι := by
    by_contra hc
    rw [not_nonempty_iff] at hc
    simp at hsum
  have hn0 : (Fintype.card ι : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  have : ∀ i : ι, (1 - l i) / l i = (Fintype.card ι : ℝ) - 1 := by
    intro i
    rw [h i]
    field_simp
  rw [Finset.prod_congr rfl fun i _ => this i, Finset.prod_const, Finset.card_univ]

/-- **Product bound, equality case** (at least three vertices, i.e. dimension `d ≥ 2`).
For `n = 2` the product is identically `1`, so the restriction is necessary. -/
theorem cevian_prod_eq_iff (l : ι → ℝ) (hpos : ∀ i, 0 < l i) (hsum : ∑ i, l i = 1)
    (hcard : 3 ≤ Fintype.card ι) :
    ∏ i, (1 - l i) / l i = ((Fintype.card ι : ℝ) - 1) ^ Fintype.card ι ↔
      ∀ i, l i = 1 / (Fintype.card ι : ℝ) := by
  refine ⟨fun h => ?_, fun h => cevian_prod_centroid l h hsum⟩
  have hcard2 : 2 ≤ Fintype.card ι := by omega
  have hd0 : (0 : ℝ) < (Fintype.card ι : ℝ) - 1 := by
    have : (3 : ℝ) ≤ (Fintype.card ι : ℝ) := by exact_mod_cast hcard
    linarith
  have hg : ∀ j, 0 < l j ^ (1 / ((Fintype.card ι : ℝ) - 1)) :=
    fun j => Real.rpow_pos_of_pos (hpos j) _
  have hG := Finset.prod_pos (s := univ) fun j _ => hg j
  -- every termwise inequality is an equality
  have hterm : ∀ i, ((Fintype.card ι : ℝ) - 1) * (∏ j, l j ^ (1 / ((Fintype.card ι : ℝ) - 1)))
      / (l i ^ (1 / ((Fintype.card ι : ℝ) - 1))) ^ Fintype.card ι = (1 - l i) / l i := by
    intro i
    by_contra hne
    have hlt := lt_of_le_of_ne (term_prod_ge l hpos hsum hcard2 i) hne
    have := Finset.prod_lt_prod₀ (s := univ)
      (f := fun i => ((Fintype.card ι : ℝ) - 1) * (∏ j, l j ^ (1 / ((Fintype.card ι : ℝ) - 1)))
        / (l i ^ (1 / ((Fintype.card ι : ℝ) - 1))) ^ Fintype.card ι)
      (g := fun i => (1 - l i) / l i)
      (fun i _ => div_pos (mul_pos hd0 hG) (pow_pos (hg i) _))
      (fun i _ => term_prod_ge l hpos hsum hcard2 i) ⟨i, Finset.mem_univ i, hlt⟩
    rw [prod_lower l hpos, h] at this
    exact lt_irrefl _ this
  -- hence AM-GM on `univ.erase i` is an equality, so the other coordinates agree
  have hpair : ∀ i, ∀ j ∈ univ.erase i, ∀ k ∈ univ.erase i, l j = l k := by
    intro i
    refine (Real.geom_mean_eq_arith_mean_weighted_iff_of_pos (univ.erase i)
      (fun _ => 1 / ((Fintype.card ι : ℝ) - 1)) l
      (fun _ _ => by positivity) (weight_sum hcard2 i) (fun j _ => (hpos j).le)).mp ?_
    rw [erase_sum l hsum i, erase_prod l hpos i]
    have ht := hterm i
    rw [root_pow _ hcard2 _ (hpos i),
      div_eq_div_iff (mul_pos (hg i) (hpos i)).ne' (hpos i).ne'] at ht
    rw [div_eq_div_iff (hg i).ne' hd0.ne']
    apply mul_right_cancel₀ (hpos i).ne'
    linarith
  have hall : ∀ j k, l j = l k := by
    intro j k
    obtain ⟨i, hi⟩ : ∃ i, i ∉ ({j, k} : Finset ι) := by
      by_contra hc
      have hc' : ∀ x, x ∈ ({j, k} : Finset ι) := fun x => by
        by_contra hx
        exact hc ⟨x, hx⟩
      have h1 : (univ : Finset ι) ⊆ {j, k} := fun x _ => hc' x
      have h3 := Finset.card_le_card h1
      have h2 : ({j, k} : Finset ι).card ≤ 2 := Finset.card_le_two
      rw [Finset.card_univ] at h3
      omega
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hi
    exact hpair i j (Finset.mem_erase.mpr ⟨fun h => hi.1 h.symm, Finset.mem_univ j⟩)
      k (Finset.mem_erase.mpr ⟨fun h => hi.2 h.symm, Finset.mem_univ k⟩)
  intro i
  have h5 : ∑ j : ι, l j = Fintype.card ι * l i := by
    rw [Finset.sum_congr rfl fun j _ => hall j i, Finset.sum_const, Finset.card_univ,
      nsmul_eq_mul]
  rw [hsum] at h5
  have hn0 : (Fintype.card ι : ℝ) ≠ 0 := by
    have : (3 : ℝ) ≤ (Fintype.card ι : ℝ) := by exact_mod_cast hcard
    linarith
  field_simp
  linarith

/-- **Centrally symmetric bodies: the norm inequality behind Theorem C.**
Let `‖·‖` be the gauge of a centrally symmetric convex body `K` (its unit ball), `A` a boundary
point (`‖A‖ = 1`), and let the chords from `A` and from `-A` through `P` end at
`A' = P + s (P - A)` and `B' = P + t (P + A)` in `K`, so that `PA / PA' = 1 / s` and
`P(-A) / PB' = 1 / t`.  Then `s t ≤ 1`, i.e. the product of the two ratios is at least `1`. -/
theorem chord_ratio_mul_ge_one_core {V : Type*} [NormedAddCommGroup V] [NormedSpace ℝ V]
    (A P : V) (s t : ℝ) (hs : 0 ≤ s) (ht : 0 ≤ t) (hA : ‖A‖ = 1)
    (hA' : ‖P + s • (P - A)‖ ≤ 1) (hB' : ‖P + t • (P + A)‖ ≤ 1) :
    s * t ≤ 1 := by
  have key : (1 + t) • (P + s • (P - A)) - (1 + s) • (P + t • (P + A))
      = (-(s + t + 2 * s * t)) • A := by
    module
  have h1 : ‖(-(s + t + 2 * s * t)) • A‖ = s + t + 2 * s * t := by
    rw [norm_smul, hA, mul_one, Real.norm_eq_abs, abs_neg, abs_of_nonneg (by positivity)]
  have h2 : ‖(1 + t) • (P + s • (P - A)) - (1 + s) • (P + t • (P + A))‖
      ≤ (1 + t) * 1 + (1 + s) * 1 := by
    refine (norm_sub_le _ _).trans (add_le_add ?_ ?_)
    · rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
      exact mul_le_mul_of_nonneg_left hA' (by positivity)
    · rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
      exact mul_le_mul_of_nonneg_left hB' (by positivity)
  rw [key, h1] at h2
  linarith

end SmarandacheCevian
