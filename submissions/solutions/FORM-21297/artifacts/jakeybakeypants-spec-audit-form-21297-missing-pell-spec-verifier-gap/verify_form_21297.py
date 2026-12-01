import json
import math

SPEC = {
    "id": "FORM-21297",
    "title": "On the open problem OQ.756, or some Pell equations",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics > "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21297",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2002, 0 citations)",
            "url": "https://doi.org/10.5555/607048.607151",
        }
    ],
}


def fundamental_pell_solution(d: int) -> tuple[int, int]:
    """Compute minimal positive integer (x, y) for x^2 - d*y^2 = 1 via continued fraction."""
    a0 = math.isqrt(d)
    if a0 * a0 == d:
        raise ValueError("d must be non-square")
    m, k, a = 0, 1, a0
    p_prev, p_curr = 1, a0
    q_prev, q_curr = 0, 1
    while p_curr * p_curr - d * q_curr * q_curr != 1:
        m = k * a - m
        k = (d - m * m) // k
        a = (a0 + m) // k
        p_prev, p_curr = p_curr, a * p_curr + p_prev
        q_prev, q_curr = q_curr, a * q_curr + q_prev
    return p_curr, q_curr


def bounded_numeric_search_exists(d: int, y_max: int) -> bool:
    """Bounded exact integer search for x^2 - d*y^2 = 1 with 1 <= y <= y_max."""
    for y in range(1, y_max + 1):
        rhs = 1 + d * y * y
        x = math.isqrt(rhs)
        if x * x == rhs:
            return True
    return False


def main() -> None:
    stmt = SPEC["statement"]
    ver = SPEC["verification"]
    doi_url = SPEC["sources"][0]["url"]

    has_equation = "=" in stmt
    mentions_oq756 = "OQ.756" in stmt
    mentions_pell = "Pell" in stmt
    has_pending_verifier = ver["verifier_repo"].startswith("verifiers/pending/")
    uses_dummy_doi_prefix = "/10.5555/" in doi_url
    allows_numeric_disjunction = (
        ver["tier"] == "tier1_formal"
        and ver["adapter"] == "exact_numeric_verifier"
        and " or exact algebraic/numeric verification" in ver["criteria"]
    )

    assert not has_equation, "Expected no mathematical equation in statement"
    assert not mentions_oq756, "Expected OQ.756 to be absent from statement"
    assert not mentions_pell, "Expected Pell equation text to be absent from statement"
    assert has_pending_verifier
    assert uses_dummy_doi_prefix
    assert allows_numeric_disjunction

    y_bound = 50_000
    d_values = [2, 61, 109, 157]
    results = []
    for d in d_values:
        x_fund, y_fund = fundamental_pell_solution(d)
        assert x_fund * x_fund - d * y_fund * y_fund == 1
        found_bounded = bounded_numeric_search_exists(d, y_bound)
        results.append({
            "d": d,
            "x_fund": x_fund,
            "y_fund": y_fund,
            "found_within_y_5e4": found_bounded,
        })

    false_negatives = sum(1 for r in results if not r["found_within_y_5e4"])
    assert false_negatives == 3

    trivial_x, trivial_y, trivial_d = 3, 2, 2
    trivial_residual = trivial_x * trivial_x - trivial_d * trivial_y * trivial_y - 1
    assert trivial_residual == 0

    report = {
        "problem_id": SPEC["id"],
        "statement_length_chars": len(stmt),
        "statement_equations_count": stmt.count("="),
        "oq756_defined_in_statement": mentions_oq756,
        "pell_defined_in_statement": mentions_pell,
        "verifier_pending": has_pending_verifier,
        "synthetic_doi_10_5555": uses_dummy_doi_prefix,
        "tier_adapter_mismatch": allows_numeric_disjunction,
        "bounded_search_y_max": y_bound,
        "pell_false_negatives_at_y_5e4": false_negatives,
        "pell_examples": results,
        "trivial_exact_witness_residual": trivial_residual,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
