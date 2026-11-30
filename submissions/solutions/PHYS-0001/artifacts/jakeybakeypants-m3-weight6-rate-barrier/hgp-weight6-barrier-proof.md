# Hypergraph product codes with check weight <= 6 and rate >= 0.15 have distance O(log N)

Status: a written proof, checked by hand and exercised numerically (`m3_evidence.py hgp`), **not** machine-checked.
It is elementary and may well be folklore; we did not find it stated in the references listed at the end.
It does not prove PHYS-0001.M3. It rules out one route to it.

## Statement

Let H1 (m1 x n1) and H2 (m2 x n2) be binary matrices with m_i, n_i >= 1. Their hypergraph product
(Tillich and Zemor, arXiv:0903.0566) is the CSS code with

    H_X = [ H1 (x) I_n2 | I_m1 (x) H2^T ]        H_Z = [ I_n1 (x) H2 | H1^T (x) I_m2 ]

on N = n1 n2 + m1 m2 qubits. Write K for its number of logical qubits and D for its distance.

**Theorem.** If every row of H_X and of H_Z has weight at most 6 and K/N >= 0.15, then

    D <= max(128, log_{1.075} N + 3)  <=  max(128, 9.6 log2 N + 3).

So no family of hypergraph product codes with check weight <= 6 and rate >= 0.15 has D = Omega(sqrt N),
or even D = Omega(N^e) for any e > 0. The constants are not optimised.

The log N is real: if H1 = H2 is the vertex-edge incidence matrix of a 4-regular graph with v vertices
(rows = vertices, columns = edges), the product has check weight 4 + 2 = 6, N = 5 v^2,
K = (v+1)^2 + 1, rate above 0.2, and D = girth of the graph, which can grow like log v.
`m3_evidence.py hgp` checks K5 ([[125,37,3]]) and K4,4 ([[320,82,4]]).

## Notation and the three facts about the product that are used

For a binary matrix H with n columns: R(H) is its largest row weight, C(H) its largest column weight,
k(H) = n - rank H, d(H) the smallest weight of a nonzero vector of ker H (only used when k(H) >= 1),
and a(H) = k(H)/n the rate. Write R_i, C_i, k_i, d_i, a_i for H_i and k_i^T, d_i^T for H_i^T
(a code of length m_i), and r_i = rank H_i.

**(P1) Check weights.** Row (i, j) of H_X is (row i of H1) (x) e_j in the first block and
e_i (x) (column j of H2) in the second, so its weight is (weight of row i of H1) + (weight of column j of H2).
Likewise for H_Z. Hence the largest X-check weight is R1 + C2 and the largest Z-check weight is C1 + R2.
"All check weights <= 6" means

    R1 + C2 <= 6   and   C1 + R2 <= 6.

**(P2) Dimension.** K = k1 k2 + k1^T k2^T (Tillich and Zemor; rechecked by rank computation on 400 random
products in `m3_evidence.py hgp`).

**(P3) Distance upper bounds.** If k1 >= 1 and k2 >= 1 then D <= min(d1, d2).
If k1^T >= 1 and k2^T >= 1 then D <= min(d1^T, d2^T).

Proof of (P3). Let x in ker H1 have weight d1. Since ker H2 != 0 there are y in ker H2 and a position j
with y_j = 1. The Z-type vector z = (x (x) e_j, 0) satisfies H_X z = (H1 x) (x) e_j = 0.
It is not in the row space of H_Z: a vector of that row space has first block (I (x) H2^T) u, and applying
I (x) y^T to it gives (I (x) (H2 y)^T) u = 0, while I (x) y^T applied to x (x) e_j gives y_j x = x != 0.
So z is a logical operator of weight d1. Exchanging the roles gives an X-type logical operator
(e_i (x) y, 0) of weight d2. The second statement is the first one applied to H1^T and H2^T, because the
product of H1^T and H2^T is the same code with X and Z exchanged (its H_X is the H_Z above with the two
blocks swapped, and conversely). QED.

Two symmetries are used below. *Transposing* both matrices exchanges X and Z and keeps N, K, D and the
set of check weights; it exchanges (R_i, C_i) with (C_i, R_i) and k_i with k_i^T. *Swapping* the two
factors also exchanges X and Z up to a permutation of qubits; it exchanges the indices 1 and 2.

## Four lemmas on classical codes

Throughout, H has n >= 1 columns, R = R(H), C = C(H), k = k(H) >= 1, d = d(H), a = k/n.

**Lemma 1 (checks of weight <= 2).** If R <= 2 then k d <= n.

Proof. A row of weight 1 forces one bit to 0; a row of weight 2 forces two bits to be equal. Join two bits
when a weight-2 row contains both. ker H is the set of vectors that are constant on every connected
component and 0 on every component containing a forced bit. So k is the number of components with no
forced bit and d is the size of the smallest of them; they are disjoint, so k d <= n. QED.

**Lemma 2 (bits in at most one check).** If C <= 1 then d <= 2.

Proof. If some column is zero, that bit alone is a codeword and d = 1. Otherwise every bit is in exactly
one row. If some row contains two bits, those two bits form a codeword and d <= 2. Otherwise every bit is
alone in a row, which forces it to 0, so ker H = 0, contradicting k >= 1. QED.

**Lemma 3 (rate above 1 - 2/R forces bounded distance).** Let R >= 3 and define g(t) = t / (R(1 - t) - 1).
Let a* > 1 - 2/R and let c_0 = a*, c_{j+1} = g(c_j), and T the first index with c_T > (R-1)/(R+1).
If a >= a* then d <= 2 (1 + C)^T.

Proof. Removing linearly dependent rows changes neither ker H nor the bounds R and C, so assume the rows
of H are independent: H has r = n - k rows.

(3a) *If d >= 3 then a <= (R-1)/(R+1).* No column is zero (d >= 2). Let S be the set of bits of column
weight 1 and s = |S|. Two bits of S in the same row would be a codeword of weight 2, so the bits of S lie
in s distinct rows: s <= r. Counting the ones of H by columns and by rows, s + 2(n - s) <= R r, so
s >= 2n - R r. Hence 2n - R r <= r, that is r/n >= 2/(R+1) and a = 1 - r/n <= (R-1)/(R+1).

(3b) *Peeling step. If d >= 3 there is a matrix H' with independent rows, R(H') <= R, C(H') <= C,
k(H') = k, d(H') >= d/(1 + C) and a(H') >= g(a).* With S as above, let P be the s rows meeting S and let
H' be H with the rows P and the columns S deleted. The rows outside P are zero on S, so they stay
independent, and H' has r - s rows and n - s columns: k(H') = k. Restriction to the bits outside S maps
ker H onto ker H' bijectively: a row of P contains exactly one bit of S, whose value is the sum of the
other bits of that row, and the rows outside P do not see S. Given a codeword x' of H' of weight w, its
extension differs from it only on bits of S whose row meets the support of x'; each bit of x' is in at
most C rows, so the extension has weight at most (1 + C) w. Hence d <= (1 + C) d(H').
Finally n - s <= R r - n = n (R(1 - a) - 1), so a(H') = k/(n - s) >= a / (R(1 - a) - 1) = g(a).

Now suppose a >= a* and d > 2 (1 + C)^T. Apply (3b) repeatedly to get H = H^(0), H^(1), ..., H^(T) with
distances d_j >= d/(1 + C)^j > 2, so every step is allowed and (3a) applies to every H^(j):
a_j <= (R-1)/(R+1). On [0, (R-1)/(R+1)] the function g is increasing (its denominator is positive and
decreasing there), so by induction a_j >= c_j for j <= T. Then a_T >= c_T > (R-1)/(R+1), contradicting
(3a). QED.

The two instances used (exact arithmetic in `m3_evidence.py hgp`):

* R = 3, a* = 0.35: c = 7/20, 7/19, 7/17, 7/13 > 1/2, so T = 3 and, for C <= 3, **d <= 128**.
* R = 4, a* = 0.52: c = 13/25, 13/23, 13/17 > 3/5, so T = 2 and, for C <= 3, **d <= 32**.

**Lemma 4 (bits in at most two checks).** If C <= 2 then d <= max(2/a, 2 log_{1+a/2} n + 3).

Proof. First a statement about graphs.

(4a) *A finite multigraph G (loops and parallel edges allowed) with V vertices and at least (1+e)V edges,
e > 0, contains a cycle of length at most 2 log_{1+e} V + 3.* Choose a nonempty vertex set W, minimal under
inclusion, such that the induced graph G[W] has at least (1+e)|W| edges; the whole vertex set qualifies,
so W exists. For a nonempty S strictly inside W, minimality gives G[W \ S] fewer than (1+e)|W \ S| edges,
so more than (1+e)|S| edges of G[W] touch S; for S = W at least (1+e)|W| edges do. If G[W] has a loop or
two parallel edges there is a cycle of length <= 2. Otherwise G[W] is a simple graph containing a cycle
(it has more edges than a forest on W); let g be its girth. Fix a vertex v of W and let B_j be the set of
vertices of G[W] at distance <= j from v. Every edge touching B_j has both ends in B_{j+1}. If g > 2j + 3,
the graph induced on B_{j+1} is a tree: it is connected, and an edge xy outside a breadth-first tree
would close a cycle of length <= 2(j+1) + 1 with the tree paths from v to x and to y. A tree on B_{j+1}
has |B_{j+1}| - 1 edges, so (1+e)|B_j| <= |B_{j+1}| - 1, that is |B_{j+1}| > (1+e)|B_j|. This holds for
j = 0, ..., J - 1 where J = floor((g-2)/2) (then 2(J-1) + 3 < g), so (1+e)^J <= |B_J| <= V and
g <= 2J + 3 <= 2 log_{1+e} V + 3.

(4b) Assume, as in Lemma 3, that H has r = n - k independent rows; deleting rows keeps column weights
<= 2. Build a multigraph G with one vertex per row and one extra vertex *; a column of weight 2 is an edge
between its two rows, a column of weight 1 an edge from its row to *, a zero column a loop at *.
A vector x lies in ker H exactly when every row-vertex has even degree in the edge set supp(x); the degree
at * is then even too. So ker H is the cycle space of G and d is the length of a shortest cycle of G
(a loop counts 1, a pair of parallel edges 2). G has n edges and V = n - k + 1 = n(1 - a) + 1 vertices.
If n >= 2/a then V <= n(1 - a/2) <= n, so G has at least V/(1 - a/2) >= (1 + a/2)V edges and (4a) gives
d <= 2 log_{1+a/2} n + 3. If n < 2/a then d <= n < 2/a. QED.

`m3_evidence.py hgp` tests Lemmas 1, 2, 3a, 3b and 4 against exhaustively computed k and d on tens of
thousands of random small matrices (fixed seed). That is a guard against slips, not a proof.

## Proof of the theorem

Assume all check weights are <= 6, K/N >= 0.15 and, for contradiction with the bound, D >= 129.

**Step 0.** By (P2), K/N = (k1 k2 + k1^T k2^T)/(n1 n2 + m1 m2) is at most the larger of
k1 k2/(n1 n2) and k1^T k2^T/(m1 m2). Transposing both matrices if necessary, a1 a2 >= 0.15.
So a1, a2 >= 0.15, k1, k2 >= 1, and by (P3) d1, d2 >= D >= 129.

**Step 1.** If R_i <= 2, Lemma 1 gives a_i <= 1/d_i <= 1/129 < 0.15. So R1, R2 >= 3, and (P1) gives
C2 <= 6 - R1 <= 3 and C1 <= 6 - R2 <= 3. If C_i <= 1, Lemma 2 gives d_i <= 2. So C1, C2 >= 2, and (P1)
gives R1 <= 6 - C2 <= 4 and R2 <= 4.

**Step 2: C1 = C2 = 2.** Lemma 4 with a_i >= 0.15 (the bound decreases in a) gives
d_i <= max(13.4, 2 log_{1.075} n_i + 3). As d_i >= 129 the second term is the larger one, and since
min(n1, n2)^2 <= n1 n2 <= N,

    D <= min(d1, d2) <= 2 log_{1.075} min(n1, n2) + 3 <= log_{1.075} N + 3.

**Step 3: some C_i = 3.** Swapping the factors if necessary, C2 = 3 (the swap keeps a1 a2 >= 0.15).
Then R1 <= 6 - C2 = 3, so R1 = 3, and Lemma 3 (R = 3, C = C1 <= 3, d1 > 128) gives a1 < 0.35.
Hence a2 >= 0.15/a1 > 0.42. If R2 were 3, Lemma 3 (R = 3, C = C2 = 3, d2 > 128) would give a2 < 0.35.
So R2 = 4, hence C1 <= 6 - R2 = 2, so C1 = 2, and Lemma 3 (R = 4, C = 3, d2 > 32) gives a2 < 0.52.

The rows of H1^T are the columns of H1 and have weight <= C1 = 2. If k1^T >= 1 and k2^T >= 1 then
d1^T >= D >= 129 by (P3) and Lemma 1 gives k1^T <= m1/129, so k1^T k2^T <= m1 m2/129; if one of them is 0
this holds trivially. Using m_i >= r_i = n_i(1 - a_i),

    K/N <= k1 k2/(n1 n2 + m1 m2) + (m1 m2/129)/(n1 n2 + m1 m2)
        <  a1 a2 / (1 + (1 - a1)(1 - a2)) + 1/129.

The first term increases with a1 and with a2, so K/N < 0.35 * 0.52/(1 + 0.65 * 0.48) + 1/129
= 12395/84624 < 0.1465 < 0.15, a contradiction.

So D >= 129 is only possible in Step 2, where D <= log_{1.075} N + 3. QED.

## What the theorem does not say

* It is about the product with its standard generators H_X, H_Z. Other products (lifted, balanced), or
  hypergraph products followed by weight reduction, are not covered.
* It does not say that weight <= 6 with rate >= 0.15 and D = Omega(sqrt N) is impossible for CSS codes in
  general. We know of no such impossibility result and no such construction.
* At larger weight the product does work: with H1 = H2 a (3,6)-regular parity-check matrix of full rank
  and linear distance (Gallager's ensemble; existence is classical and is not re-proved here), (P1) gives
  weight 9, (P2) gives rate 0.25/1.25 = 0.2, and Tillich and Zemor's theorem gives D = Theta(sqrt N).
  The same counting as in Step 3 with caps 1/3 and 1/2 on the classical rates shows where weight 6 fails:
  the best the caps allow is 1/13 (both row weights 3), 1/8 (row weights 3 and 4) or 1/5 (both 4, which
  forces column weight 2 and therefore cycle codes). Weights 7 and 8 are not settled here.

## References (each checked at export.arxiv.org on 2026-11-30)

* J.-P. Tillich, G. Zemor, "Quantum LDPC codes with positive rate and minimum distance proportional to
  n^{1/2}", arXiv:0903.0566.
* S. Bravyi, A. W. Cross, J. M. Gambetta, D. Maslov, P. Rall, T. J. Yoder, "High-threshold and low-overhead
  fault-tolerant quantum memory", arXiv:2308.07915 (the bivariate bicycle codes of the distance table).
