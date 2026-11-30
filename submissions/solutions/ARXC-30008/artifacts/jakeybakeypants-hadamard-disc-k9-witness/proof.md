# The Sylvester Hadamard discrepancy conjecture fails for every odd k >= 9

**Problem:** ARXC-30008, Randomstrasse101 "Open Problems of 2024" (arXiv:2504.20539v1), entry
"Did just a couple of deviations suffice all along? (ASB)", subsection "Hadamard matrices".

**Status of this note:** the conjecture was already reported false by the source itself (see
Section 5). The mathematics below is a short combination of published results. What this folder
adds is an explicit sign vector, an exact dependency-free check, and a Lean proof of the `k = 9` case.

## 1. Statement

`H_0 = [1]` and `H_k = [[H_{k-1}, H_{k-1}], [H_{k-1}, -H_{k-1}]]` is the `2^k x 2^k` Sylvester
Hadamard matrix. For a real matrix `A` with `n` columns,
`disc(A) = min_{x in {+1,-1}^n} ||A x||_inf`.

> **Conjecture (source).** For odd `k`, `disc(H_k) = sqrt(2) * sqrt(2^k)`.

The source proves `disc(H_k) = sqrt(2^k)` for even `k` and `disc(H_k) <= sqrt(2) sqrt(2^k)` for
odd `k`, using `x = y (x) y (x) ... ` with `y = (1, 1, 1, -1)`, `H_2 y = 2y`.

> **Theorem.** For every odd `k >= 9`,
> `disc(H_k) <= 28 * 2^((k-9)/2) = (7/8) * sqrt(2) * sqrt(2^k) < sqrt(2) * sqrt(2^k)`.
> In particular `disc(H_9) <= 28 < 32`. So the conjecture is false for every odd `k >= 9`.

## 2. Proof

**Step 1 (k = 9, a finite check).** Let `x_9 in {+1,-1}^512` be the vector in `witness.json`
(any of the three). Then every entry of `H_9 x_9` is one of `+-4, +-12, +-20, +-28`, so
`||H_9 x_9||_inf = 28`. This is a finite integer computation:

- `verify.py` builds `H_9` from the block definition, multiplies directly (512 x 512 integer
  products), and also by a fast Walsh-Hadamard transform, and checks that the two agree;
- `Disc9.lean` (no imports) proves `forall v in mulVec (sylvester 9) x9, v.natAbs <= 28` for the
  first witness, where `sylvester` is the block definition above. It first proves, for every `k`
  and every `x` of length `2^k`, that `H_k x` equals the fast Walsh-Hadamard transform of `x`
  (`mulVec_sylvester`), and then lets the Lean kernel evaluate the transform of `x9`
  (`decide +kernel`). `tools/lean_check.py` passes it: no `sorry`, only the axioms `propext`,
  `Classical.choice`, `Quot.sound`. It also proves the value 28 is attained by this vector.

Since `28^2 = 784 < 1024 = 2 * 2^9`, we get `disc(H_9) <= 28 < sqrt(2) sqrt(2^9) = 32`.

**Step 2 (all odd k >= 9).** By definition `H_k = H_1 (x) H_{k-1}`, so by associativity of the
Kronecker product `H_{a+b} = H_a (x) H_b`. For `u in R^{2^a}` and `v in R^{2^b}` the mixed-product
property gives

    H_{a+b} (u (x) v) = (H_a u) (x) (H_b v),

and the entries of a Kronecker product of vectors are all pairwise products of entries, hence

    ||H_{a+b} (u (x) v)||_inf = ||H_a u||_inf * ||H_b v||_inf.          (*)

If `u` and `v` have entries `+-1`, so does `u (x) v`. Take `y = (1, 1, 1, -1)`; then `H_2 y = 2y`
and `||H_2 y||_inf = 2`. For odd `k = 9 + 2m` put

    x_k = y (x) y (x) ... (x) y (x) x_9      (m factors y).

Applying (*) `m` times, `||H_k x_k||_inf = 2^m * 28 = 28 * 2^((k-9)/2)`. Because
`sqrt(2) sqrt(2^k) = 2^((k+1)/2) = 32 * 2^((k-9)/2)`, the ratio to the conjectured value is exactly
`28/32 = 7/8`. QED.

`verify.py` also confirms the values `56, 112, 224, 448` for `k = 11, 13, 15, 17` by direct
transform of `x_k`; this is a check of the algebra, not a needed part of the proof.

## 3. Why such a vector exists: the nonlinearity dictionary

Index rows and columns of `H_k` by `a, b in {0,1}^k` (binary expansions). Then
`H_k[a][b] = (-1)^{a.b}` (induction on the block definition; checked for `k = 9` in `verify.py`).
A sign vector `x` is the same thing as a Boolean function `f: {0,1}^k -> {0,1}` with
`x_b = (-1)^{f(b)}`, and

    (H_k x)_a = sum_b (-1)^{f(b) + a.b} = W_f(a),

the Walsh-Hadamard transform of `f`. The Hamming distance from `f` to the affine function
`a.b + c` is `(2^k - (-1)^c W_f(a)) / 2`, so the nonlinearity (distance to the nearest affine
function) is `NL(f) = 2^{k-1} - max_a |W_f(a)| / 2`. Minimising over `x`:

    disc(H_k) = 2^k - 2 * NLmax(k),

where `NLmax(k)` is the largest nonlinearity of a `k`-variable Boolean function, which is also the
covering radius of the first-order Reed-Muller code `RM(1, k)`.

- Even `k`: bent functions give `NLmax(k) = 2^{k-1} - 2^{k/2-1}`, i.e. `disc(H_k) = 2^{k/2}`,
  matching the source.
- Odd `k`: the conjecture is exactly the statement `NLmax(k) = 2^{k-1} - 2^{(k-1)/2}` (the "bent
  concatenation bound" is tight). This is true for `k = 1, 3, 5, 7` (`k = 1, 3` are confirmed by
  exhaustive search in `verify.py`; `k = 5` is Berlekamp and Welch 1972 and `k = 7` is Mykkeltveit
  1980, both cited from the literature and not rechecked here).
- `k = 9`: Kavut and Yucel published 9-variable functions of nonlinearity 242 > 240, found by
  computer search among functions invariant under `x -> rho^3(x)` (cyclic shift by 3) and the
  3-dihedral group. Their truth tables are the three witnesses used here:
  `512 - 2*242 = 28`.
- `k >= 15`: Patterson and Wiedemann (1983) showed `NLmax(15) >= 16276`, which gives
  `disc(H_15) <= 32768 - 32552 = 216 < 256` and the better constant `27/32` for all odd `k >= 15`.
  That function is not reproduced or checked in this folder.

So `k = 9` is the smallest counterexample, and the conjecture has in effect been known to be false
in the coding-theory literature since 1983 (for `k = 15`) and since 2008 (for `k = 9`).

## 4. What is and is not established

- Established here, exactly: `disc(H_9) <= 28`, and `disc(H_k) <= (7/8) sqrt(2) sqrt(2^k)` for all
  odd `k >= 9`.
- Not established here: the exact value of `disc(H_k)` for any odd `k >= 9`. A recent preprint
  (Yi Li, arXiv:2611.00890, October 2026) claims the covering radius of `RM(1,9)` is exactly 242,
  which would give `disc(H_9) = 28` exactly. That preprint has not been checked by this submission
  and, as far as I know, is not yet refereed.
- Not affected: the source's Conjecture on `limsup sup_A disc(A)/sqrt(n) > 1`. The Theorem only
  removes the value `sqrt(2)` for the Sylvester family; whether
  `limsup_k disc(H_k)/sqrt(2^k) > 1` is the old open question of the asymptotic covering radius of
  `RM(1, k)` for odd `k` (Patterson and Wiedemann conjectured the limit is 1).

## 5. Prior knowledge (why this is filed as a spec audit, not a solution)

The source's own closing "updates" paragraph (arXiv:2504.20539v1, TeX line 588) states:

> "Rares-Darius Buhai [private communication] showed that Conjecture 13 is false by identifying a
> connection between discrepancy of H_k and a theory of non-linearity in Boolean Functions dating
> back, at least, to the work of Paterson and Wiedemann [1983]; unfortunately, to the best of our
> knowledge, it does not rule out that the H_k family of matrices can be used to establish
> Conjecture 12."

The conjecture numbers come from the compiled PDF, which I did not compile; the description
(discrepancy of `H_k`, with the limsup conjecture as "Conjecture 12") identifies Conjecture 13 as
the statement above. The same sentence appears, commented out, in the TeX source of the 2025
volume (arXiv:2603.29571). No witness or proof is given in either manuscript.

So the refutation is not new: it is due to Buhai (2025, unpublished) and rests on Patterson and
Wiedemann (1983) and Kavut and Yucel (2008). This folder supplies the missing explicit, checkable
record: the smallest case `k = 9`, a concrete vector, and machine checks.

## 6. Files

| File | Purpose |
| --- | --- |
| `witness.json` | three hex truth tables from arXiv:0808.0684 and the encoding |
| `verify.py` | exact integer check (Python standard library only), writes `results.json` |
| `results.json` | output of `verify.py` |
| `Disc9.lean` | Lean 4 proof of `||H_9 x_9||_inf = 28` for the first witness, no imports, no extra axioms (Step 1 only; Step 2 is proved on paper above) |

## 7. References (each checked against arXiv or Crossref on 2026-11-30)

1. A. S. Bandeira, A. Kireeva, A. Maillard, A. Rödder, "Randomstrasse101: Open Problems of 2024",
   arXiv:2504.20539.
2. S. Kavut, M. D. Yücel, "9-variable Boolean functions with nonlinearity 242 in the generalized
   rotation symmetric class", arXiv:0808.0684; Information and Computation 208(4) (2010) 341-350,
   doi:10.1016/j.ic.2009.12.002. The hex strings were taken from the arXiv TeX source; the journal
   version was not opened.
3. N. J. Patterson, D. H. Wiedemann, "The covering radius of the (2^15, 16) Reed-Muller code is at
   least 16276", IEEE Trans. Inform. Theory 29(3) (1983) 354-356, doi:10.1109/TIT.1983.1056679.
   (The source's bibliography spells the first author "Paterson".)
4. "Randomstrasse101: Open Problems of 2025", arXiv:2603.29571.
5. Yi Li, "The covering radius of the first-order Reed-Muller code in nine variables is 242",
   arXiv:2611.00890 (preprint; cited as a claim only).

Berlekamp-Welch (1972) and Mykkeltveit (1980) are named for `k = 5, 7` from memory of the standard
literature; their bibliographic records were not checked here and nothing in the Theorem depends
on them.
