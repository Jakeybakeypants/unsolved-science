from fractions import Fraction
import json
import math

SPEC = {
    "id": "FORM-21287",
    "title": "A note on open problem OQ.511",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21287",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "agent_prompt_hint": (
        "Read source paper (https://openalex.org/W23193076) for FORM-21287 "
        "(Geometry & Topology), extract a loophole-free verifiable problem "
        "statement (exact_numeric_verifier), run attempts locally, and open a PR."
    ),
}


def check_spec_ambiguity() -> dict:
    stmt = SPEC["statement"]
    math_tokens = ["forall", "exists", "=", "<", ">", "OQ.511"]
    found_tokens = [tok for tok in math_tokens if tok in stmt]
    is_pending_verifier = SPEC["verification"]["verifier_repo"].startswith("verifiers/pending/")
    self_extracted = "extract" in SPEC["agent_prompt_hint"]
    return {
        "statement_chars": len(stmt),
        "math_tokens_in_statement": found_tokens,
        "pending_verifier": is_pending_verifier,
        "contributor_extracts_statement": self_extracted,
        "contributor_local_compute": SPEC["verification"]["compute_runs_on"] == "contributor_local",
    }


def demonstrate_exact_numeric_vs_tier1_loophole() -> dict:
    """
    Shows that 'exact numeric verification with zero approximation'
    (via exact Fraction arithmetic) can pass 100% of finite rational
    and uniform-grid checks while a universal tier1_formal claim is FALSE.
    Target false claim: P(x) = (x - 1/10007)^2 - 10^(-16) >= 0 for all x in [0, 1].
    """
    c = Fraction(1, 10007)
    eps = Fraction(1, 10**16)

    def poly(x: Fraction) -> Fraction:
        return (x - c) * (x - c) - eps

    # 1. Exact check over all reduced rationals p/q in [0, 1] with 1 <= q <= 150
    farey_count = 0
    farey_min = None
    for q in range(1, 151):
        for p in range(0, q + 1):
            if math.gcd(p, q) == 1:
                val = poly(Fraction(p, q))
                farey_count += 1
                if farey_min is None or val < farey_min:
                    farey_min = val

    # 2. Exact check over 5,001 uniform grid points k/5000 in [0, 1]
    grid_count = 0
    grid_min = None
    for k in range(5001):
        val = poly(Fraction(k, 5000))
        grid_count += 1
        if grid_min is None or val < grid_min:
            grid_min = val

    # 3. True counterexample at x* = 1/10007
    x_star = Fraction(1, 10007)
    counterexample_val = poly(x_star)

    return {
        "farey_points_tested": farey_count,
        "farey_pass_rate": 1.0 if farey_min >= 0 else 0.0,
        "farey_min_value": float(farey_min),
        "grid_points_tested": grid_count,
        "grid_pass_rate": 1.0 if grid_min >= 0 else 0.0,
        "grid_min_value": float(grid_min),
        "counterexample_x": str(x_star),
        "counterexample_value": float(counterexample_val),
        "universal_claim_is_true": counterexample_val >= 0,
    }


def demonstrate_irrational_geometry_gap() -> dict:
    """
    Geometry & Topology invariants frequently involve irrationals (e.g. sqrt(2)).
    Standard float64 fails 'zero approximation', while exact rational arithmetic
    cannot represent sqrt(2) directly.
    """
    diag_err = abs(math.sqrt(2.0) ** 2 - 2.0)
    return {
        "float64_sqrt2_sq_minus_2": diag_err,
        "satisfies_zero_approximation": diag_err == 0.0,
    }


if __name__ == "__main__":
    report = {
        "problem_id": SPEC["id"],
        "spec_ambiguity": check_spec_ambiguity(),
        "exact_numeric_vs_formal_proof": demonstrate_exact_numeric_vs_tier1_loophole(),
        "irrational_geometry_zero_approx_gap": demonstrate_irrational_geometry_gap(),
    }
    print(json.dumps(report, indent=2))
