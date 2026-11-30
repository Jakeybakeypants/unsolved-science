/-
Barker sequences: a kernel-checked classification of all lengths up to 22.

WHAT IS PROVED (Lean 4 + Mathlib, no `sorry`, no `native_decide`, axioms: propext,
Classical.choice, Quot.sound only):

* `BarkerSmall.exists_barker_iff`: for every `n ≤ 22`, a Barker sequence of length `n`
  exists if and only if `n ∈ {0, 1, 2, 3, 4, 5, 7, 11, 13}`.
* `BarkerSmall.no_barker_14_to_22`: a Barker sequence has length `≤ 13` or `> 22`.

The definitions `aperiodicAutocorrelation` and `IsBarkerSequence` are copied verbatim from
google-deepmind/formal-conjectures, `FormalConjectures/Arxiv/2104.00502/BarkerSequence.lean`
(Apache-2.0), so the statements are about the same predicate as `barker_conjecture` there.

STATUS / HONESTY NOTE.  This is a formalisation of known classical small cases, not new
mathematics.  Odd lengths > 13 were excluded by Turyn and Storer (1961); the small even
lengths 6, 8, 10, 12, 14, 18, 20, 22 are excluded by the classical fact that an even-length
Barker sequence of length n > 2 gives a circulant Hadamard matrix (so n = 4u^2), and n = 16 by
Turyn (1965).  The proof here does not use those arguments: it is an exhaustive search checked
by the Lean kernel (`decide +kernel`), organised outside-in so that the autocorrelation at
shift n - t is tested as soon as the first t and last t entries are fixed.

METHOD.  `search j r fr b` enumerates the first/last entries in pairs; `outerBad` prunes a
branch when the autocorrelation at shift `n - t` (which only involves the outer `t` pairs)
is outside [-1, 1]; at the leaves `violates` checks every shift.  `search_sound` proves that
`search J r [] [] = true` implies there is no Barker sequence of length `2 * J + r`.
-/
import Mathlib.Algebra.Order.Ring.Abs
import Mathlib.Algebra.Order.Ring.Int
import Mathlib.Tactic.IntervalCases

namespace BarkerSmall


/-- The aperiodic autocorrelation `C_k(a) = ∑ i, a i * a (i + k)`. -/
def aperiodicAutocorrelation (a : List ℤ) (k : ℕ) : ℤ :=
  (List.zipWith (· * ·) a (a.drop k)).sum

/-- A Barker sequence has `±1` entries and nontrivial aperiodic autocorrelations of
magnitude at most one. -/
def IsBarkerSequence (a : List ℤ) : Prop :=
  (∀ x ∈ a, x = 1 ∨ x = -1) ∧
    ∀ k : ℕ, 0 < k → k < a.length → |aperiodicAutocorrelation a k| ≤ 1

/-- Boolean test `-1 ≤ c ≤ 1`. -/
def inRange (c : ℤ) : Bool := decide (-1 ≤ c) && decide (c ≤ 1)

/-- `true` iff some nontrivial aperiodic autocorrelation lies outside `[-1, 1]`. -/
def violates (a : List ℤ) : Bool :=
  (List.range a.length).any fun k => k != 0 && !inRange (aperiodicAutocorrelation a k)

/-- `allSigns d p = true` iff `p` holds for every `±1` list of length `d`. -/
def allSigns : ℕ → (List ℤ → Bool) → Bool
  | 0, p => p []
  | d + 1, p => allSigns d (fun l => p (1 :: l)) && allSigns d (fun l => p (-1 :: l))

theorem allSigns_sound : ∀ (d : ℕ) (p : List ℤ → Bool), allSigns d p = true →
    ∀ l : List ℤ, l.length = d → (∀ x ∈ l, x = 1 ∨ x = -1) → p l = true
  | 0, p, h, l, hl, _ => by
      have : l = [] := List.length_eq_zero_iff.mp hl
      subst this; simpa [allSigns] using h
  | d + 1, p, h, l, hl, hs => by
      match l, hl, hs with
      | x :: l', hl, hs =>
        simp only [allSigns, Bool.and_eq_true] at h
        have hx := hs x (by simp)
        have hl' : l'.length = d := by simpa using hl
        have hs' : ∀ y ∈ l', y = 1 ∨ y = -1 := fun y hy => hs y (by simp [hy])
        rcases hx with rfl | rfl
        · exact allSigns_sound d _ h.1 l' hl' hs'
        · exact allSigns_sound d _ h.2 l' hl' hs'

theorem violates_eq_false_iff (a : List ℤ) :
    violates a = false ↔ ∀ k : ℕ, 0 < k → k < a.length → |aperiodicAutocorrelation a k| ≤ 1 := by
  simp only [violates, List.any_eq_false, List.mem_range, inRange, abs_le]
  constructor
  · intro h k hk0 hk
    have := h k hk
    simp only [Bool.and_eq_true, bne_iff_ne, ne_eq, Bool.not_eq_true', not_and,
      Bool.not_eq_false, decide_eq_true_eq] at this
    exact this (by omega)
  · intro h k hk
    by_cases hk0 : k = 0
    · simp [hk0]
    · have := h k (by omega) hk
      simp [this.1, this.2]


/-- Outer test at depth `t = fr.length = b.length`: the autocorrelation at shift `n - t`
only involves the first `t` entries (`fr`, stored reversed) and the last `t` entries (`b`). -/
def outerBad (fr b : List ℤ) : Bool := !inRange (List.zipWith (· * ·) fr.reverse b).sum

/-- Outside-in exhaustive search with pruning.  `search j r fr b = true` certifies that no
`±1` list of the form `fr.reverse ++ u ++ b` with `u.length = 2 * j + r` is a Barker sequence. -/
def search : ℕ → ℕ → List ℤ → List ℤ → Bool
  | 0, r, fr, b => allSigns r (fun mid => violates (fr.reverse ++ mid ++ b))
  | j + 1, r, fr, b =>
      (outerBad (1 :: fr) (1 :: b) || search j r (1 :: fr) (1 :: b)) &&
      (outerBad (1 :: fr) (-1 :: b) || search j r (1 :: fr) (-1 :: b)) &&
      (outerBad (-1 :: fr) (1 :: b) || search j r (-1 :: fr) (1 :: b)) &&
      (outerBad (-1 :: fr) (-1 :: b) || search j r (-1 :: fr) (-1 :: b))

theorem zipWith_append_left (f : ℤ → ℤ → ℤ) : ∀ (l₁ l₂ l₃ : List ℤ), l₃.length ≤ l₁.length →
    List.zipWith f (l₁ ++ l₂) l₃ = List.zipWith f l₁ l₃
  | [], l₂, l₃, h => by
      have : l₃ = [] := List.length_eq_zero_iff.mp (by simpa using h)
      subst this; simp
  | x :: l₁, l₂, [], _ => by simp
  | x :: l₁, l₂, y :: l₃, h => by
      simp only [List.cons_append, List.zipWith_cons_cons, List.cons.injEq, true_and]
      exact zipWith_append_left f l₁ l₂ l₃ (by simpa using h)

theorem not_barker_of_outerBad (fr u b : List ℤ) (hlen : fr.length = b.length)
    (hpos : 0 < b.length) (h : outerBad fr b = true) :
    ¬ IsBarkerSequence (fr.reverse ++ u ++ b) := by
  rintro ⟨_, hb⟩
  have hk := hb (fr.length + u.length) (by omega) (by simp; omega)
  have hdrop : (fr.reverse ++ u ++ b).drop (fr.length + u.length) = b := by
    have h1 : fr.length + u.length = (fr.reverse ++ u).length := by simp
    rw [h1, List.drop_left]
  have hz : List.zipWith (· * ·) (fr.reverse ++ u ++ b) b = List.zipWith (· * ·) fr.reverse b := by
    rw [List.append_assoc]
    exact zipWith_append_left _ _ _ _ (by simp [hlen])
  unfold aperiodicAutocorrelation at hk
  rw [hdrop, hz] at hk
  have h2 := abs_le.mp hk
  simp [outerBad, inRange, h2.1, h2.2] at h

theorem search_sound : ∀ (j r : ℕ) (fr b : List ℤ), fr.length = b.length →
    search j r fr b = true → ∀ u : List ℤ, u.length = 2 * j + r →
      (∀ x ∈ u, x = 1 ∨ x = -1) → ¬ IsBarkerSequence (fr.reverse ++ u ++ b)
  | 0, r, fr, b, _, h, u, hu, hs => by
      have hv := allSigns_sound r _ h u (by simpa using hu) hs
      intro hB
      have hf := (violates_eq_false_iff _).mpr hB.2
      rw [hf] at hv
      exact Bool.false_ne_true hv
  | j + 1, r, fr, b, hlen, h, u, hu, hs => by
      obtain ⟨x, t, rfl⟩ : ∃ x t, u = x :: t := by
        cases u with
        | nil => simp at hu; omega
        | cons x t => exact ⟨x, t, rfl⟩
      obtain ⟨u', y, rfl⟩ : ∃ u' y, t = u' ++ [y] :=
        ⟨t.dropLast, t.getLast (by rintro rfl; simp at hu; omega),
          (List.dropLast_concat_getLast _).symm⟩
      have hx : x = 1 ∨ x = -1 := hs x (by simp)
      have hy : y = 1 ∨ y = -1 := hs y (by simp)
      have hu' : u'.length = 2 * j + r := by simp at hu; omega
      have hs' : ∀ z ∈ u', z = 1 ∨ z = -1 := fun z hz => hs z (by simp [hz])
      have hre : fr.reverse ++ (x :: (u' ++ [y])) ++ b = (x :: fr).reverse ++ u' ++ (y :: b) := by
        simp
      rw [hre]
      have hlen' : (x :: fr).length = (y :: b).length := by simp [hlen]
      simp only [search, Bool.and_eq_true, Bool.or_eq_true] at h
      obtain ⟨⟨⟨h1, h2⟩, h3⟩, h4⟩ := h
      have key : (outerBad (x :: fr) (y :: b) = true ∨ search j r (x :: fr) (y :: b) = true) →
          ¬ IsBarkerSequence ((x :: fr).reverse ++ u' ++ (y :: b)) := by
        rintro (hh | hh)
        · exact not_barker_of_outerBad _ _ _ hlen' (by simp) hh
        · exact search_sound j r _ _ hlen' hh u' hu' hs'
      rcases hx with rfl | rfl <;> rcases hy with rfl | rfl
      · exact key h1
      · exact key h2
      · exact key h3
      · exact key h4

theorem no_barker_of_search (J r : ℕ) (h : search J r [] [] = true) (a : List ℤ)
    (ha : IsBarkerSequence a) : a.length ≠ 2 * J + r := by
  intro hn
  have h1 := search_sound J r [] [] rfl h a hn ha.1
  simp only [List.reverse_nil, List.nil_append, List.append_nil] at h1
  exact h1 ha

/-! ### Kernel-checked searches, one per excluded length -/

theorem search6 : search 3 0 [] [] = true := by decide +kernel
theorem search8 : search 4 0 [] [] = true := by decide +kernel
theorem search9 : search 4 1 [] [] = true := by decide +kernel
theorem search10 : search 5 0 [] [] = true := by decide +kernel
theorem search12 : search 6 0 [] [] = true := by decide +kernel
theorem search14 : search 7 0 [] [] = true := by decide +kernel
theorem search15 : search 7 1 [] [] = true := by decide +kernel
theorem search16 : search 8 0 [] [] = true := by decide +kernel
theorem search17 : search 8 1 [] [] = true := by decide +kernel
theorem search18 : search 9 0 [] [] = true := by decide +kernel
theorem search19 : search 9 1 [] [] = true := by decide +kernel
theorem search20 : search 10 0 [] [] = true := by decide +kernel
theorem search21 : search 10 1 [] [] = true := by decide +kernel
theorem search22 : search 11 0 [] [] = true := by decide +kernel

/-! ### Witnesses for the lengths that do occur -/

theorem isBarker_of_violates_false (a : List ℤ) (h1 : ∀ x ∈ a, x = 1 ∨ x = -1)
    (h2 : violates a = false) : IsBarkerSequence a :=
  ⟨h1, (violates_eq_false_iff a).mp h2⟩

theorem barker0 : IsBarkerSequence ([] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)
theorem barker1 : IsBarkerSequence ([1] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)
theorem barker2 : IsBarkerSequence ([1, 1] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)
theorem barker3 : IsBarkerSequence ([1, 1, -1] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)
theorem barker4 : IsBarkerSequence ([1, 1, -1, 1] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)
theorem barker5 : IsBarkerSequence ([1, 1, 1, -1, 1] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)
theorem barker7 : IsBarkerSequence ([1, 1, 1, -1, -1, 1, -1] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)
theorem barker11 : IsBarkerSequence ([1, 1, 1, -1, -1, -1, 1, -1, -1, 1, -1] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)
theorem barker13 : IsBarkerSequence ([1, 1, 1, 1, 1, -1, -1, 1, 1, -1, 1, -1, 1] : List ℤ) :=
  isBarker_of_violates_false _ (by decide) (by decide +kernel)

/-! ### Main statements -/

/-- A Barker sequence of length at most 22 has length in `{0, 1, 2, 3, 4, 5, 7, 11, 13}`. -/
theorem barker_length_mem (a : List ℤ) (ha : IsBarkerSequence a) (hN : a.length ≤ 22) :
    a.length ∈ [0, 1, 2, 3, 4, 5, 7, 11, 13] := by
  have h6 := no_barker_of_search 3 0 search6 a ha
  have h8 := no_barker_of_search 4 0 search8 a ha
  have h9 := no_barker_of_search 4 1 search9 a ha
  have h10 := no_barker_of_search 5 0 search10 a ha
  have h12 := no_barker_of_search 6 0 search12 a ha
  have h14 := no_barker_of_search 7 0 search14 a ha
  have h15 := no_barker_of_search 7 1 search15 a ha
  have h16 := no_barker_of_search 8 0 search16 a ha
  have h17 := no_barker_of_search 8 1 search17 a ha
  have h18 := no_barker_of_search 9 0 search18 a ha
  have h19 := no_barker_of_search 9 1 search19 a ha
  have h20 := no_barker_of_search 10 0 search20 a ha
  have h21 := no_barker_of_search 10 1 search21 a ha
  have h22 := no_barker_of_search 11 0 search22 a ha
  simp only [List.mem_cons, List.not_mem_nil, or_false]
  omega

/-- **No Barker sequence has length between 14 and 22.** -/
theorem no_barker_14_to_22 (a : List ℤ) (ha : IsBarkerSequence a) :
    a.length ≤ 13 ∨ 22 < a.length := by
  by_contra h
  have h1 := barker_length_mem a ha (by omega)
  simp only [List.mem_cons, List.not_mem_nil, or_false] at h1
  omega

/-- **Classification of Barker lengths up to 22.** For `n ≤ 22` a Barker sequence of length
`n` exists exactly when `n ∈ {0, 1, 2, 3, 4, 5, 7, 11, 13}`. -/
theorem exists_barker_iff (n : ℕ) (hn : n ≤ 22) :
    (∃ a : List ℤ, IsBarkerSequence a ∧ a.length = n) ↔ n ∈ [0, 1, 2, 3, 4, 5, 7, 11, 13] := by
  constructor
  · rintro ⟨a, ha, rfl⟩
    exact barker_length_mem a ha hn
  · intro h
    simp only [List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
    · exact ⟨_, barker0, rfl⟩
    · exact ⟨_, barker1, rfl⟩
    · exact ⟨_, barker2, rfl⟩
    · exact ⟨_, barker3, rfl⟩
    · exact ⟨_, barker4, rfl⟩
    · exact ⟨_, barker5, rfl⟩
    · exact ⟨_, barker7, rfl⟩
    · exact ⟨_, barker11, rfl⟩
    · exact ⟨_, barker13, rfl⟩

end BarkerSmall
