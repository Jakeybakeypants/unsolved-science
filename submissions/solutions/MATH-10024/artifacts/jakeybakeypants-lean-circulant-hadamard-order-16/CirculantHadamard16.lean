/-
Circulant Hadamard matrices: there is none of order 16.

WHAT IS PROVED (Lean 4 + Mathlib; no `sorry`, no `native_decide`; axioms: propext,
Classical.choice, Quot.sound only):

* `CirculantHadamard16.no_circulant_hadamard_16`: for every `v : Fin 16 → ℝ`, the circulant
  matrix `Matrix.circulant v` is not a Hadamard matrix (entries `±1` and `Mᵀ * M = 16`).
* `CirculantHadamard16.no_perfect16`: no `±1` list of length 16 has all nontrivial periodic
  autocorrelations equal to zero.

`IsHadamard'` is copied from google-deepmind/formal-conjectures
(`FormalConjectures/Wikipedia/Hadamard.lean`, Apache-2.0), so the statement is the `n = 16`
instance of `CirculantHadamard.circulant_hadamard_conjecture` there.

STATUS / HONESTY NOTE.  This is a formalisation of a known classical case, not new
mathematics.  Order 16 is the smallest order above 4 that the elementary conditions (n even and
a perfect square) leave open; it was excluded by Turyn (1965).  A complete proof of the
conjecture, with a Lean formalisation, was published by OpenAI in September 2026
(github.com/openai/math, `lean/OAI/LinearAlgebra/CirculantHadamard/Main.lean`); that proof
was NOT re-checked here.  This file is an independent, self-contained check of one order on
this repository's pinned toolchain.

METHOD.  Write the first row as `a = f ++ g` with `f`, `g` of length 8 and fold it to
`b = f + g` (entries in `{2, 0, -2}`).  The periodic autocorrelations satisfy
`P_b(k) = P_a(k) + P_a(k + 8)`, so `b` has all nontrivial periodic autocorrelations zero.
The kernel enumerates the 3^8 candidates `b`, and for each survivor every `±1` list `f` with
`g = b - f` also `±1`, and checks that `a = f ++ g` has a nonzero autocorrelation
(`check16`, by `decide +kernel`).  `no_perfect16` turns that into the theorem.
-/
import Mathlib.LinearAlgebra.Matrix.Circulant
import Mathlib.Data.Matrix.Diagonal
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic

namespace CirculantHadamard16

/-- A square real matrix with `±1` entries and `Mᵀ * M = n` (formal-conjectures' `IsHadamard'`). -/
def IsHadamard' {n : ℕ} (M : Matrix (Fin n) (Fin n) ℝ) : Prop :=
    (∀ (i j : Fin n), M i j ∈ ({1, -1} : Finset ℝ)) ∧
    M.transpose * M = ↑n

/-- Periodic autocorrelation `P_k(l) = ∑ i, l i * l ((i + k) mod n)` of a list. -/
def pAuto (l : List ℤ) (k : ℕ) : ℤ := (List.zipWith (· * ·) l (l.rotate k)).sum

/-- `true` iff some nontrivial periodic autocorrelation is nonzero. -/
def violatesP (l : List ℤ) : Bool :=
  (List.range l.length).any fun k => k != 0 && pAuto l k != 0

theorem violatesP_eq_false_iff (l : List ℤ) :
    violatesP l = false ↔ ∀ k : ℕ, 0 < k → k < l.length → pAuto l k = 0 := by
  simp only [violatesP, List.any_eq_false, List.mem_range]
  constructor
  · intro h k hk0 hk
    have := h k hk
    simp only [Bool.and_eq_true, bne_iff_ne, ne_eq, not_and, not_not] at this
    exact this (by omega)
  · intro h k hk
    by_cases hk0 : k = 0
    · simp [hk0]
    · simp [h k (by omega) hk]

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

/-- `allTern d p = true` iff `p` holds for every list of length `d` with entries in `{2, 0, -2}`. -/
def allTern : ℕ → (List ℤ → Bool) → Bool
  | 0, p => p []
  | d + 1, p => allTern d (fun l => p (2 :: l)) && allTern d (fun l => p (0 :: l)) &&
      allTern d (fun l => p (-2 :: l))

theorem allTern_sound : ∀ (d : ℕ) (p : List ℤ → Bool), allTern d p = true →
    ∀ l : List ℤ, l.length = d → (∀ x ∈ l, x = 2 ∨ x = 0 ∨ x = -2) → p l = true
  | 0, p, h, l, hl, _ => by
      have : l = [] := List.length_eq_zero_iff.mp hl
      subst this; simpa [allTern] using h
  | d + 1, p, h, l, hl, hs => by
      match l, hl, hs with
      | x :: l', hl, hs =>
        simp only [allTern, Bool.and_eq_true] at h
        have hx := hs x (by simp)
        have hl' : l'.length = d := by simpa using hl
        have hs' : ∀ y ∈ l', y = 2 ∨ y = 0 ∨ y = -2 := fun y hy => hs y (by simp [hy])
        rcases hx with rfl | rfl | rfl
        · exact allTern_sound d _ h.1.1 l' hl' hs'
        · exact allTern_sound d _ h.1.2 l' hl' hs'
        · exact allTern_sound d _ h.2 l' hl' hs'

/-- Leaf test for a folded candidate `b`: either `b` itself has a nonzero periodic
autocorrelation, or every `±1` split `b = f + g` gives a first row `f ++ g` that has one. -/
def test16 (b : List ℤ) : Bool :=
  violatesP b || allSigns 8 (fun f =>
    !decide (∀ x ∈ List.zipWith (· - ·) b f, x = 1 ∨ x = -1) ||
      violatesP (f ++ List.zipWith (· - ·) b f))

theorem allTern_succ (d : ℕ) (p : List ℤ → Bool)
    (h1 : allTern d (fun l => p (2 :: l)) = true) (h2 : allTern d (fun l => p (0 :: l)) = true)
    (h3 : allTern d (fun l => p (-2 :: l)) = true) : allTern (d + 1) p = true := by
  simp only [allTern, h1, h2, h3, Bool.and_self]

/-! The exhaustive search, checked by the Lean kernel (`decide +kernel`).  It is split by the
first four entries of `b` into 81 independent pieces only to keep the kernel's memory use low. -/

theorem piece_pppp : allTern 4 (fun l => test16 (2 :: 2 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_pppz : allTern 4 (fun l => test16 (2 :: 2 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_pppm : allTern 4 (fun l => test16 (2 :: 2 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_ppzp : allTern 4 (fun l => test16 (2 :: 2 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_ppzz : allTern 4 (fun l => test16 (2 :: 2 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_ppzm : allTern 4 (fun l => test16 (2 :: 2 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_ppmp : allTern 4 (fun l => test16 (2 :: 2 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_ppmz : allTern 4 (fun l => test16 (2 :: 2 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_ppmm : allTern 4 (fun l => test16 (2 :: 2 :: -2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_pzpp : allTern 4 (fun l => test16 (2 :: 0 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_pzpz : allTern 4 (fun l => test16 (2 :: 0 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_pzpm : allTern 4 (fun l => test16 (2 :: 0 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_pzzp : allTern 4 (fun l => test16 (2 :: 0 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_pzzz : allTern 4 (fun l => test16 (2 :: 0 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_pzzm : allTern 4 (fun l => test16 (2 :: 0 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_pzmp : allTern 4 (fun l => test16 (2 :: 0 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_pzmz : allTern 4 (fun l => test16 (2 :: 0 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_pzmm : allTern 4 (fun l => test16 (2 :: 0 :: -2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_pmpp : allTern 4 (fun l => test16 (2 :: -2 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_pmpz : allTern 4 (fun l => test16 (2 :: -2 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_pmpm : allTern 4 (fun l => test16 (2 :: -2 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_pmzp : allTern 4 (fun l => test16 (2 :: -2 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_pmzz : allTern 4 (fun l => test16 (2 :: -2 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_pmzm : allTern 4 (fun l => test16 (2 :: -2 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_pmmp : allTern 4 (fun l => test16 (2 :: -2 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_pmmz : allTern 4 (fun l => test16 (2 :: -2 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_pmmm : allTern 4 (fun l => test16 (2 :: -2 :: -2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zppp : allTern 4 (fun l => test16 (0 :: 2 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zppz : allTern 4 (fun l => test16 (0 :: 2 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zppm : allTern 4 (fun l => test16 (0 :: 2 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zpzp : allTern 4 (fun l => test16 (0 :: 2 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zpzz : allTern 4 (fun l => test16 (0 :: 2 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zpzm : allTern 4 (fun l => test16 (0 :: 2 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zpmp : allTern 4 (fun l => test16 (0 :: 2 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zpmz : allTern 4 (fun l => test16 (0 :: 2 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zpmm : allTern 4 (fun l => test16 (0 :: 2 :: -2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zzpp : allTern 4 (fun l => test16 (0 :: 0 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zzpz : allTern 4 (fun l => test16 (0 :: 0 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zzpm : allTern 4 (fun l => test16 (0 :: 0 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zzzp : allTern 4 (fun l => test16 (0 :: 0 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zzzz : allTern 4 (fun l => test16 (0 :: 0 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zzzm : allTern 4 (fun l => test16 (0 :: 0 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zzmp : allTern 4 (fun l => test16 (0 :: 0 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zzmz : allTern 4 (fun l => test16 (0 :: 0 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zzmm : allTern 4 (fun l => test16 (0 :: 0 :: -2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zmpp : allTern 4 (fun l => test16 (0 :: -2 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zmpz : allTern 4 (fun l => test16 (0 :: -2 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zmpm : allTern 4 (fun l => test16 (0 :: -2 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zmzp : allTern 4 (fun l => test16 (0 :: -2 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zmzz : allTern 4 (fun l => test16 (0 :: -2 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zmzm : allTern 4 (fun l => test16 (0 :: -2 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_zmmp : allTern 4 (fun l => test16 (0 :: -2 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_zmmz : allTern 4 (fun l => test16 (0 :: -2 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_zmmm : allTern 4 (fun l => test16 (0 :: -2 :: -2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mppp : allTern 4 (fun l => test16 (-2 :: 2 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mppz : allTern 4 (fun l => test16 (-2 :: 2 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mppm : allTern 4 (fun l => test16 (-2 :: 2 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mpzp : allTern 4 (fun l => test16 (-2 :: 2 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mpzz : allTern 4 (fun l => test16 (-2 :: 2 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mpzm : allTern 4 (fun l => test16 (-2 :: 2 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mpmp : allTern 4 (fun l => test16 (-2 :: 2 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mpmz : allTern 4 (fun l => test16 (-2 :: 2 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mpmm : allTern 4 (fun l => test16 (-2 :: 2 :: -2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mzpp : allTern 4 (fun l => test16 (-2 :: 0 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mzpz : allTern 4 (fun l => test16 (-2 :: 0 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mzpm : allTern 4 (fun l => test16 (-2 :: 0 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mzzp : allTern 4 (fun l => test16 (-2 :: 0 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mzzz : allTern 4 (fun l => test16 (-2 :: 0 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mzzm : allTern 4 (fun l => test16 (-2 :: 0 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mzmp : allTern 4 (fun l => test16 (-2 :: 0 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mzmz : allTern 4 (fun l => test16 (-2 :: 0 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mzmm : allTern 4 (fun l => test16 (-2 :: 0 :: -2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mmpp : allTern 4 (fun l => test16 (-2 :: -2 :: 2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mmpz : allTern 4 (fun l => test16 (-2 :: -2 :: 2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mmpm : allTern 4 (fun l => test16 (-2 :: -2 :: 2 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mmzp : allTern 4 (fun l => test16 (-2 :: -2 :: 0 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mmzz : allTern 4 (fun l => test16 (-2 :: -2 :: 0 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mmzm : allTern 4 (fun l => test16 (-2 :: -2 :: 0 :: -2 :: l)) = true := by
  decide +kernel
theorem piece_mmmp : allTern 4 (fun l => test16 (-2 :: -2 :: -2 :: 2 :: l)) = true := by
  decide +kernel
theorem piece_mmmz : allTern 4 (fun l => test16 (-2 :: -2 :: -2 :: 0 :: l)) = true := by
  decide +kernel
theorem piece_mmmm : allTern 4 (fun l => test16 (-2 :: -2 :: -2 :: -2 :: l)) = true := by
  decide +kernel

/-- The exhaustive search over all `b` in `{2, 0, -2}^8`. -/
theorem check16 : allTern 8 test16 = true :=
  (allTern_succ 7 _ (allTern_succ 6 _ (allTern_succ 5 _ (allTern_succ 4 _ piece_pppp piece_pppz piece_pppm)
    (allTern_succ 4 _ piece_ppzp piece_ppzz piece_ppzm)
    (allTern_succ 4 _ piece_ppmp piece_ppmz piece_ppmm))
    (allTern_succ 5 _ (allTern_succ 4 _ piece_pzpp piece_pzpz piece_pzpm)
    (allTern_succ 4 _ piece_pzzp piece_pzzz piece_pzzm)
    (allTern_succ 4 _ piece_pzmp piece_pzmz piece_pzmm))
    (allTern_succ 5 _ (allTern_succ 4 _ piece_pmpp piece_pmpz piece_pmpm)
    (allTern_succ 4 _ piece_pmzp piece_pmzz piece_pmzm)
    (allTern_succ 4 _ piece_pmmp piece_pmmz piece_pmmm)))
    (allTern_succ 6 _ (allTern_succ 5 _ (allTern_succ 4 _ piece_zppp piece_zppz piece_zppm)
    (allTern_succ 4 _ piece_zpzp piece_zpzz piece_zpzm)
    (allTern_succ 4 _ piece_zpmp piece_zpmz piece_zpmm))
    (allTern_succ 5 _ (allTern_succ 4 _ piece_zzpp piece_zzpz piece_zzpm)
    (allTern_succ 4 _ piece_zzzp piece_zzzz piece_zzzm)
    (allTern_succ 4 _ piece_zzmp piece_zzmz piece_zzmm))
    (allTern_succ 5 _ (allTern_succ 4 _ piece_zmpp piece_zmpz piece_zmpm)
    (allTern_succ 4 _ piece_zmzp piece_zmzz piece_zmzm)
    (allTern_succ 4 _ piece_zmmp piece_zmmz piece_zmmm)))
    (allTern_succ 6 _ (allTern_succ 5 _ (allTern_succ 4 _ piece_mppp piece_mppz piece_mppm)
    (allTern_succ 4 _ piece_mpzp piece_mpzz piece_mpzm)
    (allTern_succ 4 _ piece_mpmp piece_mpmz piece_mpmm))
    (allTern_succ 5 _ (allTern_succ 4 _ piece_mzpp piece_mzpz piece_mzpm)
    (allTern_succ 4 _ piece_mzzp piece_mzzz piece_mzzm)
    (allTern_succ 4 _ piece_mzmp piece_mzmz piece_mzmm))
    (allTern_succ 5 _ (allTern_succ 4 _ piece_mmpp piece_mmpz piece_mmpm)
    (allTern_succ 4 _ piece_mmzp piece_mmzz piece_mmzm)
    (allTern_succ 4 _ piece_mmmp piece_mmmz piece_mmmm))))


theorem sum_tern (x y : ℤ) (hx : x = 1 ∨ x = -1) (hy : y = 1 ∨ y = -1) :
    x + y = 2 ∨ x + y = 0 ∨ x + y = -2 := by omega

/-- **No perfect binary sequence of length 16.** -/
theorem no_perfect16 (a : List ℤ) (hlen : a.length = 16) (hs : ∀ x ∈ a, x = 1 ∨ x = -1)
    (hP : ∀ k : ℕ, 0 < k → k < 16 → pAuto a k = 0) : False := by
  rcases a with _ | ⟨a0, a⟩
  · simp at hlen
  rcases a with _ | ⟨a1, a⟩
  · simp at hlen
  rcases a with _ | ⟨a2, a⟩
  · simp at hlen
  rcases a with _ | ⟨a3, a⟩
  · simp at hlen
  rcases a with _ | ⟨a4, a⟩
  · simp at hlen
  rcases a with _ | ⟨a5, a⟩
  · simp at hlen
  rcases a with _ | ⟨a6, a⟩
  · simp at hlen
  rcases a with _ | ⟨a7, a⟩
  · simp at hlen
  rcases a with _ | ⟨a8, a⟩
  · simp at hlen
  rcases a with _ | ⟨a9, a⟩
  · simp at hlen
  rcases a with _ | ⟨a10, a⟩
  · simp at hlen
  rcases a with _ | ⟨a11, a⟩
  · simp at hlen
  rcases a with _ | ⟨a12, a⟩
  · simp at hlen
  rcases a with _ | ⟨a13, a⟩
  · simp at hlen
  rcases a with _ | ⟨a14, a⟩
  · simp at hlen
  rcases a with _ | ⟨a15, a⟩
  · simp at hlen
  have ha : a = [] := List.length_eq_zero_iff.mp (by simp only [List.length_cons] at hlen; omega)
  subst ha
  have s0 : a0 = 1 ∨ a0 = -1 := hs a0 (by simp)
  have s1 : a1 = 1 ∨ a1 = -1 := hs a1 (by simp)
  have s2 : a2 = 1 ∨ a2 = -1 := hs a2 (by simp)
  have s3 : a3 = 1 ∨ a3 = -1 := hs a3 (by simp)
  have s4 : a4 = 1 ∨ a4 = -1 := hs a4 (by simp)
  have s5 : a5 = 1 ∨ a5 = -1 := hs a5 (by simp)
  have s6 : a6 = 1 ∨ a6 = -1 := hs a6 (by simp)
  have s7 : a7 = 1 ∨ a7 = -1 := hs a7 (by simp)
  have s8 : a8 = 1 ∨ a8 = -1 := hs a8 (by simp)
  have s9 : a9 = 1 ∨ a9 = -1 := hs a9 (by simp)
  have s10 : a10 = 1 ∨ a10 = -1 := hs a10 (by simp)
  have s11 : a11 = 1 ∨ a11 = -1 := hs a11 (by simp)
  have s12 : a12 = 1 ∨ a12 = -1 := hs a12 (by simp)
  have s13 : a13 = 1 ∨ a13 = -1 := hs a13 (by simp)
  have s14 : a14 = 1 ∨ a14 = -1 := hs a14 (by simp)
  have s15 : a15 = 1 ∨ a15 = -1 := hs a15 (by simp)
  have q1 := hP 1 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q1
  have q2 := hP 2 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q2
  have q3 := hP 3 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q3
  have q4 := hP 4 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q4
  have q5 := hP 5 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q5
  have q6 := hP 6 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q6
  have q7 := hP 7 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q7
  have q8 := hP 8 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q8
  have q9 := hP 9 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q9
  have q10 := hP 10 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q10
  have q11 := hP 11 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q11
  have q12 := hP 12 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q12
  have q13 := hP 13 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q13
  have q14 := hP 14 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q14
  have q15 := hP 15 (by norm_num) (by norm_num)
  simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
      List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil] at q15
  have hb := allTern_sound 8 test16 check16 [(a0 + a8), (a1 + a9), (a2 + a10), (a3 + a11), (a4 + a12), (a5 + a13), (a6 + a14), (a7 + a15)] rfl (by
    intro x hx
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
    rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
    exacts [sum_tern _ _ s0 s8, sum_tern _ _ s1 s9, sum_tern _ _ s2 s10, sum_tern _ _ s3 s11, sum_tern _ _ s4 s12, sum_tern _ _ s5 s13, sum_tern _ _ s6 s14, sum_tern _ _ s7 s15])
  have hvb : violatesP [(a0 + a8), (a1 + a9), (a2 + a10), (a3 + a11), (a4 + a12), (a5 + a13), (a6 + a14), (a7 + a15)] = false := by
    rw [violatesP_eq_false_iff]
    intro k hk0 hk
    simp only [List.length_cons, List.length_nil] at hk
    interval_cases k
    · simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
        List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil]
      linear_combination q1 + q9
    · simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
        List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil]
      linear_combination q2 + q10
    · simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
        List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil]
      linear_combination q3 + q11
    · simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
        List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil]
      linear_combination q4 + q12
    · simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
        List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil]
      linear_combination q5 + q13
    · simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
        List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil]
      linear_combination q6 + q14
    · simp only [pAuto, List.rotate_cons_succ, List.rotate_zero, List.cons_append, List.nil_append,
        List.zipWith_cons_cons, List.zipWith_nil_right, List.sum_cons, List.sum_nil]
      linear_combination q7 + q15
  simp only [test16, hvb, Bool.false_or] at hb
  have hf := allSigns_sound 8 _ hb [a0, a1, a2, a3, a4, a5, a6, a7] rfl (by
    intro x hx
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
    rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> assumption)
  have hg : List.zipWith (· - ·) [(a0 + a8), (a1 + a9), (a2 + a10), (a3 + a11), (a4 + a12), (a5 + a13), (a6 + a14), (a7 + a15)] [a0, a1, a2, a3, a4, a5, a6, a7] = [a8, a9, a10, a11, a12, a13, a14, a15] := by
    simp
  have hall : ∀ x ∈ [a8, a9, a10, a11, a12, a13, a14, a15], x = 1 ∨ x = -1 := by
    intro x hx
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
    rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> assumption
  have hva : violatesP [a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11, a12, a13, a14, a15] = false :=
    (violatesP_eq_false_iff _).mpr (fun k h0 hk => hP k h0 (by simpa using hk))
  simp only [hg] at hf
  have hd : decide (∀ x ∈ [a8, a9, a10, a11, a12, a13, a14, a15], x = 1 ∨ x = -1) = true := decide_eq_true hall
  rw [hd] at hf
  have hcat : [a0, a1, a2, a3, a4, a5, a6, a7] ++ [a8, a9, a10, a11, a12, a13, a14, a15] = [a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11, a12, a13, a14, a15] := rfl
  rw [hcat, hva] at hf
  exact Bool.false_ne_true hf

/-- Periodic autocorrelation of the list of values of `w : Fin 16 → ℤ`. -/
theorem pAuto_ofFn (w : Fin 16 → ℤ) (k : ℕ) (hk : k < 16) :
    pAuto (List.ofFn w) k = ∑ i : Fin 16, w i * w (i + ⟨k, hk⟩) := by
  unfold pAuto
  rw [← List.sum_ofFn]
  congr 1
  apply List.ext_getElem
  · simp
  · intro i h1 h2
    simp only [List.getElem_zipWith, List.getElem_ofFn, List.getElem_rotate, List.length_ofFn]
    congr 2

/-- **There is no circulant Hadamard matrix of order 16.** -/
theorem no_circulant_hadamard_16 (v : Fin 16 → ℝ) : ¬ IsHadamard' (Matrix.circulant v) := by
  rintro ⟨hent, hgram⟩
  have hv : ∀ i, v i = 1 ∨ v i = -1 := by
    intro i
    have h := hent i 0
    simpa [Matrix.circulant_apply] using h
  let w : Fin 16 → ℤ := fun i => if v i = 1 then 1 else -1
  have hw : ∀ i, (w i : ℝ) = v i := by
    intro i
    rcases hv i with h | h <;> norm_num [w, h]
  have hws : ∀ i, w i = 1 ∨ w i = -1 := by
    intro i
    by_cases h : v i = 1 <;> simp [w, h]
  have hauto : ∀ k : Fin 16, k ≠ 0 → ∑ i, w i * w (i + k) = 0 := by
    intro k hk
    have h1 := congrFun (congrFun hgram 0) k
    rw [Matrix.mul_apply] at h1
    have h1' : ∑ j, v j * v (j - k) = 0 := by
      simpa [Matrix.transpose_apply, Matrix.circulant_apply, Matrix.natCast_apply, Ne.symm hk]
        using h1
    have h2 := Equiv.sum_comp (Equiv.addRight k) (fun j => v j * v (j - k))
    simp only [Equiv.coe_addRight, add_sub_cancel_right] at h2
    rw [h1'] at h2
    have h3 : ((∑ i, w i * w (i + k) : ℤ) : ℝ) = 0 := by
      push_cast
      simp only [hw]
      calc ∑ x, v x * v (x + k) = ∑ i, v (i + k) * v i :=
            Finset.sum_congr rfl (fun j _ => mul_comm _ _)
        _ = 0 := h2
    exact_mod_cast h3
  refine no_perfect16 (List.ofFn w) (by simp) ?_ ?_
  · intro x hx
    rw [List.mem_ofFn] at hx
    obtain ⟨i, rfl⟩ := hx
    exact hws i
  · intro k hk0 hk
    rw [pAuto_ofFn w k hk]
    refine hauto ⟨k, hk⟩ ?_
    intro h
    have := congrArg Fin.val h
    simp at this
    omega

end CirculantHadamard16
