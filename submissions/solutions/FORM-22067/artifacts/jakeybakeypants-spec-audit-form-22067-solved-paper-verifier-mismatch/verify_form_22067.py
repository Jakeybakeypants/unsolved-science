from fractions import Fraction
import math

SPEC = {
    "id": "FORM-22067",
    "title": "The Andre-Oort conjecture for A_g",
    "status": "open",
    "source_doi": "https://doi.org/10.4007/annals.2018.187.2.2",
    "publication_year": 2018,
    "statement": (
        "Peer-reviewed open frontier (2018, 121 citations) in Mathematics > "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-22067",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def class_number(disc: int) -> int:
    """Exact class number h(D) of primitive binary quadratic forms for D < 0."""
    if disc >= 0 or (disc % 4 not in (0, 1)):
        raise ValueError("Invalid negative discriminant")
    count = 0
    max_a = int((abs(disc) / 3.0) ** 0.5) + 1
    for a in range(1, max_a + 1):
        for b in range(-a, a + 1):
            num = b * b - disc
            if num % (4 * a) != 0:
                continue
            c = num // (4 * a)
            if c < a:
                continue
            if (abs(b) == a or a == c) and b < 0:
                continue
            if math.gcd(a, abs(b), c) != 1:
                continue
            count += 1
    return count


def poly_add(p: list[Fraction], q: list[Fraction]) -> list[Fraction]:
    n = max(len(p), len(q))
    return [
        (p[i] if i < len(p) else Fraction(0)) + (q[i] if i < len(q) else Fraction(0))
        for i in range(n)
    ]


def poly_mul(p: list[Fraction], q: list[Fraction]) -> list[Fraction]:
    res = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            res[i + j] += a * b
    return res


def horner_value(p: list[Fraction], x: Fraction) -> Fraction:
    acc = Fraction(0)
    for coeff in reversed(p):
        acc = acc * x + coeff
    return acc


def lagrange_interpolate(points: list[tuple[int, int]]) -> list[Fraction]:
    poly = [Fraction(0)]
    for i, (xi, yi) in enumerate(points):
        basis = [Fraction(1)]
        denom = Fraction(1)
        for j, (xj, _) in enumerate(points):
            if i != j:
                basis = poly_mul(basis, [Fraction(-xj), Fraction(1)])
                denom *= Fraction(xi - xj)
        scaled = [c * Fraction(yi) / denom for c in basis]
        poly = poly_add(poly, scaled)
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def phi2(x: int, y: int) -> int:
    """Classical modular polynomial Phi_2(X, Y) for A_1 x A_1."""
    return (
        x**3
        + y**3
        - (x**2) * (y**2)
        + 1488 * x * y * (x + y)
        - 162000 * (x**2 + y**2)
        + 40773375 * x * y
        + 8748000000 * (x + y)
        - 157464000000000
    )


def main() -> None:
    print("=== Spec Audit Repro: FORM-22067 ===")
    print(f"Status in catalog : {SPEC['status']} (source: {SPEC['source_doi']})")
    print(f"Verifier repo     : {SPEC['verifier_repo']} (adapter: {SPEC['adapter']})")
    print(f"Statement length  : {len(SPEC['statement'])} chars (generic template, no theorem stated)")

    # 1. Show unbounded algebraic degree [Q(j(tau_D)) : Q] = h(D) across CM points
    h1_discs = []
    max_h = 0
    max_h_disc = -3
    for d in range(-3, -2001, -1):
        if d % 4 not in (0, 1):
            continue
        h = class_number(d)
        if h == 1:
            h1_discs.append(d)
        if h > max_h:
            max_h = h
            max_h_disc = d

    assert len(h1_discs) == 13
    print(f"\n[1] Unbounded CM point complexity even at g=1:")
    print(f"    Discriminants with h(D)=1 (|D|<=2000): {len(h1_discs)} -> {h1_discs}")
    print(f"    Max class number for |D|<=2000: h({max_h_disc}) = {max_h}")
    print("    No finite exact numeric check can cover infinitely many CM points or all g >= 1.")

    # 2. Genuine special subvariety Phi_2(X, Y) = 0 vs. fake interpolating curve Y - P(X) = 0
    assert phi2(0, 54000) == 0
    assert phi2(1728, 1728) == 0

    # Five exact rational CM pairs in A_1 x A_1 (j-invariants for D = -3, -4, -7, -8, -11, -12)
    cm_pairs = [
        (0, 1728),
        (1728, -3375),
        (-3375, 8000),
        (8000, -32768),
        (-32768, 54000),
    ]
    interp_p = lagrange_interpolate(cm_pairs)
    deg_x = len(interp_p) - 1
    residuals = [Fraction(y) - horner_value(interp_p, Fraction(x)) for x, y in cm_pairs]
    assert all(r == 0 for r in residuals)
    assert deg_x == 4

    print("\n[2] Exact-numeric verifier soundness failure on A_1 x A_1:")
    print(f"    Genuine special curve check: Phi_2(0, 54000) = {phi2(0, 54000)}, Phi_2(1728, 1728) = {phi2(1728, 1728)}")
    print(f"    Non-special curve Y - P(X) = 0 of (deg_X={deg_x}, deg_Y=1) through {len(cm_pairs)} CM points:")
    print(f"    Exact rational residuals: {[str(r) for r in residuals]} (max abs error = 0)")
    print("    Every special curve in A_1 x A_1 is vertical, horizontal, or Phi_N(X,Y)=0 (deg_X = deg_Y = psi(N)).")
    print("    Thus Y - P(X) = 0 is provably non-special yet passes finite exact algebraic verification with 0 error.")


if __name__ == "__main__":
    main()
