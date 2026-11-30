/-
Lonely runner conjecture: the cases of at most three runners, with arbitrary real speeds.

WHAT IS PROVED (Lean 4 + Mathlib; no `sorry`, no `native_decide`; axioms: propext,
Classical.choice, Quot.sound only):

* `LonelyRunnerSmall.lonely_runner_le_three`: the statement `lonely_runner_conjecture` of
  google-deepmind/formal-conjectures (`FormalConjectures/Wikipedia/LonelyRunnerConjecture.lean`,
  Apache-2.0), copied verbatim, under the extra hypothesis `n ≤ 3`.  In words: if `n ≤ 3`
  runners with pairwise distinct constant real speeds start together on a circular track of
  length 1, then for each runner there is a time `t ≥ 0` at which every other runner is at
  circular distance at least `1 / n` from that runner.
* `LonelyRunnerSmall.key`: for nonzero reals `a`, `b` there is `t ≥ 0` such that both `t * a` and
  `t * b` are at distance at least `1/3` from every integer (the "two moving runners" form).

STATUS / HONESTY NOTE.  This is a formalisation of the elementary small cases (up to three
runners; the first case that needed a research paper is four runners), not new mathematics.
The conjecture (Wills 1967; Cusick) is reported proved for up to 13 runners by computer-assisted
proofs: 8 runners arXiv:2509.14111, 9 runners arXiv:2512.01912, 9 and 10 runners
arXiv:2511.22427, 11 to 13 runners arXiv:2604.23906 (none of these is formalised or re-checked
here).  It is open in general.

PROOF OF `key_pos` (0 < a ≤ b).  If `b < 2a` take `t = 1/(3a)`: then `ta = 1/3` and
`tb ∈ [1/3, 2/3)`.  If `2a ≤ b < 3a` take `t = 4/(3b)`: then `tb = 4/3` and `ta ∈ (4/9, 2/3]`.
If `b ≥ 3a` let `m = ⌈b/(3a) - 1/3⌉` and `t = (m + 1/3)/b`: then `tb = m + 1/3` and, since
`b/(3a) ≤ m + 1/3 ≤ 2b/(3a)`, `ta ∈ [1/3, 2/3]`.
-/
import Mathlib.Analysis.Normed.Group.AddCircle
import Mathlib.Tactic

namespace LonelyRunnerSmall

/-- `Good c x`: `x` lies in `[m + c, m + 1 - c]` for some integer `m`. -/
def Good (c x : ℝ) : Prop := ∃ m : ℤ, (m : ℝ) + c ≤ x ∧ x ≤ m + (1 - c)

theorem Good.neg {c x : ℝ} (h : Good c x) : Good c (-x) := by
  obtain ⟨m, h1, h2⟩ := h
  refine ⟨-m - 1, ?_, ?_⟩ <;> push_cast <;> linarith

theorem Good.le_abs_sub_round {c x : ℝ} (hc : 0 < c) (h : Good c x) : c ≤ |x - round x| := by
  obtain ⟨m, h1, h2⟩ := h
  rw [abs_sub_round_eq_min]
  have hfl : ⌊x⌋ = m := Int.floor_eq_iff.mpr ⟨by linarith, by linarith⟩
  have hfr : Int.fract x = x - m := by
    rw [← hfl]
    exact (Int.self_sub_floor x).symm
  rw [hfr, le_min_iff]
  constructor <;> linarith

theorem Good.of_abs {c t x : ℝ} (h : Good c (t * |x|)) : Good c (t * x) := by
  rcases abs_cases x with ⟨hx, _⟩ | ⟨hx, _⟩
  · rwa [hx] at h
  · rw [hx] at h
    have h' := h.neg
    rwa [mul_neg, neg_neg] at h'

/-- Circular distance between two runners at time `t`. -/
theorem le_dist {c : ℝ} (hc : 0 < c) (t u v : ℝ) (h : Good c (t * (u - v))) :
    c ≤ dist ((t * u : ℝ) : UnitAddCircle) ((t * v : ℝ) : UnitAddCircle) := by
  rw [dist_eq_norm, ← AddCircle.coe_sub, UnitAddCircle.norm_eq]
  have e : t * u - t * v = t * (u - v) := by ring
  rw [e]
  exact h.le_abs_sub_round hc

theorem key_pos (a b : ℝ) (ha : 0 < a) (hab : a ≤ b) :
    ∃ t : ℝ, 0 ≤ t ∧ Good (1 / 3) (t * a) ∧ Good (1 / 3) (t * b) := by
  have hb : 0 < b := lt_of_lt_of_le ha hab
  rcases lt_or_ge b (2 * a) with h1 | h1
  · have e1 : 1 / (3 * a) * a = 1 / 3 := by field_simp
    have e2 : 1 / (3 * a) * b = b / (3 * a) := by ring
    have h3a : 0 < 3 * a := by positivity
    refine ⟨1 / (3 * a), by positivity, ⟨0, ?_, ?_⟩, ⟨0, ?_, ?_⟩⟩
    · rw [e1]; norm_num
    · rw [e1]; norm_num
    · rw [e2, le_div_iff₀ h3a]; push_cast; linarith
    · rw [e2, div_le_iff₀ h3a]; push_cast; linarith
  · rcases lt_or_ge b (3 * a) with h2 | h2
    · have e1 : 4 / (3 * b) * a = 4 * a / (3 * b) := by ring
      have e2 : 4 / (3 * b) * b = 4 / 3 := by field_simp
      have h3b : 0 < 3 * b := by positivity
      refine ⟨4 / (3 * b), by positivity, ⟨0, ?_, ?_⟩, ⟨1, ?_, ?_⟩⟩
      · rw [e1, le_div_iff₀ h3b]; push_cast; linarith
      · rw [e1, div_le_iff₀ h3b]; push_cast; linarith
      · rw [e2]; push_cast; norm_num
      · rw [e2]; push_cast; norm_num
    · have h3a : 0 < 3 * a := by positivity
      have hx0 : 1 ≤ b / (3 * a) := by rw [le_div_iff₀ h3a]; linarith
      have hbx : b = 3 * a * (b / (3 * a)) := by field_simp
      generalize b / (3 * a) = x0 at hx0 hbx
      have hm1 : x0 - 1 / 3 ≤ (⌈x0 - 1 / 3⌉ : ℝ) := Int.le_ceil _
      have hm2 : (⌈x0 - 1 / 3⌉ : ℝ) < x0 - 1 / 3 + 1 := Int.ceil_lt_add_one _
      generalize ⌈x0 - 1 / 3⌉ = m at hm1 hm2
      have hxpos : 0 < (m : ℝ) + 1 / 3 := by linarith
      have e1 : ((m : ℝ) + 1 / 3) / b * a = ((m : ℝ) + 1 / 3) * a / b := by ring
      have e2 : ((m : ℝ) + 1 / 3) / b * b = (m : ℝ) + 1 / 3 := div_mul_cancel₀ _ hb.ne'
      have k1 : a * x0 ≤ a * ((m : ℝ) + 1 / 3) :=
        mul_le_mul_of_nonneg_left (by linarith) ha.le
      have k2 : a * ((m : ℝ) + 1 / 3) ≤ a * (2 * x0) :=
        mul_le_mul_of_nonneg_left (by linarith) ha.le
      refine ⟨((m : ℝ) + 1 / 3) / b, by positivity, ⟨0, ?_, ?_⟩, ⟨m, ?_, ?_⟩⟩
      · rw [e1, le_div_iff₀ hb]; push_cast; nlinarith
      · rw [e1, div_le_iff₀ hb]; push_cast; nlinarith
      · rw [e2]
      · rw [e2]; linarith

/-- **Two moving runners.** For nonzero reals `a`, `b` there is a time `t ≥ 0` at which both
`t * a` and `t * b` are at distance at least `1/3` from the integers. -/
theorem key (a b : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) :
    ∃ t : ℝ, 0 ≤ t ∧ Good (1 / 3) (t * a) ∧ Good (1 / 3) (t * b) := by
  rcases le_total |a| |b| with h | h
  · obtain ⟨t, ht, h1, h2⟩ := key_pos |a| |b| (abs_pos.mpr ha) h
    exact ⟨t, ht, h1.of_abs, h2.of_abs⟩
  · obtain ⟨t, ht, h1, h2⟩ := key_pos |b| |a| (abs_pos.mpr hb) h
    exact ⟨t, ht, h2.of_abs, h1.of_abs⟩

/-- One moving runner: for `a ≠ 0` there is `t ≥ 0` with `t * a` at distance `1/2` from `ℤ`. -/
theorem key_one (a : ℝ) (ha : a ≠ 0) : ∃ t : ℝ, 0 ≤ t ∧ Good (1 / 2) (t * a) := by
  have hpos : 0 < |a| := abs_pos.mpr ha
  have e : 1 / (2 * |a|) * |a| = 1 / 2 := by field_simp
  refine ⟨1 / (2 * |a|), by positivity, Good.of_abs ⟨0, ?_, ?_⟩⟩
  · rw [e]; norm_num
  · rw [e]; norm_num

/-- The lonely runner statement for two runners. -/
theorem lonely_runner_two (speed : Fin 2 ↪ ℝ) (r : Fin 2) :
    ∃ t ≥ (0 : ℝ), ∀ r2 : Fin 2, r2 ≠ r →
      dist (t * speed r : UnitAddCircle) (t * speed r2) ≥ 1 / 2 := by
  have hp : ∃ p : Fin 2, p ≠ r ∧ ∀ r2 : Fin 2, r2 ≠ r → r2 = p := by
    revert r; decide
  obtain ⟨p, hp, hall⟩ := hp
  have ha : speed r - speed p ≠ 0 := sub_ne_zero.mpr (fun h => hp (speed.injective h).symm)
  obtain ⟨t, ht, h1⟩ := key_one _ ha
  refine ⟨t, ht, ?_⟩
  intro r2 hr2
  obtain rfl := hall r2 hr2
  exact le_dist (by norm_num) t _ _ h1

/-- The lonely runner statement for three runners. -/
theorem lonely_runner_three (speed : Fin 3 ↪ ℝ) (r : Fin 3) :
    ∃ t ≥ (0 : ℝ), ∀ r2 : Fin 3, r2 ≠ r →
      dist (t * speed r : UnitAddCircle) (t * speed r2) ≥ 1 / 3 := by
  have hpq : ∃ p q : Fin 3, p ≠ r ∧ q ≠ r ∧ ∀ r2 : Fin 3, r2 ≠ r → r2 = p ∨ r2 = q := by
    revert r; decide
  obtain ⟨p, q, hp, hq, hall⟩ := hpq
  have ha : speed r - speed p ≠ 0 := sub_ne_zero.mpr (fun h => hp (speed.injective h).symm)
  have hb : speed r - speed q ≠ 0 := sub_ne_zero.mpr (fun h => hq (speed.injective h).symm)
  obtain ⟨t, ht, h1, h2⟩ := key _ _ ha hb
  refine ⟨t, ht, ?_⟩
  intro r2 hr2
  rcases hall r2 hr2 with rfl | rfl
  · exact le_dist (by norm_num) t _ _ h1
  · exact le_dist (by norm_num) t _ _ h2

/-- **Lonely runner conjecture for at most three runners.**  This is the statement
`LonelyRunnerConjecture.lonely_runner_conjecture` of formal-conjectures with the extra
hypothesis `hn : n ≤ 3`. -/
theorem lonely_runner_le_three (n : ℕ) (hn : n ≤ 3)
    (speed : Fin n ↪ ℝ) (lonely : Fin n → ℝ → Prop)
    (lonely_def :
      ∀ r t, lonely r t ↔
        ∀ r2 : Fin n, r2 ≠ r →
        dist (t * speed r : UnitAddCircle) (t * speed r2) ≥ 1 / n)
    (r : Fin n) : ∃ t ≥ 0, lonely r t := by
  interval_cases n
  · exact r.elim0
  · exact ⟨0, le_rfl, (lonely_def r 0).mpr fun r2 h => absurd (Subsingleton.elim r2 r) h⟩
  · obtain ⟨t, ht, h⟩ := lonely_runner_two speed r
    refine ⟨t, ht, (lonely_def r t).mpr fun r2 hr2 => ?_⟩
    have := h r2 hr2
    norm_num at this ⊢
    exact this
  · obtain ⟨t, ht, h⟩ := lonely_runner_three speed r
    refine ⟨t, ht, (lonely_def r t).mpr fun r2 hr2 => ?_⟩
    have := h r2 hr2
    norm_num at this ⊢
    exact this

end LonelyRunnerSmall
