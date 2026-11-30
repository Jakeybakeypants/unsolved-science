/-
Union-closed sets conjecture (Frankl): the case of a family containing a two-element set.

WHAT IS PROVED (Lean 4 + Mathlib; no `sorry`, no `native_decide`; axioms: propext,
Classical.choice, Quot.sound only):

* `UnionClosedPair.card_le_two_mul_of_pair_mem`: if a finite union-closed family `A` of finite
  sets contains the set `{i, j}`, then `i` or `j` lies in at least half of the members of `A`
  (`#A ≤ 2 * #{x ∈ A | i ∈ x}` or `#A ≤ 2 * #{x ∈ A | j ∈ x}`).
* `UnionClosedPair.union_closed_of_card_two_mem`: the same in the form used by
  google-deepmind/formal-conjectures (`FormalConjectures/Wikipedia/UnionClosed.lean`,
  theorem `union_closed`): if `A` is union-closed and has a member of cardinality 2, then
  `∃ i, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x}`.
* `UnionClosedPair.union_closed_of_card_le_two_mem`: the same for a member of cardinality 1 or 2.
* `UnionClosedPair.union_closed_reduction`: hence the conjecture for all union-closed families
  over a type follows from the conjecture for families whose nonempty members all have at
  least three elements.

`IsUnionClosed` is the formal-conjectures definition (Apache-2.0), written with plain `∀`.  That repository already
proves the singleton case (`union_closed.variants.singleton_mem`); the two-element case is
not there.  The singleton case is re-proved here only to state the combined corollary.

STATUS / HONESTY NOTE.  This is a formalisation of a classical special case (Sarvate and
Renaud, Ars Combin. 27 (1989); see the survey of Bruhn and Schaudt, Graphs Combin. 31 (2015),
arXiv:1309.3297), not new mathematics, and it is far from the conjecture: the pattern breaks
for 3-sets (Renaud and Sarvate 1990 and Poonen describe union-closed families whose unique
smallest member has 3 elements, none of them in half of the members).

PROOF.  Split `A` by the intersection of a member with `{i, j}` into four classes
`B` (neither), `C` (both), `D` (only `i`), `E` (only `j`).  `X ↦ X ∪ {i, j}` maps `B`
injectively into `C`, so `#B ≤ #C`.  If `#E ≤ #D` then `#A = #B + #C + #D + #E ≤ 2 (#C + #D)`,
and `#C + #D` is the number of members containing `i`; otherwise use `j`.
-/
import Mathlib.Data.Finset.Card
import Mathlib.Data.Finset.SDiff
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Data.Rat.Cast.Order
import Mathlib.Tactic.Linarith

open Finset

namespace UnionClosedPair

variable {α : Type*} [DecidableEq α]

/-- A family of finite sets is union-closed if it contains the union of any two members. -/
abbrev IsUnionClosed (A : Finset (Finset α)) : Prop :=
  ∀ X ∈ A, ∀ Y ∈ A, X ∪ Y ∈ A

/-- Adding a fixed member `S` maps the members disjoint from `S` injectively into the members
containing `S`. -/
theorem card_disjoint_le_card_superset {A : Finset (Finset α)} (hA : IsUnionClosed A)
    {S : Finset α} (hS : S ∈ A) :
    #{x ∈ A | Disjoint x S} ≤ #{x ∈ A | S ⊆ x} := by
  apply Finset.card_le_card_of_injOn (fun x => x ∪ S)
  · intro x hx
    simp only [coe_filter, Set.mem_ofPred_eq] at hx ⊢
    exact ⟨hA _ hx.1 _ hS, subset_union_right⟩
  · intro x hx y hy hxy
    simp only [coe_filter, Set.mem_ofPred_eq] at hx hy
    have h := congrArg (fun z => z \ S) hxy
    simp only at h
    rwa [union_sdiff_cancel_right hx.2, union_sdiff_cancel_right hy.2] at h

/-- **Two-element case.** If a union-closed family contains `{i, j}`, then `i` or `j` belongs to
at least half of its members. -/
theorem card_le_two_mul_of_pair_mem {A : Finset (Finset α)} (hA : IsUnionClosed A) {i j : α}
    (hij : ({i, j} : Finset α) ∈ A) :
    #A ≤ 2 * #{x ∈ A | i ∈ x} ∨ #A ≤ 2 * #{x ∈ A | j ∈ x} := by
  have hBC := card_disjoint_le_card_superset hA hij
  have hB : ({x ∈ A | Disjoint x ({i, j} : Finset α)}) = {x ∈ A | i ∉ x ∧ j ∉ x} := by
    apply filter_congr; intro x _; simp
  have hC : ({x ∈ A | ({i, j} : Finset α) ⊆ x}) = {x ∈ A | i ∈ x ∧ j ∈ x} := by
    apply filter_congr; intro x _; simp [insert_subset_iff]
  rw [hB, hC] at hBC
  -- split by membership of `i`, then of `j`
  have h1 := card_filter_add_card_filter_not (s := A) (fun x => i ∈ x)
  have h2 := card_filter_add_card_filter_not (s := {x ∈ A | i ∈ x}) (fun x => j ∈ x)
  have h3 := card_filter_add_card_filter_not (s := {x ∈ A | ¬ i ∈ x}) (fun x => j ∈ x)
  have h4 := card_filter_add_card_filter_not (s := A) (fun x => j ∈ x)
  have h5 := card_filter_add_card_filter_not (s := {x ∈ A | j ∈ x}) (fun x => i ∈ x)
  simp only [filter_filter] at h2 h3 h5
  have h6 : ({x ∈ A | j ∈ x ∧ i ∈ x}) = {x ∈ A | i ∈ x ∧ j ∈ x} := by
    apply filter_congr; intro x _; exact and_comm
  have h7 : ({x ∈ A | j ∈ x ∧ ¬ i ∈ x}) = {x ∈ A | ¬ i ∈ x ∧ j ∈ x} := by
    apply filter_congr; intro x _; exact and_comm
  rw [h6, h7] at h5
  omega

/-- **Singleton case** (already in formal-conjectures; included for the combined corollary). -/
theorem card_le_two_mul_of_singleton_mem {A : Finset (Finset α)} (hA : IsUnionClosed A) {i : α}
    (hi : ({i} : Finset α) ∈ A) : #A ≤ 2 * #{x ∈ A | i ∈ x} := by
  have hBC := card_disjoint_le_card_superset hA hi
  have hB : ({x ∈ A | Disjoint x ({i} : Finset α)}) = {x ∈ A | ¬ i ∈ x} := by
    apply filter_congr; intro x _; simp
  have hC : ({x ∈ A | ({i} : Finset α) ⊆ x}) = {x ∈ A | i ∈ x} := by
    apply filter_congr; intro x _; simp
  rw [hB, hC] at hBC
  have h1 := card_filter_add_card_filter_not (s := A) (fun x => i ∈ x)
  omega

/-- The two-element case in the form of the formal-conjectures statement `union_closed`. -/
theorem union_closed_of_card_two_mem {A : Finset (Finset α)} (hA : IsUnionClosed A)
    {S : Finset α} (hS : S ∈ A) (hcard : #S = 2) :
    ∃ i : α, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x} := by
  obtain ⟨i, j, -, rfl⟩ := Finset.card_eq_two.mp hcard
  rcases card_le_two_mul_of_pair_mem hA hS with h | h
  · refine ⟨i, ?_⟩
    have h' : (#A : ℚ) ≤ 2 * (#{x ∈ A | i ∈ x} : ℚ) := by exact_mod_cast h
    linarith
  · refine ⟨j, ?_⟩
    have h' : (#A : ℚ) ≤ 2 * (#{x ∈ A | j ∈ x} : ℚ) := by exact_mod_cast h
    linarith

/-- If a union-closed family has a member with one or two elements, then some element belongs
to at least half of its members. -/
theorem union_closed_of_card_le_two_mem {A : Finset (Finset α)} (hA : IsUnionClosed A)
    {S : Finset α} (hS : S ∈ A) (h1 : 1 ≤ #S) (h2 : #S ≤ 2) :
    ∃ i : α, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x} := by
  rcases Nat.lt_or_ge (#S) 2 with h | h
  · obtain ⟨i, rfl⟩ := Finset.card_eq_one.mp (by omega : #S = 1)
    refine ⟨i, ?_⟩
    have h' : (#A : ℚ) ≤ 2 * (#{x ∈ A | i ∈ x} : ℚ) := by
      exact_mod_cast card_le_two_mul_of_singleton_mem hA hS
    linarith
  · exact union_closed_of_card_two_mem hA hS (by omega)

/-- **Reduction.** Frankl's conjecture (in the formal-conjectures form) for all union-closed
families over `α` follows from the conjecture for families in which every nonempty member has
at least three elements. -/
theorem union_closed_reduction
    (h : ∀ A : Finset (Finset α), IsUnionClosed A → A ≠ {∅} → (∀ S ∈ A, S = ∅ ∨ 3 ≤ #S) →
      ∃ i : α, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x})
    (A : Finset (Finset α)) (hA : IsUnionClosed A) (hne : A ≠ {∅}) :
    ∃ i : α, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x} := by
  by_cases hsmall : ∃ S ∈ A, 1 ≤ #S ∧ #S ≤ 2
  · obtain ⟨S, hS, h1, h2⟩ := hsmall
    exact union_closed_of_card_le_two_mem hA hS h1 h2
  · refine h A hA hne (fun S hS => ?_)
    by_contra hc
    obtain ⟨hc1, hc2⟩ := not_or.mp hc
    exact hsmall ⟨S, hS, Finset.card_pos.mpr (Finset.nonempty_iff_ne_empty.mpr hc1), by omega⟩

end UnionClosedPair
