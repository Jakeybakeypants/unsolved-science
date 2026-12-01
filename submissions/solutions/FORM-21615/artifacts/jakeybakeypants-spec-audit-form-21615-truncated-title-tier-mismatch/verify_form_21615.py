import math

SPEC = {
    "id": "FORM-21615",
    "title": 'An Approach to the Fourth Problem in the Paper "Several New Unsolved Problems',
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "statement": (
        "Peer-reviewed open frontier (1999, 1 citations) in Mathematics \u203a "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21615",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    limit = math.isqrt(n)
    for d in range(3, limit + 1, 2):
        if n % d == 0:
            return False
    return True


def main() -> None:
    title = SPEC["title"]
    statement = SPEC["statement"]
    ver = SPEC["verification"]

    quote_count = title.count('"')
    assert quote_count % 2 == 1

    math_tokens = [
        "conjecture",
        "theorem",
        "prove",
        "equation",
        "prime",
        "integer",
        "divisor",
        "forall",
        "exists",
        "=",
    ]
    lower_stmt = statement.lower()
    matched_tokens = [tok for tok in math_tokens if tok in lower_stmt]
    assert len(matched_tokens) == 0

    assert ver["verifier_repo"].startswith("verifiers/pending/")
    assert ver["compute_runs_on"] == "contributor_local"
    assert ver["tier"] == "tier1_formal"
    assert ver["adapter"] == "exact_numeric_verifier"
    assert " or " in ver["criteria"]

    bounded_n = range(0, 40)
    bounded_results = [is_prime(n * n + n + 41) for n in bounded_n]
    bounded_pass_rate = sum(bounded_results) / len(bounded_results)
    counterexample_val = 40 * 40 + 40 + 41
    counterexample_is_prime = is_prime(counterexample_val)

    assert bounded_pass_rate == 1.0
    assert counterexample_val == 1681
    assert not counterexample_is_prime

    print("SPEC AUDIT PROOF FOR FORM-21615")
    print(f"1. Title quote count (odd => truncated): {quote_count}")
    print(f"   Title: {title}")
    print(f"2. Statement length: {len(statement)} chars; math tokens found: {len(matched_tokens)}")
    print(f"3. Tier/Adapter mismatch: tier={ver['tier']} vs adapter={ver['adapter']}")
    print(f"   Verifier repo: {ver['verifier_repo']} (runs on: {ver['compute_runs_on']})")
    print(
        "4. Finite exact-numeric vs universal formal proof gap (n^2 + n + 41): "
        f"n in [0, 39] exact pass rate={bounded_pass_rate * 100:.1f}% ({len(bounded_results)}/{len(bounded_results)}), "
        f"n=40 value={counterexample_val} (41^2), is_prime={counterexample_is_prime}"
    )


if __name__ == "__main__":
    main()
