import json
from fractions import Fraction

SPEC = {
    "id": "FORM-21294",
    "title": "On the open problem OQ.701",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics "
        "\u203a Geometry & Topology. Ready for anti-loophole "
        "formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21294",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2002, 0 citations)",
            "url": "https://doi.org/10.5555/607048.607131",
        }
    ],
}


def audit_spec_structure(spec: dict) -> dict:
    stmt = spec["statement"]
    ver = spec["verification"]
    doi_url = spec["sources"][0]["url"]
    math_rel_symbols = sum(stmt.count(ch) for ch in "=<>+*/^\u2200\u2203\u2208\u211d\u2124\u2115")
    return {
        "statement_len": len(stmt),
        "oq701_defined_in_statement": "OQ.701" in stmt,
        "math_relational_symbol_count": math_rel_symbols,
        "uses_non_resolving_10_5555_prefix": "/10.5555/" in doi_url,
        "verifier_is_pending": ver["verifier_repo"].startswith("verifiers/pending/"),
        "tier_adapter_mismatch": (
            ver["tier"] == "tier1_formal"
            and ver["adapter"] == "exact_numeric_verifier"
            and " or exact algebraic/numeric verification" in ver["criteria"]
        ),
    }


def demo_exact_numeric_false_positive() -> dict:
    def poly_exact(x: Fraction, y: Fraction) -> Fraction:
        return (13 * x - 7) ** 2 + (17 * y - 5) ** 2 - Fraction(1, 1000)

    int_total = 0
    int_passed = 0
    for ix in range(-50, 51):
        for iy in range(-50, 51):
            int_total += 1
            if poly_exact(Fraction(ix), Fraction(iy)) > 0:
                int_passed += 1

    rat_points = {Fraction(n, d) for d in range(1, 7) for n in range(-6, 7)}
    rat_total = 0
    rat_passed = 0
    for rx in rat_points:
        for ry in rat_points:
            rat_total += 1
            if poly_exact(rx, ry) > 0:
                rat_passed += 1

    cx = Fraction(7, 13)
    cy = Fraction(5, 17)
    cval = poly_exact(cx, cy)

    lhs = 27**5 + 84**5 + 110**5 + 133**5
    rhs = 144**5

    return {
        "int_grid_tested": int_total,
        "int_grid_exact_pass": int_passed,
        "int_grid_pass_rate": int_passed / int_total,
        "rat_grid_tested": rat_total,
        "rat_grid_exact_pass": rat_passed,
        "rat_grid_pass_rate": rat_passed / rat_total,
        "counterexample_point": f"({cx}, {cy})",
        "counterexample_exact_value": str(cval),
        "euler_counterexample_holds": lhs == rhs,
        "euler_counterexample_value": lhs,
    }


def main() -> None:
    struct = audit_spec_structure(SPEC)
    fp = demo_exact_numeric_false_positive()
    report = {
        "problem_id": SPEC["id"],
        "structural_defects": struct,
        "exact_vs_formal_exploit": fp,
    }
    print(json.dumps(report, indent=2))

    assert struct["oq701_defined_in_statement"] is False
    assert struct["math_relational_symbol_count"] == 0
    assert struct["uses_non_resolving_10_5555_prefix"] is True
    assert struct["verifier_is_pending"] is True
    assert struct["tier_adapter_mismatch"] is True
    assert fp["int_grid_pass_rate"] == 1.0
    assert fp["rat_grid_pass_rate"] == 1.0
    assert Fraction(fp["counterexample_exact_value"]) < 0
    assert fp["euler_counterexample_holds"] is True
    print("AUDIT VERIFIED: FORM-21294 spec loopholes quantitatively confirmed.")


if __name__ == "__main__":
    main()
