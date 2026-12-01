import fractions
import json
import math

SPEC = {
    "id": "FORM-21333",
    "title": "On the open problem OQ. 502",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
        "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21333",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2001, 0 citations)",
            "url": "https://openalex.org/W2292603140",
        }
    ],
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def main() -> None:
    statement = SPEC["statement"]
    verif = SPEC["verification"]

    # 1. Verify missing formal problem statement, pending verifier, and tier/adapter bypass
    formal_symbols = ("=", "<", ">", "forall", "exists", "oq. 502", "prove")
    symbol_hits = [tok for tok in formal_symbols if tok in statement.lower()]
    has_pending_verifier = verif["verifier_repo"].startswith("verifiers/pending/")
    has_or_bypass = (
        verif["tier"] == "tier1_formal"
        and verif["adapter"] == "exact_numeric_verifier"
        and " or exact algebraic/numeric verification" in verif["criteria"].lower()
    )

    assert len(symbol_hits) == 0, f"Unexpected formal tokens: {symbol_hits}"
    assert has_pending_verifier
    assert has_or_bypass

    # 2. Witness 1: Exact finite checks pass with zero approximation on a false universal claim
    finite_k = 40
    finite_results = [is_prime(n * n + n + 41) for n in range(finite_k)]
    finite_pass_rate = sum(finite_results) / finite_k
    counterexample_val = 40 * 40 + 40 + 41
    assert finite_pass_rate == 1.0
    assert not is_prime(counterexample_val)

    # 3. Witness 2: Exact rational polynomial aliasing (zero residual on K=15 nodes, factorial error off-grid)
    k_nodes = 15
    nodes = [fractions.Fraction(i) for i in range(1, k_nodes + 1)]

    def true_fn(x: fractions.Fraction) -> fractions.Fraction:
        return x * x + fractions.Fraction(1, 2)

    def spoofed_fn(x: fractions.Fraction) -> fractions.Fraction:
        residual_term = fractions.Fraction(1)
        for xi in nodes:
            residual_term *= (x - xi)
        return true_fn(x) + residual_term

    max_on_grid_error = max(abs(spoofed_fn(x) - true_fn(x)) for x in nodes)
    off_grid_x = fractions.Fraction(k_nodes + 1)
    off_grid_error = abs(spoofed_fn(off_grid_x) - true_fn(off_grid_x))
    assert max_on_grid_error == fractions.Fraction(0)
    assert off_grid_error == math.factorial(k_nodes)

    report = {
        "problem_id": SPEC["id"],
        "loophole_confirmed": True,
        "statement_char_len": len(statement),
        "formal_predicate_symbols_in_statement": len(symbol_hits),
        "verifier_repo": verif["verifier_repo"],
        "tier": verif["tier"],
        "adapter": verif["adapter"],
        "finite_bypass_demo": {
            "polynomial": "n^2 + n + 41",
            "exact_checked_cases": finite_k,
            "finite_pass_rate": finite_pass_rate,
            "first_counterexample_n": 40,
            "counterexample_value": counterexample_val,
            "universal_truth": False,
        },
        "exact_aliasing_demo": {
            "grid_points": k_nodes,
            "max_exact_on_grid_error": str(max_on_grid_error),
            "off_grid_x": str(off_grid_x),
            "off_grid_exact_error": int(off_grid_error),
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
