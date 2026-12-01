import math
from fractions import Fraction


def phi_2(x: int, y: int) -> int:
    """Exact level-2 classical modular polynomial Phi_2(X, Y) in Z[X, Y]."""
    return (
        x**3
        + y**3
        - (x**2) * (y**2)
        + 1488 * ((x**2) * y + x * (y**2))
        - 162000 * (x**2 + y**2)
        + 40773375 * x * y
        + 8748000000 * (x + y)
        - 157464000000000
    )


def class_number_neg(disc: int) -> int:
    """Exact class number h(D) for negative discriminant D < 0 via reduced primitive forms."""
    if disc >= 0 or (disc % 4 not in (0, 1)):
        return 0
    count = 0
    max_a = math.isqrt((-disc) // 3)
    for a in range(1, max_a + 1):
        for b in range(-a, a + 1):
            num = b * b - disc
            denom = 4 * a
            if num % denom != 0:
                continue
            c = num // denom
            if a > c:
                continue
            if (abs(b) == a or a == c) and b < 0:
                continue
            if math.gcd(math.gcd(a, abs(b)), c) == 1:
                count += 1
    return count


def lagrange_eval(points: list[tuple[int, int]], x_val: int) -> Fraction:
    """Exact rational Lagrange interpolant P(x_val) through distinct integer x_i."""
    total = Fraction(0, 1)
    for i, (xi, yi) in enumerate(points):
        term = Fraction(yi, 1)
        for j, (xj, _) in enumerate(points):
            if i != j:
                term *= Fraction(x_val - xj, xi - xj)
        total += term
    return total


def main() -> None:
    spec = {
        "id": "FORM-22000",
        "title": "O-minimality and the Andre-Oort conjecture for C^n",
        "status": "open",
        "publication_year": 2011,
        "statement": (
            "Peer-reviewed open frontier (2011, 225 citations) in Mathematics > "
            "Number Theory. Ready for anti-loophole formalization, benchmarking, "
            "or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-22000",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "source_url": "https://doi.org/10.4007/annals.2011.173.3.11",
    }

    print("=== FORM-22000 Spec Audit Quantitative Repro ===")
    defects = []
    if spec["status"] == "open" and spec["publication_year"] == 2011:
        defects.append("status='open' contradicts cited 2011 Annals proof of Andre-Oort for C^n")
    if spec["verifier_repo"].startswith("verifiers/pending/"):
        defects.append(f"verifier missing ({spec['verifier_repo']})")
    if spec["tier"] == "tier1_formal" and spec["adapter"] == "exact_numeric_verifier":
        defects.append("tier/adapter mismatch: tier1_formal paired with exact_numeric_verifier")
    if " or " in spec["criteria"].lower() and "exact algebraic/numeric verification" in spec["criteria"].lower():
        defects.append("disjunctive 'OR' criterion allows finite exact numeric check instead of formal proof")
    for token in ("special subvariety", "j-invariant", "quadratic imaginary"):
        if token not in spec["statement"].lower():
            defects.append(f"statement omits mathematical definition: '{token}'")

    print(f"Detected specification defects: {len(defects)}")
    for idx, d in enumerate(defects, 1):
        print(f"  [{idx}] {d}")

    cm_pairs_phi2 = [
        ("j(rho)=0, j(sqrt(-3))=54000", 0, 54000),
        ("j(i)=1728, j(2i)=287496", 1728, 287496),
        ("j((1+sqrt(-7))/2)=-3375, j(sqrt(-7))=16581375", -3375, 16581375),
    ]
    print("\n[Loophole Demo 1] Finite exact integer checks (zero approximation):")
    for label, x_cm, y_cm in cm_pairs_phi2:
        res = phi_2(x_cm, y_cm)
        assert res == 0
        print(f"  Phi_2({x_cm}, {y_cm}) == {res}  [{label}]")

    target_cm_points = [
        (0, 1728),
        (-3375, 8000),
        (8000, -32768),
        (54000, 287496),
    ]
    print("\n[Loophole Demo 2] Non-special curve y = P(x) (deg_x=3, deg_y=1) passing k=4 CM points:")
    for x_pt, y_pt in target_cm_points:
        err = Fraction(y_pt, 1) - lagrange_eval(target_cm_points, x_pt)
        assert err == 0
        print(f"  Point ({x_pt}, {y_pt}): exact residual = {err}")
    x_extra, y_extra = -884736, -12288000
    extra_err = Fraction(y_extra, 1) - lagrange_eval(target_cm_points, x_extra)
    print(f"  Unseen CM point ({x_extra}, {y_extra}): residual = {extra_err} != 0 (non-special curve)")

    disc_counts = []
    total_cm = 0
    for d_abs in range(3, 501):
        d = -d_abs
        if d % 4 in (0, 1):
            h = class_number_neg(d)
            total_cm += h
            disc_counts.append((d, h))
    max_d, max_h = max(disc_counts, key=lambda item: item[1])
    print("\n[Loophole Demo 3] Unbounded CM point domain vs finite numeric checks:")
    print(f"  Primitive CM points for 3 <= |D| <= 500: {total_cm} across {len(disc_counts)} discriminants")
    print(f"  Max class number in range: h({max_d}) = {max_h}")
    print("  Conclusion: finite exact numeric/algebraic checks cannot verify universal Andre-Oort.")


if __name__ == "__main__":
    main()
