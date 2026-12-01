import math
from fractions import Fraction


def audit_spec() -> dict:
    spec = {
        "id": "FORM-21336",
        "title": "On the open problem OQ. 504",
        "domain": "Formal Sciences",
        "field": "Mathematics",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
            "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-21336",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via reproducible PR."
            ),
            "compute_runs_on": "contributor_local",
        },
    }

    criteria = spec["verification"]["criteria"].lower()
    has_formal_bypass = " or " in criteria
    is_pending_verifier = spec["verification"]["verifier_repo"].startswith("verifiers/pending/")
    is_local_only = spec["verification"]["compute_runs_on"] == "contributor_local"
    tier_adapter_mismatch = (
        spec["verification"]["tier"] == "tier1_formal"
        and spec["verification"]["adapter"] == "exact_numeric_verifier"
    )
    math_tokens = ["forall", "exists", " = ", " < ", " > ", " + ", " <= ", " >= "]
    math_token_count = sum(1 for tok in math_tokens if tok in spec["statement"].lower())

    return {
        "statement_chars": len(spec["statement"]),
        "math_token_count": math_token_count,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "has_formal_bypass": has_formal_bypass,
        "is_pending_verifier": is_pending_verifier,
        "is_local_only": is_local_only,
    }


def check_finite_exact_soundness_gap() -> dict:
    moser_passes = 0
    moser_first_fail = None
    for n in range(1, 10):
        exact_regions = Fraction(math.comb(n, 4) + math.comb(n, 2) + 1, 1)
        conjectured = Fraction(2 ** (n - 1), 1)
        if exact_regions == conjectured:
            moser_passes += 1
        elif moser_first_fail is None:
            moser_first_fail = (n, int(exact_regions), int(conjectured))

    budget = 1000
    exact_passes = 0
    for n in range(1, budget + 1):
        val = Fraction((n - 1001) ** 2 - (n - 1000), 1)
        if val > 0:
            exact_passes += 1
    counterexample_val = Fraction((1001 - 1001) ** 2 - (1001 - 1000), 1)

    return {
        "moser_prefix_passes": moser_passes,
        "moser_first_fail": moser_first_fail,
        "bounded_budget": budget,
        "bounded_exact_passes": exact_passes,
        "bounded_counterexample_n": 1001,
        "bounded_counterexample_val": int(counterexample_val),
    }


def check_zero_approximation_geometry_conflict() -> dict:
    n_samples = 1000
    pythag_nonzero = 0
    circle_nonzero = 0
    altitude_nonzero = 0
    max_abs_err = 0.0
    false_positives_under_eps = 0
    eps = 1e-12

    for k in range(1, n_samples + 1):
        s = k / 1000.0
        a = s * math.sqrt(2.0)
        b = s * math.sqrt(3.0)
        c = s * math.sqrt(5.0)
        err_p = abs((a * a + b * b) - (c * c))
        if err_p != 0.0:
            pythag_nonzero += 1
        max_abs_err = max(max_abs_err, err_p)

        c_fake = c + 1e-13
        if c_fake != c and abs((a * a + b * b) - (c_fake * c_fake)) <= eps:
            false_positives_under_eps += 1

        area = math.pi * (s * s)
        circ = 2.0 * math.pi * s
        err_c = abs(4.0 * math.pi * area - circ * circ)
        if err_c != 0.0:
            circle_nonzero += 1

        h = (math.sqrt(3.0) / 2.0) * s
        err_a = abs(h * h - 0.75 * (s * s))
        if err_a != 0.0:
            altitude_nonzero += 1

    return {
        "n_samples": n_samples,
        "pythag_zero_approx_failures": pythag_nonzero,
        "circle_zero_approx_failures": circle_nonzero,
        "altitude_zero_approx_failures": altitude_nonzero,
        "max_pythag_err": max_abs_err,
        "false_positives_at_1e_12": false_positives_under_eps,
    }


def main() -> None:
    s = audit_spec()
    g = check_finite_exact_soundness_gap()
    z = check_zero_approximation_geometry_conflict()

    print("=== FORM-21336 Spec Audit Quantitative Proof ===")
    print(f"[1] Statement chars={s['statement_chars']}, math_tokens={s['math_token_count']}")
    print(
        f"    tier_adapter_mismatch={s['tier_adapter_mismatch']}, "
        f"has_formal_bypass={s['has_formal_bypass']}, "
        f"is_pending_verifier={s['is_pending_verifier']}, "
        f"is_local_only={s['is_local_only']}"
    )
    print(
        f"[2] Moser circle exact prefix passes={g['moser_prefix_passes']}/5 "
        f"(100.0%), first failure at n={g['moser_first_fail'][0]}: "
        f"{g['moser_first_fail'][1]} != {g['moser_first_fail'][2]}"
    )
    print(
        f"    Bounded-N exact check: {g['bounded_exact_passes']}/{g['bounded_budget']} "
        f"(100.0%) pass with exact Fraction arithmetic, "
        f"yet false at n={g['bounded_counterexample_n']} "
        f"(h={g['bounded_counterexample_val']})"
    )
    print(
        f"[3] Zero-approximation failure rate on true Geometry & Topology identities "
        f"(N={z['n_samples']}):"
    )
    print(
        f"    Pythagorean (irrational legs): {z['pythag_zero_approx_failures']}/{z['n_samples']} "
        f"({100.0 * z['pythag_zero_approx_failures'] / z['n_samples']:.1f}% rejected)"
    )
    print(
        f"    Circle (4*pi*A - C^2): {z['circle_zero_approx_failures']}/{z['n_samples']} "
        f"({100.0 * z['circle_zero_approx_failures'] / z['n_samples']:.1f}% rejected)"
    )
    print(
        f"    Equilateral altitude: {z['altitude_zero_approx_failures']}/{z['n_samples']} "
        f"({100.0 * z['altitude_zero_approx_failures'] / z['n_samples']:.1f}% rejected)"
    )
    print(
        f"    If tolerance eps=1e-12 is added: "
        f"{z['false_positives_at_1e_12']}/{z['n_samples']} perturbed false claims pass."
    )


if __name__ == "__main__":
    main()
