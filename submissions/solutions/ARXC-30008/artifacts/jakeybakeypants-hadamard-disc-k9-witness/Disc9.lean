/-
ARXC-30008, "Hadamard matrices" conjecture of arXiv:2504.20539 (Randomstrasse101, Open Problems of 2024):
"for odd k, disc(H_k) = sqrt(2) * sqrt(2^k)", where H_k is the Sylvester Hadamard matrix and
disc(A) = min over x in {+1,-1}^n of ||A x||_inf.

This file proves, with no imports, that the conjecture fails at k = 9: a sign vector `x9` of
length 512 has every entry of H_9 x9 of absolute value at most 28 (theorem `disc_H9_le_28`), while
the conjectured value is sqrt(2) * sqrt(512) = 32.

Method: `mulVec_sylvester` proves for every k that H_k x equals the fast Walsh-Hadamard transform
`wht k x`; the Lean kernel then evaluates `wht 9 x9` (`decide +kernel`).

`x9` is the truth table 68B7EF2D...F8A8DB12 printed in Kavut and Yucel, arXiv:0808.0684
(Information and Computation 208 (2010) 341-350), read most significant bit first, bit b -> (-1)^b.
-/

/-- The Sylvester matrix as a list of rows: H_0 = [1], H_(k+1) = [[H_k, H_k], [H_k, -H_k]]. -/
def sylvester : Nat → List (List Int)
  | 0 => [[1]]
  | k + 1 =>
    (sylvester k).map (fun r => r ++ r) ++ (sylvester k).map (fun r => r ++ r.map (fun v => -v))

/-- Dot product of two integer lists. -/
def dot : List Int → List Int → Int
  | a :: as, b :: bs => a * b + dot as bs
  | _, _ => 0

/-- The matrix-vector product A x. -/
def mulVec (A : List (List Int)) (x : List Int) : List Int := A.map (fun r => dot r x)

/-- Fast Walsh-Hadamard transform: split x into halves u, v and return (W u + W v, W u - W v). -/
def wht : Nat → List Int → List Int
  | 0, x => x
  | k + 1, x =>
    let a := wht k (x.take (2 ^ k))
    let b := wht k (x.drop (2 ^ k))
    List.zipWith (· + ·) a b ++ List.zipWith (· - ·) a b

theorem dot_append (r s u v : List Int) (h : r.length = u.length) :
    dot (r ++ s) (u ++ v) = dot r u + dot s v := by
  induction r generalizing u with
  | nil =>
    cases u with
    | nil => simp [dot]
    | cons b bs => simp at h
  | cons a as ih =>
    cases u with
    | nil => simp at h
    | cons b bs =>
      simp at h
      simp [dot, ih bs h, Int.add_assoc]

theorem dot_neg (r v : List Int) : dot (r.map (fun t => -t)) v = - dot r v := by
  induction r generalizing v with
  | nil => simp [dot]
  | cons a as ih =>
    cases v with
    | nil => simp [dot]
    | cons b bs => simp [dot, ih bs, Int.neg_mul, Int.neg_add]

theorem sylvester_row_length (k : Nat) : ∀ r ∈ sylvester k, r.length = 2 ^ k := by
  induction k with
  | zero => simp [sylvester]
  | succ k ih =>
    intro r hr
    simp only [sylvester, List.mem_append, List.mem_map] at hr
    rcases hr with ⟨s, hs, rfl⟩ | ⟨s, hs, rfl⟩ <;> simp [ih s hs, Nat.pow_succ] <;> omega

theorem zipWith_map_map (f : Int → Int → Int) (g h : List Int → Int) (A : List (List Int)) :
    List.zipWith f (A.map g) (A.map h) = A.map (fun r => f (g r) (h r)) := by
  induction A with
  | nil => rfl
  | cons a as ih => simp [ih]

/-- For every k and every x of length 2^k, H_k x is the fast transform of x. -/
theorem mulVec_sylvester (k : Nat) (x : List Int) (hx : x.length = 2 ^ k) :
    mulVec (sylvester k) x = wht k x := by
  induction k generalizing x with
  | zero =>
    match x, hx with
    | [a], _ => simp [mulVec, sylvester, wht, dot]
  | succ k ih =>
    have hlen : (x.take (2 ^ k)).length = 2 ^ k := by
      simp [List.length_take, hx, Nat.pow_succ]; omega
    have hlen2 : (x.drop (2 ^ k)).length = 2 ^ k := by
      simp [List.length_drop, hx, Nat.pow_succ]; omega
    have hsplit : x = x.take (2 ^ k) ++ x.drop (2 ^ k) := (List.take_append_drop _ _).symm
    simp only [wht]
    rw [← ih _ hlen, ← ih _ hlen2]
    simp only [mulVec, sylvester, List.map_append, List.map_map, zipWith_map_map]
    congr 1
    · apply List.map_congr_left
      intro r hr
      have := sylvester_row_length k r hr
      show dot (r ++ r) x = _
      rw [hsplit, dot_append _ _ _ _ (by rw [this, hlen])]
      simp [List.take_append_drop]
    · apply List.map_congr_left
      intro r hr
      have := sylvester_row_length k r hr
      show dot (r ++ r.map (fun v => -v)) x = _
      rw [hsplit, dot_append _ _ _ _ (by rw [this, hlen]), dot_neg]
      simp [List.take_append_drop, Int.sub_eq_add_neg]

def x9 : List Int := [1,-1,-1,1,-1,1,1,1,-1,1,-1,-1,1,-1,-1,-1,-1,-1,-1,1,-1,-1,-1,-1,1,1,-1,1,-1,-1,1,-1,-1,1,-1,1,1,1,1,1,1,1,-1,-1,-1,1,-1,-1,1,1,1,1,-1,-1,1,-1,1,1,-1,-1,-1,-1,-1,1,-1,1,-1,1,1,1,1,1,1,1,1,1,-1,-1,1,-1,-1,1,-1,-1,1,-1,-1,1,-1,1,-1,1,-1,1,1,-1,1,-1,-1,1,-1,-1,1,-1,-1,-1,1,-1,-1,1,1,-1,-1,1,1,-1,-1,1,-1,1,-1,-1,-1,1,-1,1,-1,1,-1,-1,-1,-1,-1,-1,1,-1,-1,1,-1,-1,-1,1,1,-1,-1,-1,1,1,-1,1,1,1,1,-1,1,1,1,1,-1,1,-1,1,-1,-1,1,-1,-1,1,-1,-1,1,-1,1,-1,1,-1,-1,-1,1,-1,-1,-1,1,1,-1,1,1,1,-1,-1,1,1,1,-1,1,1,1,-1,1,-1,1,1,-1,1,1,-1,-1,1,-1,-1,1,1,-1,-1,-1,1,1,1,1,1,-1,-1,1,-1,-1,-1,1,-1,1,1,-1,1,-1,1,1,-1,1,1,1,1,1,1,-1,1,1,1,1,1,-1,-1,1,-1,-1,1,-1,-1,-1,1,-1,-1,1,-1,-1,-1,1,-1,1,-1,-1,-1,-1,-1,-1,-1,-1,1,1,1,-1,-1,1,1,-1,-1,1,1,1,-1,1,-1,1,1,1,-1,1,-1,1,-1,-1,1,-1,1,1,1,1,1,-1,-1,1,-1,1,1,1,-1,1,1,-1,-1,-1,1,1,-1,-1,-1,1,1,-1,-1,1,-1,-1,1,-1,1,1,1,-1,1,1,1,-1,-1,-1,-1,-1,-1,-1,-1,1,1,1,1,-1,-1,1,1,-1,1,-1,-1,1,1,-1,1,1,-1,1,1,-1,1,1,1,1,1,-1,1,-1,-1,-1,1,1,1,1,1,1,-1,-1,1,1,-1,1,-1,1,1,-1,1,1,1,-1,-1,1,1,1,-1,-1,1,1,1,1,-1,-1,1,-1,1,1,-1,-1,-1,-1,1,1,1,1,-1,-1,1,-1,1,-1,1,-1,1,1,-1,1,1,1,-1,1,-1,-1,1,1,1,1,1,-1,-1,1,-1,-1,-1,1,-1,-1,1,1,-1,1,-1,-1,-1,1,1,-1,-1,1,1,1,-1,1,1,-1,1,1,-1,1,1,1,-1,-1,-1,-1,-1,-1,1,1,1,-1,1,-1,1,-1,1,1,1,-1,-1,1,-1,-1,1,-1,-1,1,1,1,-1,1,1,-1,1]

/-- `x9` has 512 entries. -/
theorem x9_length : x9.length = 2 ^ 9 := by decide +kernel

/-- Every entry of `x9` is +1 or -1. -/
theorem x9_signs : ∀ v ∈ x9, v = 1 ∨ v = -1 := by decide +kernel

/-- H_9 has 512 rows. -/
theorem sylvester9_rows : (sylvester 9).length = 512 := by decide +kernel

theorem wht9_x9_le_28 : ∀ v ∈ wht 9 x9, v.natAbs ≤ 28 := by decide +kernel

/-- Every entry of H_9 x9 has absolute value at most 28, so disc(H_9) <= 28 < 32. -/
theorem disc_H9_le_28 : ∀ v ∈ mulVec (sylvester 9) x9, v.natAbs ≤ 28 := by
  rw [mulVec_sylvester 9 x9 x9_length]
  exact wht9_x9_le_28

/-- The value 28 is attained by this vector: ||H_9 x9||_inf = 28 exactly. -/
theorem disc_H9_witness_attains_28 : ∃ v ∈ mulVec (sylvester 9) x9, v.natAbs = 28 := by
  rw [mulVec_sylvester 9 x9 x9_length]
  decide +kernel

/-- 28^2 < 2 * 2^9, i.e. 28 < sqrt(2) * sqrt(2^9) = 32. -/
theorem twentyeight_lt_conjectured : 28 * 28 < 2 * 2 ^ 9 := by decide
