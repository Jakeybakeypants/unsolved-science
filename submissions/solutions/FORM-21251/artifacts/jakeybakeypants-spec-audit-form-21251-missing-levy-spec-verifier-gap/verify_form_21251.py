import json
import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21251",
    "title": "Some answers to an open problem about Lévy process",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Probability Theory",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2008, 0 citations) in Mathematics › "
        "Probability Theory. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21251",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via "
            "reproducible PR."
        ),
    },
}


def cumulant(nu_components, order, t=Fraction(1)):
    if order % 2 == 1:
        return Fraction(0)
    return t * sum(w * (x ** order) for x, w in nu_components)


def moments_from_cumulants(cumulants, max_order):
    mu = [Fraction(1)]
    for n in range(1, max_order + 1):
        val = Fraction(0)
        for j in range(1, n + 1):
            val += math.comb(n - 1, j - 1) * cumulants[j] * mu[n - j]
        mu.append(val)
    return mu


def main():
    v = SPEC["verification"]
    is_pending_verifier = v["verifier_repo"].startswith("verifiers/pending/")
    has_concrete_math_spec = any(
        tok in SPEC["statement"].lower()
        for tok in ("triplet", "characteristic", "levy-khintchine", "integral", "=")
    )
    assert is_pending_verifier, "Expected pending verifier"
    assert not has_concrete_math_spec, "Expected generic unformalized statement"

    # Two distinct symmetric compound Poisson Levy processes:
    # nu_k = sum_j (w_j / 2) * (delta_{+x_j} + delta_{-x_j}), gamma=0, sigma=0.
    nu1 = [(Fraction(1), Fraction(10)), (Fraction(3), Fraction(1))]
    nu2 = [
        (Fraction(1, 2), Fraction(64, 7)),
        (Fraction(2), Fraction(59, 16)),
        (Fraction(4), Fraction(55, 448)),
    ]

    kappas_1 = {k: cumulant(nu1, k) for k in range(1, 9)}
    kappas_2 = {k: cumulant(nu2, k) for k in range(1, 9)}

    for k in range(1, 8):
        assert kappas_1[k] == kappas_2[k], f"Mismatch at cumulant {k}"

    moments_1 = moments_from_cumulants(kappas_1, 7)
    moments_2 = moments_from_cumulants(kappas_2, 7)
    assert moments_1 == moments_2, "Moments 0 through 7 must match identically"

    lam1 = sum(w for _, w in nu1)
    lam2 = sum(w for _, w in nu2)
    assert lam1 != lam2
    assert kappas_1[8] != kappas_2[8]

    p_zero_1 = math.exp(-float(lam1))
    p_zero_2 = math.exp(-float(lam2))
    survival_ratio = p_zero_1 / p_zero_2

    # Exactness contradiction for IEEE-754 numeric verification of exp(-lambda):
    # Any IEEE-754 float is a dyadic rational (p / 2**k), which cannot equal
    # transcendental exp(-11) with zero approximation.
    dyadic_approx = Fraction(p_zero_1)
    ulp_error_bound = math.ulp(p_zero_1)
    assert dyadic_approx.denominator > 0 and (dyadic_approx.denominator & (dyadic_approx.denominator - 1)) == 0
    assert ulp_error_bound > 0.0

    report = {
        "problem_id": SPEC["id"],
        "verifier_pending": is_pending_verifier,
        "statement_length_chars": len(SPEC["statement"]),
        "has_concrete_math_spec": has_concrete_math_spec,
        "tier": v["tier"],
        "adapter": v["adapter"],
        "matched_exact_cumulants_1_to_7": [str(kappas_1[k]) for k in range(1, 8)],
        "matched_exact_moments_1_to_7": [str(moments_1[k]) for k in range(1, 8)],
        "nu1_total_jump_rate": str(lam1),
        "nu2_total_jump_rate": str(lam2),
        "kappa8_nu1": str(kappas_1[8]),
        "kappa8_nu2": str(kappas_2[8]),
        "p_zero_t1_nu1": p_zero_1,
        "p_zero_t1_nu2": p_zero_2,
        "p_zero_ratio": round(survival_ratio, 6),
        "ieee754_ulp_at_exp_neg11": ulp_error_bound,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
