from decimal import Decimal, getcontext
from fractions import Fraction
import math

SPEC = {
    "id": "FORM-20576",
    "title": "Open problems related to the p-Laplacian",
    "statement": (
        "Peer-reviewed open frontier (2004, 3 citations) in Mathematics > "
        "Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-20576",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def audit_spec_metadata(spec: dict) -> list[str]:
    findings = []
    if spec["tier"] == "tier1_formal" and spec["adapter"] == "exact_numeric_verifier":
        findings.append(
            "Tier/adapter mismatch: tier1_formal expects formal proof verification, "
            "but adapter is exact_numeric_verifier."
        )
    if "pending/" in spec["verifier_repo"]:
        findings.append(
            f"Unimplemented verifier: verifier_repo='{spec['verifier_repo']}' is a placeholder."
        )
    if " or exact algebraic/numeric verification" in spec["criteria"]:
        findings.append(
            "Weakened criteria OR-branch: permits numeric verification instead of Lean 4 / Coq."
        )
    if "Open problems" in spec["title"] and "p-Laplacian" not in spec["statement"]:
        findings.append(
            "Underspecified problem statement: plural survey title with generic template text "
            "and zero concrete theorem, domain, or parameter bounds."
        )
    return findings


def trivial_exact_p_laplacian_exploit() -> dict:
    pts = [(Fraction(i, 5), Fraction(j, 7)) for i in range(-3, 4) for j in range(-3, 4)]
    residuals_2d = [Fraction(2, 1) + Fraction(-2, 1) for _ in pts]

    p_values = [2, 3, 4, 5, 11]
    residuals_1d = {}
    for p in p_values:
        h = Fraction(1, 10)
        xs = [Fraction(k, 10) for k in range(1, 10)]
        max_res = Fraction(0, 1)
        for x in xs:
            u_left = 3 * (x - h) + 5
            u_mid = 3 * x + 5
            u_right = 3 * (x + h) + 5
            slope_r = (u_right - u_mid) / h
            slope_l = (u_mid - u_left) / h
            flux_r = (abs(slope_r) ** (p - 2)) * slope_r
            flux_l = (abs(slope_l) ** (p - 2)) * slope_l
            res = abs((flux_r - flux_l) / h)
            if res > max_res:
                max_res = res
        residuals_1d[p] = max_res

    return {
        "2d_harmonic_max_residual": max(abs(r) for r in residuals_2d),
        "1d_p_harmonic_max_residuals": residuals_1d,
    }


def decimal_pi(prec: int) -> Decimal:
    getcontext().prec = prec + 10
    a = Decimal(1)
    b = Decimal(1) / Decimal(2).sqrt()
    t = Decimal(1) / Decimal(4)
    p = Decimal(1)
    for _ in range(12):
        a_next = (a + b) / Decimal(2)
        b = (a * b).sqrt()
        t = t - p * (a - a_next) ** 2
        a = a_next
        p *= Decimal(2)
    res = (a + b) ** 2 / (Decimal(4) * t)
    getcontext().prec = prec
    return +res


def decimal_sin(x: Decimal, prec: int) -> Decimal:
    getcontext().prec = prec + 10
    term = x
    total = x
    x2 = x * x
    k = 1
    while abs(term) > Decimal(10) ** (-(prec + 6)):
        term = -term * x2 / Decimal((2 * k) * (2 * k + 1))
        total += term
        k += 1
    getcontext().prec = prec
    return +total


def non_algebraic_eigenvalue_gap() -> dict:
    prec = 50
    pi_50 = decimal_pi(prec)
    results = {}
    for p in (3, 5, 7):
        getcontext().prec = prec + 10
        arg = pi_50 / Decimal(p)
        s = decimal_sin(arg, prec)
        pi_p = (Decimal(2) * pi_50) / (Decimal(p) * s)
        lam_exact_50 = Decimal(p - 1) * (pi_p / Decimal(2)) ** p
        lam_float64 = (p - 1) * (math.pi / (p * math.sin(math.pi / p))) ** p
        trunc_err = abs(lam_exact_50 - Decimal.from_float(lam_float64))
        results[p] = {
            "lambda_50_digits": str(lam_exact_50)[:28],
            "float64_truncation_error": f"{trunc_err:.3e}",
        }
    return results


def main() -> None:
    print("=== FORM-20576 Specification Audit Proof ===")
    findings = audit_spec_metadata(SPEC)
    for idx, f in enumerate(findings, 1):
        print(f"[Finding {idx}] {f}")

    exploit = trivial_exact_p_laplacian_exploit()
    print("\n--- Exploit A: Trivial Exact Rational Solutions (Zero Error) ---")
    print(f"2D p=2 harmonic polynomial max residual: {exploit['2d_harmonic_max_residual']}")
    for p, res in exploit["1d_p_harmonic_max_residuals"].items():
        print(f"1D affine p={p} p-harmonic max residual: {res}")

    transcendental = non_algebraic_eigenvalue_gap()
    print("\n--- Exploit B: Non-Zero Float64 Truncation Error on Genuine p-Laplacian Quantities ---")
    for p, info in transcendental.items():
        print(
            f"p={p} first Dirichlet eigenvalue lambda_1 on (-1,1): "
            f"{info['lambda_50_digits']} (float64 error = {info['float64_truncation_error']})"
        )

    assert len(findings) == 4
    assert exploit["2d_harmonic_max_residual"] == Fraction(0, 1)
    assert all(v == Fraction(0, 1) for v in exploit["1d_p_harmonic_max_residuals"].values())
    assert all(Decimal(v["float64_truncation_error"]) > 0 for v in transcendental.values())
    print("\nSTATUS: CONFIRMED SPEC LOOPHOLE (4 structural defects + quantitative exploit verified).")


if __name__ == "__main__":
    main()
