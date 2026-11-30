import re

TITLE = (
    "If ℵω is a strong limit cardinal, is 2^{\\aleph_\\omega} "
    "(see Singular cardinals hypothesis)?"
)
STATEMENT = (
    "If ℵω is a strong limit cardinal, is 2^{\\aleph_\\omega} "
    "(see Singular cardinals hypothesis)? The best bound, ℵω4, "
    "was obtained by Shelah using his PCF theory."
)
VERIFICATION = {
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/math-10467",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def main() -> None:
    print("=== MATH-10467 Spec Audit Verification ===")

    # 1. Verify the question lacks any relational predicate after 2^{\\aleph_\\omega}
    expr_match = re.search(r"2\^\{\\aleph_\\omega\}(.*)", TITLE)
    trailing = expr_match.group(1).strip() if expr_match else ""
    rel_ops = re.findall(
        r"(<|<=|>|>=|=|\\lt|\\le|\\gt|\\ge|\bless\s+than\b|\bequals?\b)",
        trailing,
    )
    print(f"[1] Trailing text after '2^{{\\aleph_\\omega}}': {trailing!r}")
    print(f"    Relational operators found after LHS: {len(rel_ops)}")
    assert len(rel_ops) == 0, "Expected missing relational predicate"

    # 2. Reproduce exact scraping defect: naive '<...' removal drops '< \\aleph_{\\omega_1}'
    wiki_question = (
        "If ℵω is a strong limit cardinal, is 2^{\\aleph_\\omega} "
        "< \\aleph_{\\omega_1} (see Singular cardinals hypothesis)?"
    )
    mangled = re.sub(r"<[^<>()]+\s*(?=\()", "", wiki_question)
    print(f"[2] Canonical question length: {len(wiki_question)} chars")
    print(f"    Catalog title length:      {len(TITLE)} chars")
    print(f"    Dropped predicate bytes:   {len(wiki_question) - len(TITLE)} chars")
    print(f"    Naive '<...' strip matches catalog title: {mangled == TITLE}")
    assert mangled == TITLE

    # 3. Verify subscript mangling of Shelah's PCF bound (ℵ_{ω_4} -> ℵω4)
    has_ambiguous_bound = "ℵω4" in STATEMENT
    print(f"[3] Mangled Shelah bound 'ℵω4' in statement: {has_ambiguous_bound}")
    print("    Missing subscript structure blurs aleph_{omega_4}, aleph_{omega^4}, and aleph_{omega*4}.")

    # 4. Demonstrate impossibility of 'exact_numeric_verifier' for transfinite cardinals
    max_float64_exp = 1023
    try:
        _ = 2.0 ** 1024
        overflows = False
    except OverflowError:
        overflows = True
    print(f"[4] Adapter: {VERIFICATION['adapter']!r}, repo: {VERIFICATION['verifier_repo']!r}")
    print(f"    IEEE-754 float64 overflows at 2^1024: {overflows} (max finite 2^k exponent k={max_float64_exp})")
    print("    Finite numeric verifiers only cover ordinals < aleph_0 and cannot evaluate 2^{aleph_omega} vs aleph_{omega_1} in ZFC.")
    print("RESULT: CONFIRMED SPEC LOOPHOLE (missing predicate + invalid numeric verifier adapter).")


if __name__ == "__main__":
    main()
