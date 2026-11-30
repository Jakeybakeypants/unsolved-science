# ARXM-30156: Open Problem 3.2 (minimum of the cevian sum and product) and Unsolved Problem 6 (polygon product identity)

Source: F. Smarandache, "Nine Solved and Nine Open Problems in Elementary Geometry", arXiv:1003.2153.

This note resolves two of the numbered questions of that collection under readings that are
stated explicitly below. It does not address the other open questions of the paper, and it
does not settle Open Problem 3 for arbitrary polygons or polyhedra.

## 0. What the source asks, and which reading is answered

**Problem 3 (solved in the source).** In a triangle `ABC` the cevians `AA'`, `BB'`, `CC'` meet at
`P`. The source shows `E(P) = PA/PA' + PB/PB' + PC/PC' >= 6` and
`F(P) = (PA/PA')(PB/PB')(PC/PC') >= 8`, with equality at the centroid.

**Open Problem 3.2 (quoted).** "Then let's generalize the problem in the 3D space, and consider
the polyhedron A1A2...An and the lines A1A1', A2A2', ..., AnAn' that intersect in a point P.
Similarly, calculate the minimum of the expressions E(P) and F(P)."

**Unsolved Problem 6 (quoted).** After proving, for cevians of a triangle through `P`,
`(PA/PA1)(PB/PB1)(PC/PC1) = (AB*BC*CA)/(A1B*B1C*C1A)`: "Generalize this problem for a polygon."

The source does not say where the points `A_i'` lie for a general polyhedron or polygon.
Three things are proved here.

* **Theorem A (simplex reading of 3.2).** `A_1...A_n` is a `d`-simplex (`n = d + 1`; `d = 3` is
  the tetrahedron) and `A_i'` is the point where the cevian through `A_i` and the interior
  point `P` meets the opposite facet. Then `min E = d(d+1)` and `min F = d^(d+1)`, both attained
  exactly at the centroid (for `F` when `d >= 2`). For the tetrahedron: `12` and `27`.
* **Theorem C (exit-point reading of 3.2, centrally symmetric polytopes).** `A_i'` is the point
  where the ray from `A_i` through the interior point `P` leaves the polytope. For a centrally
  symmetric convex polytope with `n` vertices, `min E = n` and `min F = 1`, attained exactly at
  the centre. For the cube: `8` and `1`; for the octahedron: `6` and `1`.
* **Theorem B (Unsolved Problem 6).** For a convex polygon with an odd number `n = 2k+1` of
  vertices, where the cevian from each vertex meets the opposite side, the triangle identity
  holds with an explicit correction factor (a product of area ratios, equivalently of sines),
  which equals `1` exactly when `k = 1`. The verbatim identity is false for `n >= 5`.

**Why a single answer for "a polyhedron" does not exist.** Only in a simplex is there a facet
opposite every vertex, so "cevian to the opposite face" has no meaning for, say, a cube. If
the points `A_i'` are prescribed in advance on faces, the `n` lines `A_iA_i'` are in general not
concurrent at all (already in a tetrahedron: four lines through the vertices and arbitrary
points of the opposite faces are pairwise skew in general). The reading that is always
well defined is the exit-point reading, where `P` is chosen first; then the lines are
concurrent by construction. Under it the minimum depends on the shape and is not a function
of `n` or of the dimension: Theorems A and C give `(12, 27)` for the tetrahedron (`n = 4`),
`(6, 1)` for the octahedron (`n = 6`) and `(8, 1)` for the cube (`n = 8`). For a simplex the two
readings coincide. Convex polytopes that are neither simplices nor centrally symmetric
(for example a square pyramid or a triangular prism) are **not** treated here.

Throughout, lengths are unsigned and `P` is an interior point; if `P` is on the boundary some
`PA_i'` vanishes and `E`, `F` are undefined.

## 1. Theorem A: simplices

Let `A_0, ..., A_d` be affinely independent points of `R^d`, `d >= 1`, `S` their convex hull,
and `P` an interior point of `S`. Write `P = sum_i l_i A_i` with `l_i > 0`, `sum_i l_i = 1`
(barycentric coordinates; they are unique and all positive exactly for interior points).

**Lemma 1.** The line `A_iP` meets the hyperplane of the facet opposite `A_i` in exactly one
point, `A_i' = sum_{j != i} (l_j / (1 - l_i)) A_j`. It lies in the relative interior of that
facet, `P` lies strictly between `A_i` and `A_i'`, and

    PA_i / PA_i' = (1 - l_i) / l_i.

*Proof.* Put `Q = sum_{j != i} (l_j/(1-l_i)) A_j`; note `0 < l_i < 1` because `d >= 1` and all
coordinates are positive. The coefficients of `Q` are positive and sum to `1`, so `Q` is in the
relative interior of the opposite facet. By construction `P = l_i A_i + (1 - l_i) Q`, so
`P` is on the segment `A_iQ`, strictly inside it, with
`P - A_i = (1 - l_i)(Q - A_i)` and `Q - P = l_i (Q - A_i)`. Hence
`PA_i / PQ = (1 - l_i)/l_i`. The line `A_iP` is not contained in the facet hyperplane (it
contains `A_i`, which is not on it), so it meets it only at `Q`; thus `A_i' = Q`. QED

**Theorem A.** With the notation above,

    E(P) = sum_i PA_i/PA_i' >= d (d + 1),        F(P) = prod_i PA_i/PA_i' >= d^(d+1).

Equality holds in the first inequality if and only if `P` is the centroid (`l_i = 1/(d+1)` for
all `i`). For `d >= 2` equality holds in the second if and only if `P` is the centroid; for
`d = 1`, `F(P) = 1` for every `P`. In particular `min E = d(d+1)` and `min F = d^(d+1)`.

*Proof.* Let `n = d + 1`. By Lemma 1, `E = sum_i (1 - l_i)/l_i` and `F = prod_i (1 - l_i)/l_i`.

*Sum.* For `x > 0`, `(1 - x)/x - (2n - 1 - n^2 x) = (n x - 1)^2 / x >= 0`, with equality
iff `x = 1/n`. Summing over `i` and using `sum l_i = 1`,
`E >= n(2n - 1) - n^2 = n(n - 1) = d(d+1)`, with equality iff every `l_i = 1/n`.

*Product.* If `d = 1`, `F = (l_1/l_0)(l_0/l_1) = 1 = 1^2`. Let `d >= 2`. For each `i`,
`1 - l_i = sum_{j != i} l_j` is a sum of `d` positive numbers, so by AM-GM

    1 - l_i >= d * (prod_{j != i} l_j)^(1/d),                                   (1)

with equality iff all `l_j`, `j != i`, are equal. Multiplying (1) over `i`, and noting that
each `l_j` occurs in exactly `d` of the products on the right,

    prod_i (1 - l_i) >= d^n * prod_j l_j,   that is   F >= d^n = d^(d+1).

Equality forces equality in (1) for every `i`. Given two indices `j, k`, pick `i` different
from both (possible because `n >= 3`); equality in (1) for this `i` gives `l_j = l_k`. So all
`l_i` are equal, hence equal to `1/n`. Conversely at the centroid every ratio is `n - 1 = d`,
so `E = d(d+1)` and `F = d^(d+1)`. QED

For `d = 2` this is the source's `6` and `8`; for the tetrahedron (`d = 3`) it gives `12` and `27`.

The inequality part (everything after Lemma 1) is formalized in `CevianMinimum.lean`:
`cevian_sum_ge`, `cevian_sum_eq_iff`, `cevian_prod_ge`, `cevian_prod_centroid`,
`cevian_prod_eq_iff` (the last with the hypothesis of at least three vertices). Lemma 1 itself
is not formalized.

## 2. Theorem C: centrally symmetric polytopes (exit-point reading)

Let `K` be a convex polytope in `R^m` with nonempty interior, symmetric about a point `O`
(`x in K` iff `2O - x in K`), with vertices `A_1, ..., A_n`. Then `n` is even and the vertices
come in antipodal pairs `A, A* = 2O - A`. For an interior point `P` and a vertex `A` let `A'`
be the point where the ray from `A` through `P` leaves `K`:

    A' = P + s (P - A),   s = max{ s >= 0 : P + s (P - A) in K }.

Since `P` is interior and `K` is compact, `0 < s < infinity`, and `PA/PA' = 1/s`.

**Lemma 2.** For an antipodal pair of vertices `A, A*` and any interior `P`,

    (PA/PA') * (PA*/PA*') >= 1,

with equality if and only if `P` lies on the segment `AA*`.

*Proof.* Translate so that `O = 0`, so `A* = -A`. `K` is a compact convex set, symmetric about
`0`, with `0` in its interior (the midpoint of `x` and `-x` for `x` in a small ball inside `K`),
so its Minkowski gauge `|x|_K = inf{ c > 0 : x in cK }` is a norm whose closed unit ball is
`K` and whose unit sphere is the boundary of `K`. Thus `|A|_K = 1`. Write
`A' = P + s(P - A)` and `B' = P + t(P + A)` for the two exit points, so the two ratios are
`1/s` and `1/t`. A direct expansion gives the identity

    (1 + t) A' - (1 + s) B' = -(s + t + 2 s t) A.                                (2)

Taking gauges and using `|A'|_K <= 1`, `|B'|_K <= 1`:

    s + t + 2 s t <= (1 + t) + (1 + s),   that is   s t <= 1.

So the product of the ratios, `1/(s t)`, is at least `1`.

Equality case. If `s t = 1`, divide (2) by `2 + s + t = s + t + 2st`:
`-A = w A' + (1 - w)(-B')` with `w = (1+t)/(2+s+t)` in `(0,1)`. Both `A'` and `-B'` are in `K`
and `-A` is a vertex, hence an extreme point, so `A' = -B' = -A`. Then `P` lies on the
segment from `A` to `A' = -A`. Conversely if `P` is on the open segment between `A` and `-A`,
the ray from `A` through `P` leaves `K` at `-A` (points beyond have gauge `> 1`) and
symmetrically, so the ratios are `PA/P(-A)` and `P(-A)/PA`, with product `1`. QED

**Theorem C.** For `K` as above and every interior `P`,

    E(P) = sum_i PA_i/PA_i' >= n,        F(P) = prod_i PA_i/PA_i' >= 1.

Both are equalities at `P = O`. `E(P) = n` only for `P = O`; `F(P) = 1` only for `P = O`
provided `n >= 4` (that is, `m >= 2`).

*Proof.* Group the vertices in `n/2` antipodal pairs with ratios `r, r*`. By Lemma 2,
`r r* >= 1`, so `F >= 1`, and `r + r* >= 2 sqrt(r r*) >= 2`, so `E >= n`. At `P = O` every
ray from `A` through `O` leaves at `A*` and every ratio is `1`.

If `F(P) = 1` then `r r* = 1` for every pair, so by Lemma 2 `P` lies on every segment `A A*`.
If `n >= 4` there are two pairs `A, A*` and `B, B*` with `B` different from `A` and `A*`; the
lines `AA*` and `BB*` are distinct and both pass through `O`, so they meet only at `O`, and
`P = O`. (No three vertices of a convex polytope are collinear, so the lines are distinct.)

If `E(P) = n` then `r + r* = 2` for every pair, and with `r r* >= 1` this gives
`(r - r*)^2 = (r + r*)^2 - 4 r r* <= 0`, so `r = r* = 1`; in particular `r r* = 1`. For
`n >= 4` the previous paragraph gives `P = O`. For `n = 2` (a segment), `r = 1` says `P` is the
midpoint. QED

Examples: cube `min E = 8`, `min F = 1`; regular octahedron `6` and `1`; any parallelepiped
`8` and `1`. The theorem is dimension free, so it also answers Open Problem 3.1 under the
same reading for centrally symmetric convex polygons (parallelograms, regular `2m`-gons, ...):
`min E = n`, `min F = 1`, at the centre only. Open Problem 3.1 for other polygons is not
addressed.

The norm inequality `s t <= 1` (from (2) to the display after it) is formalized in
`CevianMinimum.lean` as `chord_ratio_mul_ge_one_core`, in an arbitrary real normed space. The
passage from a polytope to its gauge norm and the equality case are proved only on paper.

## 3. Theorem B: Unsolved Problem 6 for odd polygons

Let `A_0 A_1 ... A_{n-1}` be a convex polygon listed counterclockwise, `n = 2k + 1 >= 3`,
indices modulo `n`. The side opposite `A_i` is `A_{i+k}A_{i+k+1}`. Let `P` be an interior point
such that, for every `i`, the line `A_iP` meets the opposite side in a point `A_i'` strictly
between `A_{i+k}` and `A_{i+k+1}`. (Such `P` form an open set, the intersection of the open
triangles `A_iA_{i+k}A_{i+k+1}`; it contains the centre of a regular polygon. It can be empty
for some polygons, and then the statement is vacuous.)

Put `a_i = A_i - P`, `[u, v] = u_1 v_2 - u_2 v_1`, and

    x_i = [a_i, a_{i+k}]   (twice the signed area of P A_i A_{i+k}),
    s_i = [a_i, a_{i+1}]   (twice the signed area of P A_i A_{i+1}).

**Lemma 3.** Under the hypothesis, all `s_i > 0` and all `x_i > 0`, and for every `i`

    PA_i / PA_i'                         = (x_i + x_{i+k+1}) / s_{i+k},
    A_{i+k}A_i' / A_i'A_{i+k+1}          = x_i / x_{i+k+1},
    A_{i+k}A_{i+k+1} / A_{i+k}A_i'       = (x_i + x_{i+k+1}) / x_i.

*Proof.* `s_j > 0` because `P` is interior to a convex polygon listed counterclockwise. Fix `i`
and write `a = a_i`, `b = a_{i+k}`, `c = a_{i+k+1}`, `x = [a, b] = x_i`,
`y = [c, a] = [a_{i+k+1}, a_{i+k+1+k}] = x_{i+k+1}` (because `i + 2k + 1 = i` modulo `n`), and
`s = [b, c] = s_{i+k} > 0`. The line `A_iP` meets the polygon in a chord with endpoints `A_i`
and `A_i'` (the point `A_i'` is on the boundary and differs from `A_i`, which is not on the
opposite side), and `P`, being interior, is strictly inside the chord. So there are `t > 0`
and, by hypothesis, `u` in `(0,1)` with

    A_i' - P = -t a = (1 - u) b + u c.

Taking `[a, .]` of both sides: `0 = (1 - u) x - u y`. Taking `[b, .]`: `t x = u s`.
From the second, `x = u s / t > 0`; from the first, `y = (1 - u) x / u > 0`, and then
`u = x/(x + y)`, `t = s/(x + y)`. Now `PA_i/PA_i' = 1/t`, `A_{i+k}A_i' = u * A_{i+k}A_{i+k+1}`
and `A_i'A_{i+k+1} = (1 - u) * A_{i+k}A_{i+k+1}`, which gives the three formulas. QED

**Theorem B.** Under the hypothesis,

1. (Ceva for odd polygons) `prod_i A_{i+k}A_i' / A_i'A_{i+k+1} = 1`;
2. `prod_i PA_i/PA_i' = prod_i (x_i + x_{i+k+1}) / prod_i s_i`;
3. the generalization of the source's identity:

       prod_i PA_i / PA_i'
         = [ prod_i A_{i+k}A_{i+k+1} / A_{i+k}A_i' ] * prod_i ( x_i / s_i )
         = [ prod_i A_{i+k}A_{i+k+1} / A_{i+k}A_i' ] * prod_i sin(angle A_iPA_{i+k}) / sin(angle A_iPA_{i+1}),

   where `x_i / s_i = area(P A_i A_{i+k}) / area(P A_i A_{i+1})`.

For `k = 1` (the triangle) `x_i = s_i`, the correction factor is `1`, and 3 is exactly the
source's identity `(PA/PA1)(PB/PB1)(PC/PC1) = (AB*BC*CA)/(A1B*B1C*C1A)`. For `n >= 5` the
identity without the correction factor is false in general.

*Proof.* 1: by Lemma 3 the product is `prod_i x_i / prod_i x_{i+k+1} = 1`, since
`i -> i + k + 1` is a permutation of the indices. 2: multiply the first formula of Lemma 3
over `i`; `i -> i + k` is a permutation. 3: multiply the third formula over `i` to get
`prod_i (x_i + x_{i+k+1}) / prod_i x_i` for the bracket, and compare with 2. For the sine
form, all angles `A_iPA_{i+k}` and `A_iPA_{i+1}` are in `(0, pi)` (the signed areas are
positive), `x_i = |a_i| |a_{i+k}| sin(angle A_iPA_{i+k})`,
`s_i = |a_i| |a_{i+1}| sin(angle A_iPA_{i+1})`, and
`prod_i |a_i||a_{i+k}| = prod_i |a_i|^2 = prod_i |a_i||a_{i+1}|`.

For the triangle, with `A = A_0, B = A_1, C = A_2`: the bracket is
`(A_1A_2/A_1A_0') (A_2A_0/A_2A_1') (A_0A_1/A_0A_2') = (BC/BA1)(CA/CB1)(AB/AC1)`, the source's
right-hand side.

Failure of the verbatim identity: for the regular pentagon with `P` the centre, each
`PA_i/PA_i' = 1/cos(36 deg) = sqrt(5) - 1`, so the left side is `(sqrt(5) - 1)^5 = 2.8854...`,
while each side ratio is `2` and the bracket is `32`. The correction factor is
`(sin 144 deg / sin 72 deg)^5 = (2 cos 72 deg)^5 = ((sqrt(5) - 1)/2)^5`, and
`32 * ((sqrt(5)-1)/2)^5 = (sqrt(5)-1)^5`, as it must be. QED

Part 1 is the known Ceva theorem for odd polygons (see Grunbaum and Shephard, "Ceva,
Menelaus, and the Area Principle", Math. Mag. 68 (1995) 254-268, doi:10.1080/0025570X.1995.11996330;
only the bibliographic record was checked, the article text was not consulted, and the proof
above is self-contained). Theorem B is not formalized in Lean; `check.py` verifies it in
exact rational arithmetic on a triangle, a pentagon and a heptagon, and in floating point on
2400 random odd polygons with up to 13 vertices.

**Remark (a simplex form of the identity).** In the setting of Theorem A, the barycentric
coordinate of `A_i'` in the opposite facet `F_i` with respect to a vertex `A_j` (`j != i`) is
`l_j/(1 - l_i)`, which is the ratio of `(d-1)`-volumes `vol(F_i with A_j replaced by A_i') / vol(F_i)`.
Hence for any permutation `p` of the indices with `p(i) != i` for all `i`,

    prod_i PA_i/PA_i' = prod_i (1 - l_i)/l_{p(i)} = prod_i vol(F_i) / vol(F_i with A_{p(i)} replaced by A_i').

For `d = 2` and `p` the cyclic shift this is again the source's identity.

## 4. What is and is not claimed

* Proved: Theorems A, B, C with the stated equality cases.
* Machine checked (Lean 4, Mathlib, no `sorry`, standard axioms only): the inequalities and
  equality cases of Theorem A in barycentric form, and the norm inequality behind Lemma 2.
  The geometric lemmas (Lemma 1, the gauge-norm reduction, Lemma 3) are proved on paper only.
* Not claimed: the minimum of `E` and `F` for convex polytopes that are neither simplices nor
  centrally symmetric; Open Problem 3.1 for general polygons; an identity for polygons with an
  even number of vertices (no side is opposite a vertex); any other numbered problem of the
  source.
* The simplex case is a short consequence of barycentric coordinates and AM-GM, and the
  bounds may well be known as exercises; no prior source was found or searched for
  systematically. The contribution is the explicit statement with equality cases, the
  centrally symmetric case, the polygon identity, and the formal check.

## 5. Files

* `CevianMinimum.lean`: Lean 4 formalization (check with `python tools/lean_check.py`).
* `check.py`: sanity script, seed 30156, about 5 s on one core; writes `results.json`.
* `results.json`: its output.
