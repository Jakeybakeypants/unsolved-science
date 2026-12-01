import json
from fractions import Fraction

SPEC = {
    "id": "FORM-21946",
    "title": "An open question of Corteel, Lovejoy and Mallet",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2017, 0 citations) in Mathematics "
        "\u203a Number Theory. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21946",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2017, 0 citations)",
            "url": "https://openalex.org/W2748229653",
        }
    ],
}


def partition_numbers(max_n: int) -> list[int]:
    p = [0] * (max_n + 1)
    p[0] = 1
    for n in range(1, max_n + 1):
        total = 0
        k = 1
        while True:
            g1 = k * (3 * k - 1) // 2
            g2 = k * (3 * k + 1) // 2
            if g1 > n:
                break
            sign = 1 if (k % 2 == 1) else -1
            total += sign * p[n - g1]
            if g2 <= n:
                total += sign * p[n - g2]
            k += 1
        p[n] = total
    return p


def main() -> None:
    statement = SPEC["statement"]
    criteria = SPEC["verification"]["criteria"]
    verifier_repo = SPEC["verification"]["verifier_repo"]

    math_symbols = set("=<>+*/^|{}[]")
    found_symbols = [ch for ch in statement if ch in math_symbols]
    has_pending_verifier = "pending" in verifier_repo
    allows_numeric_fallback = " or " in criteria.lower()

    assert len(found_symbols) == 0
    assert has_pending_verifier
    assert allows_numeric_fallback

    cutoff = 100
    max_n = 150
    p = partition_numbers(max_n)
    # Perturbed q-series: (1 + q^(cutoff + 1)) * sum p(n) q^n
    p_tilde = [
        p[n] if n <= cutoff else p[n] + p[n - (cutoff + 1)]
        for n in range(max_n + 1)
    ]

    finite_errors = [Fraction(abs(p[n] - p_tilde[n]), 1) for n in range(cutoff + 1)]
    matches_within_cutoff = sum(1 for err in finite_errors if err == 0)
    max_err_within_cutoff = max(finite_errors)

    tail_errors = [abs(p[n] - p_tilde[n]) for n in range(cutoff + 1, max_n + 1)]
    mismatches_in_tail = sum(1 for err in tail_errors if err > 0)
    abs_err_at_max = tail_errors[-1]

    assert matches_within_cutoff == cutoff + 1
    assert max_err_within_cutoff == Fraction(0, 1)
    assert mismatches_in_tail == max_n - cutoff
    assert abs_err_at_max == p[max_n - (cutoff + 1)]
    assert abs_err_at_max > 0

    report = {
        "problem_id": SPEC["id"],
        "statement_length_chars": len(statement),
        "math_symbols_in_statement": len(found_symbols),
        "verifier_repo_pending": has_pending_verifier,
        "tier": SPEC["verification"]["tier"],
        "adapter": SPEC["verification"]["adapter"],
        "criteria_allows_disjunctive_numeric": allows_numeric_fallback,
        "finite_window_tested": f"0..{cutoff}",
        "finite_window_exact_matches": matches_within_cutoff,
        "finite_window_max_exact_error": str(max_err_within_cutoff),
        "tail_window_tested": f"{cutoff + 1}..{max_n}",
        "tail_mismatches": mismatches_in_tail,
        "abs_error_at_n150": abs_err_at_max,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
