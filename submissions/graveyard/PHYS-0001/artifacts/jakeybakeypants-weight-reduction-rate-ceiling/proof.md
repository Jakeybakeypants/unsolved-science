# PHYS-0001: what rate survives quantum weight reduction to check weight 6

Route examined: take a constant-rate code with growing distance and large check weight, and
push it through a generic weight-reduction procedure until every check has weight at most 6.
Every such procedure keeps the number of logical qubits K and adds physical qubits, so the
question is only how many.

## Result in one paragraph

Hastings's X-reduction (copying + gauging) followed by a thickening by any l >= 2 produces a
code of rate at most 1/(6l - 3) <= 1/9 < 0.15, for every input CSS code with Z-distance at
least 3 (Theorem 1 and Corollary 2). Coning and a second thickening only add qubits, so the
full pipeline of Hastings's Theorem 1 is covered whenever its thickening step is not skipped.
That branch is a dead end for the 0.15 rate floor. What is NOT excluded by this counting: the
same pipeline with the thickening skipped (ceiling 1/3 from the X-reduction alone), the
lower-overhead copying variants of Sabo et al. (ceilings 3/17 and 3/8 through the thickening
step, coning not counted), and the newer procedures whose overhead is published only in O()
form. No published weight-reduced code of weight <= 6 found in this survey reaches 0.15: the
best is 0.138, a distance-4 hypergraph product code.

## Setting

A CSS code is given by its checks, binary matrices H_X (n_X rows) and H_Z (n_Z rows) on N
qubits with H_X H_Z^T = 0. K = N - rank H_X - rank H_Z. d_Z is the least weight of a vector
in ker H_X outside rowspace H_Z. w_X, w_Z are the largest row weights and q_X, q_Z the largest
column weights. E = number of ones in H_X. deg(q) = X-degree of qubit q (column weight in H_X).
H_X has no zero row.

### The operations, with exact sizes (from the primary sources)

1. **X-reduction = copying + gauging** (Hastings, arXiv:2102.10030, Section I A). Each qubit q
   becomes q_X qubits (q, j) linked by q_X - 1 checks X(q,j) X(q,j+1). Each X check s of weight
   d_s becomes d_s checks (s, k) of weight <= 3 on d_s - 1 new qubits [s, k], each holding one
   copy of one qubit of s. Hence, exactly,

       N1   = q_X N + sum_s (d_s - 1) = q_X N + E - n_X,
       n_X1 = sum_s d_s + (q_X - 1) N = E + (q_X - 1) N,

   with K unchanged (Hastings Lemma 1, item 2) and w_X, q_X <= 3 afterwards.
2. **Thickening by l and choosing heights** (Hastings Lemma 2; matrices in Sabo et al.,
   arXiv:2402.05228, Eq. (12)). N2 = l N' + (l - 1) n'_X for an input with N' qubits and n'_X
   X checks; K unchanged (Lemma 2, item 3); w_X grows by 1 (l = 2) or 2 (l >= 3).
3. **Coning** (Hastings Section III, Lemma 8). All qubits of the input are kept and new ones are
   added (Lemma 8, item 1); K unchanged (item 2). The reduced cone code is itself thickened.

Hastings's Theorem 1 applies 1, 2, 3 in this order and ends with w_X <= 5, q_X <= 3, w_Z <= 5,
q_Z <= 5. Sabo et al. state that the steps "must be applied in this order".

## Theorem 1 (rate ceiling)

Let C be a CSS code with K >= 1 and d_Z >= 3. Let x be the number of qubits of X-degree at
least 2 that lie in no X check of weight 1. Then

  (a) K <= x;
  (b) the X-reduced code has N1 >= 2N + x >= 3x qubits and n_X1 >= N + 2x >= 3x X checks;
  (c) after thickening by l it has N2 >= (6l - 3) x qubits.

So the rate after X-reduction is at most 1/3, and after X-reduction and thickening by l it is
at most 1/(6l - 3): 1/9 for l = 2, 1/15 for l = 3.

**Proof.** Split the qubits into four sets: L0 (X-degree 0), W1 (in some X check of weight 1),
L1 (X-degree 1, not in W1), and the remaining x qubits (X-degree >= 2, not in W1).

(a) *Rank of H_Z.* For q in L0 the weight-1 vector e_q lies in ker H_X. For an X check s of
weight >= 2 let L_s be the set of L1-qubits in s; these sets are disjoint and cover L1, since
a qubit of L1 has exactly one check and it has weight >= 2. For i, j in L_s the vector
e_i + e_j lies in ker H_X: i and j meet no check other than s, and s contains both. Because
d_Z >= 3, all these vectors of weight 1 and 2 lie in rowspace H_Z. They span a space of
dimension |L0| + sum_s max(|L_s| - 1, 0) = |L0| + |L1| - c, where c is the number of checks
with L_s nonempty. So rank H_Z >= |L0| + |L1| - c.

*Rank of H_X.* Pick one weight-1 check for each qubit of W1, and take the c checks with L_s
nonempty. These |W1| + c rows are independent: each of the c rows has a column (a qubit of
L_s) in which no other chosen row is 1, so its coefficient in a vanishing combination is 0,
and the remaining rows are distinct unit vectors. So rank H_X >= |W1| + c.

Adding, rank H_X + rank H_Z >= |L0| + |L1| + |W1| = N - x, hence K <= x.

(b) K >= 1 gives x >= 1, so q_X >= 2 and q_X N >= 2N. Each of the x qubits has at least two
ones in H_X, all in rows of weight >= 2. Writing E2 for the number of ones of H_X in rows of
weight >= 2, E >= E2 >= 2x. For d_s >= 2, d_s - 1 >= d_s / 2, and rows of weight 1 contribute
0, so sum_s (d_s - 1) >= E2 / 2 >= x. Therefore N1 = q_X N + sum_s (d_s - 1) >= 2N + x >= 3x and
n_X1 = E + (q_X - 1) N >= 2x + N >= 3x.

(c) N2 = l N1 + (l - 1) n_X1 >= 3lx + 3(l - 1)x = (6l - 3) x.

The rate statements follow from K <= x and K being unchanged by both operations. QED

**Corollary 2 (the dead end).** Let a code be obtained from any CSS code with K >= 1 and
d_Z >= 3 by Hastings's copying + gauging, then thickening by some l >= 2, then any further
operations that keep K and delete no qubit (coning, a second thickening). Its rate is at most
1/9 < 0.15. In particular a family produced this way cannot meet PHYS-0001's rate floor,
whatever the input family is, including the asymptotically good codes. The same holds with the
roles of X and Z exchanged (d_X >= 3).

**Sharpness.** The constants are worst-case over all inputs. On the six codes in
`results.json` the rates after X-reduction and l = 2 are 0.010 to 0.032 (ceiling 0.111). The
sizes produced by the script equal the formulas of step 1 and step 2 exactly, K is unchanged,
all stabilizers commute, w_X <= 3 and q_X <= 3 after step 1 and w_X <= 5 after step 2.

## What the counting does not exclude (stated plainly)

1. **Thickening skipped (l = 1).** Hastings's Lemma 3 allows l = 1 only when the code after
   copying and gauging already has q_Z <= 3. Then Theorem 1 gives only rate <= 1/3, and the
   output rate 0.15 needs K >= 0.15 N1 >= 0.15 (2N + x), i.e. an input of rate at least
   0.3 + 0.15 x/N. After X-reduction the Z checks have weight at least
   q_X times their old weight (up to q_Z q_X (1 + w_X), Lemma 1 item 5), so coning is still
   needed, and coning one Z check adds one qubit per X check that meets it before cellulation
   (Sabo et al., Fig. 5(b)). In the examples that count alone brings the rate to 0.006 to 0.026
   (`coning_new_qubits_if_all_Z_checks_coned`), but I have no proof of a ceiling below 0.15
   for this branch.
2. **Reduced and targeted copying (Sabo et al., Section III A)** with their gauging (w - 3 new
   qubits and checks per X check of weight w > 3, Eq. (10)). Using K <= x, E >= 2x and
   sum_s max(w_s - 3, 0) >= E - 3 n_X, the same counting through a thickening by l = 2 gives
   - reduced copying (qubit q copied deg(q) times): N2 >= 5x + n_X + 3 max(0, 2x - 3 n_X)
     >= 17x/3, rate <= 3/17 = 0.176;
   - targeted copying (deg(q) - 2 copies when deg(q) > 3): N2 >= 2x + n_X + 3 max(0, 2x - 3 n_X)
     >= 8x/3, rate <= 3/8.
   Both ceilings are above 0.15, so these variants are not excluded by counting through the
   thickening step. Coning is not counted. Their measured outputs are far lower (table below).
3. **Procedures with O() overhead only.** Hsieh, Li, Lin (arXiv:2510.09601) and Yuan, Baspin,
   Williamson (arXiv:2603.04883) give no explicit constant, so no rate can be computed from
   the statements. For an input of weight w >= 7 and rate R < 1, an output rate of 0.15 would
   need the constant hidden in O(n w^2 log w) to be below 6.67 / (49 ln 7) = 0.07.
4. **No general barrier exists at weight 6.** Weight-6 codes of rate above 0.15 exist (the
   merged [[72,12,6]] code), and Wang et al. (arXiv:2601.15446) note that weight reduction
   itself rules out any nontrivial asymptotic bound at check weight 5. Theorem 1 is a statement
   about one pipeline, not about weight-6 codes.

## Classical weight reduction before a product (Sabo et al., Section IV)

A row of weight w > 3 of a classical parity-check matrix is replaced by w - 2 rows of weight 3
on w - 3 new bits ("compressed"; the uncompressed version uses w - 1 new bits), columns
likewise; rank grows by the number of new bits, so k is unchanged (their Theorem 9). With
e = total number of new bits, an m x n matrix becomes (m + e) x (n + e) with row and column
weights <= 3, and the square hypergraph product has (n + e)^2 + (m + e)^2 qubits, check
weight <= 6 and the same K. Checked here on one instance: a [6,3,3] code with one weight-4 row
gives HGP [[45,9]] of weight 7, and after compression [[65,9]] of weight 6, rate 0.138; the
repo verifier accepts `wr_hgp_65_9_payload.json` (commutation, K = 9, weight 6, exact distance
3 for the row split used here; Sabo et al. report 4 for a better permutation).

The outputs are hypergraph or lifted products of matrices with row and column weight <= 3.
The hypergraph case is already closed upstream (rate <= 1/16 once d = omega(log n),
`brean0-hgp-weight6-rate-distance-barrier`). The lifted case is a subfamily of weight-(3,3)
lifted products, with n multiplied by ((n + e)^2 + (m + e)^2) / (n^2 + m^2); no separate
ceiling is proved here.

## Constructions surveyed (primary sources read in full text where quoted)

| Construction | Final check weight | Qubit degree | Qubits out | K | Distance |
| --- | --- | --- | --- | --- | --- |
| Hastings 2021, Thm 1 (arXiv:2102.10030) | w_X, w_Z <= 5 | q_X <= 3, q_Z <= 5 | N poly(w, q) polylog(N); >= (6l-3)x here | K | d / (poly polylog) |
| Hastings, copying + gauging only | w_X <= 3, w_Z <= q_Z q_X (1 + w_X) | q_X <= 3 | q_X N + E - n_X exactly | K | d_Z q_X; d_X / O(w_X) |
| Hastings, thickening by l | w_X + 1 or + 2; max(w_Z, q_X + 2) | q_Z reduced | l N + (l - 1) n_X exactly | K | d_X l; d_Z |
| Sabo et al. 2024, their run of Hastings's method (arXiv:2402.05228, Table III) | 6 to 8 | 6 (X), 3 (Z) | [[45,9,3]] -> [[2892,9,5]]; rates 0.0005 to 0.003 | K | measured |
| Sabo et al., classical reduction + HGP (Tables I, II, V, VI) | 6 | 3 + 3 | (n+e)^2 + (m+e)^2 | K | >= input; best rate 0.138 at [[65,9,4]] |
| Sabo et al., classical reduction + lifted product (Table IV) | 6 | 3 + 3 | [[260,58,<=6]] -> [[676,58,<=8]] | K | upper bounds only; best rate 0.086 |
| Wills, Lin, Hsieh 2023 (arXiv:2309.05541, Lemma 3.8, Tables 5 to 8) | O(1) (Hastings's steps) | O(1) | N poly(q_X, w_X, q_Z, w_Z); two thickenings l1, l2 | K | d / poly; soundness / poly |
| Hsieh, Li, Lin 2025 (arXiv:2510.09601, Thm 1.1) | 5 | 6 | O(n w^2 log w) | K | Omega(d / w) |
| same, Thm 1.2 (dense input, w = Omega(n)) | 6 | 6 | O(n^3) | K | Omega(n) |
| Yuan, Baspin, Williamson 2026 (arXiv:2603.04883, Thm I.1) | 6 | 6 total (4 per type) | O(w^4 q^4 n) | K | Omega(w q^2 d) |
| He, Liu 2025 (arXiv:2502.14372), reinforcement learning on hypergraph products | 6 | 3 | e.g. [[2500,100,16]] -> [[6100,100,16]] | K | reported |

Also read: Tan and Stambler (arXiv:2409.02193), which analyses the effective distance of
Hastings's weight-reduced codes under single-ancilla extraction and adds no new size formula;
Wang, Liu, Li, Kubica, Gu (arXiv:2601.15446): stabilizer codes of check weight <= 3 have
d <= 2, and a large subfamily of weight-4 CSS codes obeys k d^2 = O(n).

## Not verified / limits

- K preservation of each step is taken from the cited lemmas and confirmed on six inputs by
  exact GF(2) rank; it is not re-proved here.
- Coning is not implemented. "Coning only adds qubits" is from Hastings Lemma 8 item 1 and
  the matrices of Sabo et al.
- The ceilings in "What the counting does not exclude" are upper bounds from counting, not
  achievable rates.
- The task brief named the second paper's authors as Sabo, Gullans, Rengaswamy; arXiv:2402.05228
  is by Sabo, Gunderman, Ide, Vasmer and Dauphinais (PRX Quantum 5, 040302, checked on Crossref).

## Files

- `weight_reduction_overhead.py`: builds the X-reduced and thickened codes and checks every
  formula above; deterministic, about 1 s.
- `results.json`: its output.
- `wr_hgp_65_9_payload.json`: the weight-6 [[65,9,3]] code, in the repo verifier's format.
