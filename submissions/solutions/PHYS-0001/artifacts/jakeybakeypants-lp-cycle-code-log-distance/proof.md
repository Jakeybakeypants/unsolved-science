# Lifted-product codes with check weight <= 6 and design rate >= 0.15 have distance O(log n)

Status: a written proof, checked by hand and exercised numerically (`lp_cycle.py`), **not** machine-checked.
It is elementary and may be folklore; we did not find it stated in the references listed at the end.
It does **not** prove PHYS-0001.M3. It closes one route to it: the "(2,4)" lifted products, over every finite
group, abelian or not. What it leaves open is listed in the last section.

## Setting

G is a finite group of order l and R = F_2[G]. A is an m1 x n1 matrix over R and B an m2 x n2 matrix over R.
A acts on column vectors from the left, B on row vectors from the right; left and right multiplication
commute. The lifted product LP(A, B) (Panteleev and Kalachev, arXiv:2012.04068 and arXiv:2111.03654) is the
CSS code on the qubits Q1 + Q2, Q1 = R^{n1 x n2}, Q2 = R^{m1 x m2}, with

    d1(u, w) = A u + w B      (the X-checks, one per basis element of R^{m1 x n2})
    d2(v)    = (v B, A v)     (the Z-checks: the images of the basis elements v of R^{n1 x m2})

and d1 d2 = AvB + AvB = 0. So H_X is the matrix of d1, the rows of H_Z span im d2, and

    n = (n1 n2 + m1 m2) l,    d_Z = min{ |z| : d1 z = 0, z not in im d2 },    d_X likewise with X and Z exchanged.

For G = 1 this is the hypergraph product. The weight of an element of R is the number of group elements in
it; the weight of a row or column of A is the sum over its entries. The X-check (i1, j2, h) has weight
(weight of row i1 of A) + (weight of column j2 of B); the Z-check (j1, i2, h) has weight
(weight of column j1 of A) + (weight of row i2 of B), when no two terms cancel. The **design rate** is
1 - (number of checks)/n = (n1 - m1)(n2 - m2)/(n1 n2 + m1 m2); the true rate is at least this.

`lp_cycle.py selftest` builds the merged code [[1100, 226, 8]] of phase-shift-lab from these formulas and
gets the same rows of H_X and H_Z, so the conventions agree with the code already in the repository.

## Theorem 1 (short codewords of the factor give logical operators)

Let C_A = { x in R^{n1} : A x = 0 }. Suppose a set X of nonzero vectors of C_A, each of weight <= t, spans
an F_2-subspace W of C_A with

    n2 dim W > m2 dim C_A.

Then d_Z <= t. Symmetrically, with C_B = { y in R^{n2} (row vectors) : y B^* = 0 }, where B^* is the
n2 x m2 matrix with (B^*)_{j,i} = (B_{i,j}) with every group element inverted: if vectors of weight <= t
span W' in C_B with n1 dim W' > m1 dim C_B, then d_X <= t.

Proof. For x in R^{n1} and 1 <= j <= n2 let x e_j in R^{n1 x n2} be the matrix whose column j is x and whose
other columns are 0. If x in C_A then d1(x e_j, 0) = (A x) e_j = 0, so (x e_j, 0) commutes with all X-checks,
and its weight is |x|.

Which vectors (u, 0) lie in im d2? (u, 0) = d2(v) = (vB, Av) means Av = 0 and u = vB. Av = 0 says that every
column of v lies in C_A, so v ranges over C_A^{m2}, a space of dimension m2 dim C_A. Hence

    T = { u : (u, 0) in im d2 } = { vB : v in C_A^{m2} }   has dimension <= m2 dim C_A.

The space W^{n2} = { u : every column of u lies in W } has dimension n2 dim W > dim T, so some u in W^{n2}
is not in T. u is a sum of vectors x e_j with x in X. If all of those were in T, u would be. So some
(x e_j, 0) with x in X is in ker d1 and not in im d2: a Z-type logical operator of weight |x| <= t.

For d_X: an X-type operator x is in the kernel of H_Z iff d2^T x = 0, and is a stabilizer iff x in im d1^T.
d2^T(u, w) at the Z-check (j1, i2, h) is the sum of u over the qubits (j1, j2, hg), g in B_{i2,j2}, plus a
term in w. For u = e_{j1} y (row j1 equal to y, other rows 0) and w = 0 this vanishes for all (i2, h) iff
y B^* = 0, i.e. y in C_B. And d1^T(s) = (u, 0) forces the Q2-part of d1^T(s) to vanish, which says that every
row of s (s in R^{m1 x n2}) lies in C_B; so the stabilizers of the form (u, 0) have dimension <= m1 dim C_B.
The counting is then the same. QED.

Remarks. (i) Nothing is assumed about G, about weights, or about the base size. (ii) For G = 1 and W = C_A
this is the usual bound d <= d(ker H1) for hypergraph products (when n2 > m2). (iii) In a lifted product a
codeword of the factor need not give a nontrivial logical operator, which is how lifted products beat the
classical distance of their factors; the theorem says that this cannot happen for *all* vectors of a set
spanning more than the fraction m2/n2 of C_A.

## Column weight 2: the factor is the cycle code of a graph

Suppose every column of A has weight exactly 2. Let Gamma_A be the multigraph with vertex set
{1..m1} x G (V = m1 l vertices) and edge set {1..n1} x G (E = n1 l edges), the edge (j, h) joining the two
vertices (i, g h) for the two terms (i, g) of column j. (Two equal terms would cancel, so there are no
loops; parallel edges can occur.) Then C_A is the cycle space of Gamma_A, of dimension

    beta = E - V + c,   c = number of connected components.

Define

    t*(A; m2/n2) = the least t such that the cycles of Gamma_A of length <= t span a space of
                   dimension > (m2/n2) beta.

By Theorem 1, **d_Z <= t*(A; m2/n2)**; likewise d_X <= t*(B; m1/n1) with the graph Gamma_B of B^*.
t* is computable: `lp_cycle.py` computes it from breadth-first trees (Lemma 3 below) and also exhibits
the logical operator.

**Lemma 2 (many short cycles).** Let Gamma be a multigraph with V vertices and cyclomatic number beta >= 1,
and 0 <= rho < 1. Put delta = (1 - rho) beta / V. Then Gamma has more than rho beta linearly independent
cycles, each of length at most

    L(delta, V) = max( 1/delta, 2 log_{1+delta} V + 1 )        (for delta <= 1; use delta = 1 if larger).

Proof. Put s = floor(rho beta) + 1 <= beta. Build Gamma = H_0, H_1, ..., H_s: take a shortest cycle Z_i of
H_i and delete one of its edges e_i to get H_{i+1}. Deleting an edge of a cycle lowers the cyclomatic
number by exactly 1, so beta(H_i) = beta - i >= beta - floor(rho beta) >= (1 - rho) beta > 0 for i <= s - 1,
and the cycle exists. Z_i contains e_i and no Z_j with j > i does, so Z_0, ..., Z_{s-1} are independent.
It remains to bound the girth of a multigraph H on at most V vertices with beta(H) >= delta V.
The cyclomatic numbers beta_c of the components of H add up to beta(H) and their vertex numbers V_c to at
most V, so some component has beta_c >= delta V_c, beta_c >= 1. If beta_c = 1 its cycle has length
<= V_c <= 1/delta. If beta_c >= 2, delete vertices of degree <= 1 repeatedly: this keeps beta_c and leaves
a connected graph with V' <= V_c vertices and V' + beta_c - 1 edges, of average degree
2 + 2(beta_c - 1)/V' >= 2 + beta_c/V_c >= 2 + delta. If it has parallel edges its girth is 2. Otherwise
it is a simple graph of average degree dbar >= 2 + delta, and the Moore bound for irregular graphs (Alon,
Hoory, Linial 2002: a graph with average degree dbar >= 2 and girth g has at least n_0(dbar, g) vertices,
n_0(d, 2r+1) = 1 + d sum_{i<r} (d-1)^i, n_0(d, 2r) = 2 sum_{i<r} (d-1)^i) gives V' >= (dbar - 1)^r for
g = 2r + 1 and V' >= 2 (dbar - 1)^{r-1} for g = 2r, hence g <= 2 log_{dbar - 1} V' + 1 in both cases
when dbar - 1 <= 2 (and the bound only improves for larger dbar). QED.

**Theorem 2 (logarithmic distance).** Let every column of A and of B have weight exactly 2, and
n1 > m1, n2 > m2. Put rho_i = m_i/n_i. Then

    d_Z <= L( (1 - rho_2)(1 - rho_1)/rho_1 , m1 l ),     d_X <= L( (1 - rho_1)(1 - rho_2)/rho_2 , m2 l ).

In particular, if all rows of A and B have weight 4 (the "(2,4)" lifted products; rho_i = 1/2,
check weight 6, design rate 1/5), then for every finite group G and every base size

    d <= 2 log_{1.5}(m l) + 1 <= 3.42 log2(n) + 1,     m = min(m1, m2).

Proof. beta >= E - V = (1/rho_1 - 1) V, so delta = (1 - rho_2) beta / V >= (1 - rho_2)(1 - rho_1)/rho_1 and
L is decreasing in delta. Lemma 2 with rho = rho_2 gives more than rho_2 beta independent cycles of length
<= L, and Theorem 1 applies. For rho_i = 1/2: delta >= 1/2, L = max(2, 2 log_{1.5} V + 1), and
m l <= n. QED.

In the (2,4) case with Gamma_A connected the same proof gives a better base: beta = V + 1, at most
floor(beta/2) edges are deleted before the last cycle is taken, each graph H_i is connected with at least
2V - (V + 1)/2 edges, so its average degree is at least 3 - 1/V (and deleting vertices of degree 1 does not
lower an average degree >= 2), and d_Z <= 2 log_{2 - 1/V}(V) + 1.

**Corollary 3 (weight 6, design rate 0.15).** Let LP(A, B) have all check weights <= 6 (no cancellation),
every row and column of A and B of weight >= 2, and design rate >= 0.15. Then every column of A and B has
weight exactly 2 (after transposing both matrices if n_i < m_i, which exchanges X and Z), and

    d <= 2 log_{1.3}(n) + 1 <= 5.3 log2(n) + 1.

So no family of such codes has d = Omega(sqrt n), or d = Omega(n^e) for any e > 0.

Proof. The design rate is positive, so n1 - m1 and n2 - m2 have the same sign; transposing both matrices
gives the same code with X and Z exchanged, so assume n_i > m_i. Write R_i, C_i for the largest row and
column weights. Check weights <= 6 mean R_1 + C_2 <= 6 and C_1 + R_2 <= 6. With C_i >= 2 this gives R_i <= 4.
Counting the terms of A by rows and by columns, m1 R_1 >= (number of terms) >= 2 n1, so rho_1 >= 2/R_1 >= 1/2,
and likewise rho_2 >= 1/2. The design rate is (1 - rho_1)(1 - rho_2)/(1 + rho_1 rho_2), decreasing in each
rho_i. If some column of A had weight >= 3 then R_2 <= 3, rho_2 >= 2/3 and the design rate would be at most
(1/2)(1/3)/(1 + 1/3) = 1/8 < 0.15; the same for B. So all columns have weight 2.
From (1 - rho_1)(1 - rho_2) >= 0.15 (1 + rho_1 rho_2) >= 0.15 * 1.25 = 0.1875 and rho_2 >= 1/2 we get
(1 - rho_1)/2 >= 0.15(1 + rho_1/2), i.e. rho_1 <= 0.35/0.575 < 0.609, and the same for rho_2. Hence both
deltas in Theorem 2 are at least 0.1875/0.609 > 0.30, and L(0.30, V) = max(3.4, 2 log_{1.3} V + 1) with
V <= n. QED.

## Lemma 3 (how t* is computed)

For a vertex r of a multigraph fix a breadth-first tree of its component, with tree paths P(x) from r.
For a non-tree edge e = (x, y) let w(r, e) = P(x) + e + P(y) (mod 2) and level(r, e) = depth(x) + depth(y) + 1.
Then the span of all cycles of length <= t equals the span of { w(r, e) : level(r, e) <= t }, over all r, e.

Proof. w(r, e) is the mod-2 edge set of a closed walk of length level(r, e) <= t: an even subgraph with at
most t edges, hence a sum of edge-disjoint cycles of length <= t. Conversely let Z be a cycle of length
<= t and r a vertex of Z. Summing P(x) + e + P(y) over the edges e = (x, y) of Z gives Z, because every
vertex of Z lies on two of its edges; the terms of tree edges vanish. For an edge of Z joining the vertices
at positions i and i + 1 along Z from r, depth(x) <= i and depth(y) <= |Z| - i - 1, so the level is <= |Z|.
QED.

## Proposition 4 (abelian or nearly abelian groups: bounded distance)

Let every column of A have weight 2, let the base graph of A (the graph for l = 1: m1 vertices, n1 edges,
the voltages forgotten) and Gamma_A be connected, and let G have an abelian subgroup of index q. If
n2 >= 2 m2 and l >= 2q + 2 then

    d_Z <= 4 (2q - 1)(2 m1 - 1),

a bound that does not depend on l. For abelian G (q = 1) this is d_Z <= 4 (2 m1 - 1): 4 for a 1 x 2 base.
The same holds for d_X with B.

Proof. Fix a spanning tree of the base graph and a base vertex v0. The b0 = n1 - m1 + 1 non-tree edges give
free generators x_1..x_b0 of F = pi_1(base graph), each a closed walk of length <= 2(m1 - 1) + 1. The
voltages give a homomorphism phi: F -> G, onto because Gamma_A is connected, and the closed walks of
Gamma_A at a lift of v0 are the lifts of the words in N = ker phi. Every cycle of Gamma_A is a sum of such
closed walks, so the cycle space is the image of N under the homomorphism "edge set mod 2".
Let H be an abelian subgroup of index q and F' = phi^{-1}(H), a subgroup of index q in F, free of rank
r = q(b0 - 1) + 1, with a Schreier basis of words of length <= 2q - 1 in the x_i. phi(F') is abelian, so
[F', F'] is contained in N, and N/[F', F'] is a subgroup of F'/[F', F'] = Z^r, so it is generated by at
most r elements. [F', F'] is generated by the F'-conjugates of the commutators of basis elements; the lift
of a conjugate u c u^{-1} is, mod 2, the lift of c from another start vertex, a closed walk of length at
most 4(2q - 1)(2 m1 - 1). So the cycles of at most that length span a subspace of codimension <= r in the
cycle space, whose dimension is beta = (n1 - m1) l + 1. Theorem 1 applies when n2 (beta - r) > m2 beta, which
follows from beta > 2r, i.e. (n1 - m1)(l - 2q) > 1. QED.

So lifts over abelian groups, dihedral groups, or Z_p : Z_q with q fixed and p growing all have bounded
distance; logarithmic growth needs groups without abelian subgroups of bounded index, and Theorem 2 caps
those too.

## Numerical evidence (results.json; none of it is needed for the proofs)

* `theorem-check`: 400 random lifted products with column weight 2 (base sizes up to 3 x 6, mixed row
  weights, groups Z_1 (hypergraph products), Z_2, Z_3, Z_5, Z_2^2, D_3, D_4, D_5, Z_7:Z_3, SL(2,3)), exact
  d_Z and d_X by exhaustive search: never above t*, equal to t* in 537 of 800 sectors.
* `scan`, `best`: weight-6, rate >= 0.2 codes over cyclic, Z_a x Z_a, dihedral, Z_p : Z_q and SL(2,p) groups
  with l from 14 to 336, bases 1 x 2 (n = 5 l) and 2 x 4 (n = 20 l), exact distances. See README.md for the
  table. The distances never exceed t* and stay between 2 and 10 up to n = 6720.

## Relation to other PHYS-0001 work (checked 2026-11-30)

* Open pull request 2978 (SwordTM) proves in Lean that, for the 2 x 4 single-element ("monomial") base and
  under the hypothesis that certain quotients of the entries of A generate G, every cycle of one slice
  graph is a nontrivial logical operator, so d <= girth = O(log n) (the Moore bound step is a remark there,
  not formalized). That result came first and is machine-checked for its case. Theorem 1 here is a
  different argument (a dimension count instead of an invariance argument) and gives what 2978 does not:
  no generation hypothesis, any base shape m x n and any entries (so also the 1 x 2 binomial codes of pull
  request 1359, and irregular rows), the sharper per-code bound t*, the classification of Corollary 3, and
  the constant bound of Proposition 4 for abelian and nearly abelian groups. Without a hypothesis a single
  shortest cycle need not be a logical operator; what is always true is that some cycle of length <= t* is.
  Where the hypothesis of 2978 holds, its bound (the girth) is at least as strong as t*.
* The merged dead end of SwordTM (pull request 2915, groups of order 12 to 26, d <= 6, "the claim that the
  short cycle is always non-trivial is empirical") is explained by Theorem 1 and Proposition 4.
* Pull request 1359 (sefikaozturk) states without proof that its 1 x 2 family has d = O(log n); Theorem 2
  proves it. Its three codes are rebuilt by `lp_cycle.py crosscheck`: d = t* = 8, 9, 10.
* Our earlier hypergraph-product barrier (jakeybakeypants-m3-weight6-rate-barrier) is the case G = 1, with
  the true rate instead of the design rate.

## What is not proved

* PHYS-0001.M3 itself. This is a barrier for one class, not a construction and not a general impossibility.
* Lifted products whose rate >= 0.15 does not come from counting checks. Corollary 3 uses the design rate.
  A lifted product with square or nearly square factors (for instance the two-block group-algebra and
  bivariate bicycle codes, which are LP(a, b) with 1 x 1 factors of weight 3, design rate 0) can have many
  redundant checks; those codes are not covered, and for them no o(sqrt n) bound is known to us.
* Rows or columns of weight 0 or 1 in A or B, and codes in which terms cancel, are excluded by assumption
  in Corollary 3 (Theorems 1 and 2 do not need this).
* Balanced products that are not lifted products, and weight reduction applied to a heavier good code, are
  outside the statement.
* Whether the logarithm is attained: the distances found are far below sqrt n, but we prove no lower bound.
* The constants are not optimised.

## References (arXiv ids checked at export.arxiv.org, the DOI at api.crossref.org, on 2026-11-30)

* P. Panteleev, G. Kalachev, "Quantum LDPC Codes with Almost Linear Minimum Distance", arXiv:2012.04068.
* P. Panteleev, G. Kalachev, "Asymptotically Good Quantum and Locally Testable Classical LDPC Codes",
  arXiv:2111.03654 (weight far above 6; not a weight-6 family).
* J.-P. Tillich, G. Zemor, "Quantum LDPC codes with positive rate and minimum distance proportional to
  n^{1/2}", arXiv:0903.0566.
* H.-K. Lin, L. P. Pryadko, "Quantum two-block group algebra codes", arXiv:2306.16400.
* N. P. Breuckmann, J. N. Eberhardt, "Balanced Product Quantum Codes", arXiv:2012.09271.
* N. Alon, S. Hoory, N. Linial, "The Moore Bound for Irregular Graphs", Graphs and Combinatorics 18 (2002)
  53-57, doi:10.1007/s003730200002. Only the title, authors and journal were checked at Crossref; the
  statement used in Lemma 2 is quoted from memory of the paper and was not re-read (the publisher page is
  behind a login from this machine).
