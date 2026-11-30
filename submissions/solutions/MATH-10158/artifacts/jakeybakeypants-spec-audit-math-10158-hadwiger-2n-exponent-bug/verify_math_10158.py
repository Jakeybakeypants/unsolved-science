"""Verification of specification loopholes in MATH-10158.

Demonstrates:
1. The literal catalog statement ("at most 2n smaller copies") replaces 2^n with 2n
   (HTML <sup> tag stripping) and is FALSE for all n >= 3, refuted by the unit
   hypercube Q_n = [0, 1]^n.
2. "Smaller copies" omits the required positive-homothety constraint (lambda*K + t,
   0 < lambda < 1), allowing rotated copies to violate the vertex-separation bound.
3. Catalog metadata misclassifies Discrete Geometry as Numerical Analysis & Scientific
   Computing and assigns a pending numeric verifier to a universal theorem.
"""

import itertools
import math


def l_inf_distance(u: tuple[int, ...], v: tuple[int, ...]) -> int:
    return max(abs(a - b) for a, b in zip(u, v))


def audit_hypercube_counterexamples(max_n: int = 12) -> None:
    print("=== 1. Literal Bound (2n) vs. Hypercube Q_n Lower Bound (2^n) ===")
    print(f"{'n':>3} | {'Catalog 2n':>10} | {'Required 2^n':>12} | {'Deficit (2^n - 2n)':>18} | Status")
    print("-" * 72)
    for n in range(1, max_n + 1):
        catalog_bound = 2 * n
        required = 2 ** n
        deficit = required - catalog_bound
        status = "REFUTED (2^n > 2n)" if deficit > 0 else "holds for Q_n"
        print(f"{n:>3} | {catalog_bound:>10} | {required:>12} | {deficit:>18} | {status}")


def verify_n3_vertex_separation(eps: float = 1e-6) -> None:
    print("\n=== 2. Exact Vertex-Separation Proof for Q_3 = [0,1]^3 ===")
    n = 3
    lam = 1.0 - eps
    vertices = list(itertools.product((0, 1), repeat=n))
    min_pair_linf = min(
        l_inf_distance(u, v)
        for i, u in enumerate(vertices)
        for v in vertices[i + 1 :]
    )
    assert min_pair_linf == 1
    assert lam < min_pair_linf
    catalog_copies = 2 * n
    max_coverable = catalog_copies * 1
    print(f"Hypercube dimension n = {n}, vertex count |V(Q_3)| = {len(vertices)}")
    print(f"Minimum L_inf distance between distinct vertices = {min_pair_linf}")
    print(f"Positive homothety lambda*Q_3 + t (lambda = {lam:.6f} < 1) has L_inf width {lam:.6f} < 1")
    print("-> Max vertices covered per copy = 1")
    print(f"-> Max vertices covered by {catalog_copies} copies (catalog 2n) = {max_coverable} < {len(vertices)}")
    print(f"-> Deficit = {len(vertices) - max_coverable} uncovered vertices; literal 2n statement is FALSE for n >= 3.")


def verify_rotation_ambiguity() -> None:
    print("\n=== 3. Ambiguity of 'smaller copies' (Homothety vs. Rotation) ===")
    lam = 0.99
    inv_sqrt2 = 1.0 / math.sqrt(2.0)
    t = (0.5, -lam * inv_sqrt2, -0.1)
    pairs = [((0, y, z), (1, y, z)) for y, z in itertools.product((0, 1), repeat=2)]
    for idx, (u, v) in enumerate(pairs, 1):
        shift_y = u[1]
        shift_z = u[2]
        ty = t[1] + shift_y
        tz = t[2] + shift_z
        for p in (u, v):
            dx, dy, dz = p[0] - t[0], p[1] - ty, p[2] - tz
            a = (inv_sqrt2 * dx + inv_sqrt2 * dy) / lam
            b = (-inv_sqrt2 * dx + inv_sqrt2 * dy) / lam
            c = dz / lam
            assert 0.0 < a < 1.0 and 0.0 < b < 1.0 and 0.0 < c < 1.0
        if idx == 1:
            print(f"Explicit 45-deg rotated {lam}*Q_3 covers both {u} and {v} strictly in its interior.")
    print(f"All 8 vertices of Q_3 are covered by just {len(pairs)} rotated copies (< 2n = 6 < 2^n = 8),")
    print("demonstrating that omitting 'positive homothetic' breaks the vertex-separation argument.")


def main() -> None:
    audit_hypercube_counterexamples(max_n=12)
    verify_n3_vertex_separation()
    verify_rotation_ambiguity()
    print("\n=== 4. Metadata & Verifier Mismatch ===")
    print("Catalog subfield: 'Numerical Analysis & Scientific Computing'")
    print("Source anchor   : Wikipedia #Discrete_geometry")
    print("Verifier        : exact_numeric_verifier (verifiers/pending/math-10158)")
    print("Conclusion      : MATH-10158 is trivially falsifiable as stated (2n vs 2^n) and underspecified.")


if __name__ == "__main__":
    main()
