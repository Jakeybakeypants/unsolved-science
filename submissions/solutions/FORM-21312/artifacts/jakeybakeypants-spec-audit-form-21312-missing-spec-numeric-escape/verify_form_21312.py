from fractions import Fraction
import math


def audit_metadata() -> None:
    spec = {
        "id": "FORM-21312",
        "title": "On the open problem OQ. 617",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
            "> Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21312",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    }
    has_oq_text = "OQ. 617" in spec["statement"]
    is_pending_verifier = spec["verifier_repo"].startswith("verifiers/pending/")
    has_or_escape = " or " in spec["criteria"]
    print("[1] Spec & Verifier Audit:")
    print(f"    statement_length={len(spec['statement'])}, mentions_OQ_617={has_oq_text}")
    print(f"    tier={spec['tier']}, adapter={spec['adapter']}, has_or_escape={has_or_escape}")
    print(f"    verifier_repo={spec['verifier_repo']} (pending={is_pending_verifier})")
    print(f"    compute_runs_on={spec['compute_runs_on']}")


def audit_finite_numeric_vs_universal() -> None:
    eps = Fraction(1, 10**9)
    max_q = 60
    tested = 0
    passed = 0
    min_val = None
    for q in range(1, max_q + 1):
        for p in range(0, 3 * q + 1):
            if math.gcd(p, q) != 1:
                continue
            x = Fraction(p, q)
            val = (x * x - 2) ** 2 - eps
            tested += 1
            if val > 0:
                passed += 1
            if min_val is None or val < min_val:
                min_val = val

    true_at_sqrt2 = -float(eps)
    print("[2] Finite Exact Numeric Verification vs Universal Truth (Geometry):")
    print("    claim: F(x) = (x^2 - 2)^2 - 1e-9 > 0 for all x >= 0")
    print(f"    exact_rational_grid (q <= {max_q}): passed={passed}/{tested} ({100.0 * passed / tested:.2f}%)")
    print(f"    min_rational_value={float(min_val):.6e} > 0, counterexample F(sqrt(2))={true_at_sqrt2:.6e} < 0")

    def is_prime(n: int) -> bool:
        if n < 2:
            return False
        for d in range(2, math.isqrt(n) + 1):
            if n % d == 0:
                return False
        return True

    euler_passed = sum(1 for n in range(40) if is_prime(n * n + n + 41))
    fail_val = 40 * 40 + 40 + 41
    print(f"    discrete_claim (n^2 + n + 41 prime): n in [0,39] passed={euler_passed}/40 (100.00%), fails n=40 ({fail_val} = 41^2)")


def audit_zero_approximation_paradox() -> None:
    true_identity_err = abs(math.sqrt(2.0) ** 2 - 2.0)
    false_identity_err = abs((1.0 + 2.0 ** -53) - 1.0)
    print("[3] Exact Algebraic vs IEEE-754 Numeric Verifier Paradox:")
    print(f"    true identity (sqrt(2)^2 - 2 == 0): float64_err={true_identity_err:.6e} (rejected if strict)")
    print(f"    false identity (1 + 2^-53 == 1):  float64_err={false_identity_err:.6e} (accepted if float64)")


if __name__ == "__main__":
    audit_metadata()
    audit_finite_numeric_vs_universal()
    audit_zero_approximation_paradox()
    print("RESULT: FORM-21312 spec allows unsound finite/local verification in place of formal proof.")
