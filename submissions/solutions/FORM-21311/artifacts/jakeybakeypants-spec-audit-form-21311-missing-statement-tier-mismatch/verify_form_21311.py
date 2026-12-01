import math
from fractions import Fraction


def audit_spec_fields() -> dict:
    spec = {
        "id": "FORM-21311",
        "title": "On the open problem OQ. 612",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
            "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21311",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    }
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "OQ."]
    found_tokens = [tok for tok in math_tokens if tok in spec["statement"]]
    has_or_bypass = " or " in spec["criteria"].lower()
    is_pending_verifier = spec["verifier_repo"].startswith("verifiers/pending/")
    return {
        "statement_chars": len(spec["statement"]),
        "math_tokens_in_statement": len(found_tokens),
        "tier_adapter_mismatch": (
            spec["tier"] == "tier1_formal"
            and spec["adapter"] == "exact_numeric_verifier"
        ),
        "disjunctive_criteria_bypass": has_or_bypass,
        "pending_verifier": is_pending_verifier,
        "local_only_compute": spec["compute_runs_on"] == "contributor_local",
    }


def moser_exact_regions(n: int) -> int:
    return math.comb(n, 4) + math.comb(n, 2) + 1


def exploit_finite_exact_check_on_false_universal() -> dict:
    # False universal claim in Geometry & Topology:
    # R(n) = 2**(n - 1) regions from chords of n points on a circle.
    bounded_results = []
    for n in range(1, 6):
        predicted = Fraction(2 ** (n - 1), 1)
        actual = Fraction(moser_exact_regions(n), 1)
        residual = abs(predicted - actual)
        bounded_results.append((n, int(predicted), int(actual), residual))

    bounded_passes = sum(1 for _, _, _, r in bounded_results if r == 0)
    pred_6 = 2 ** 5
    actual_6 = moser_exact_regions(6)
    pred_20 = 2 ** 19
    actual_20 = moser_exact_regions(20)
    rel_err_6 = float(Fraction(abs(pred_6 - actual_6), actual_6))
    ratio_20 = float(Fraction(pred_20, actual_20))
    return {
        "bounded_range": "n in [1, 5]",
        "bounded_exact_passes": bounded_passes,
        "bounded_total": len(bounded_results),
        "bounded_max_residual": 0,
        "n6_predicted": pred_6,
        "n6_actual": actual_6,
        "n6_rel_error_pct": round(100.0 * rel_err_6, 3),
        "n20_predicted": pred_20,
        "n20_actual": actual_20,
        "n20_inflation_factor": round(ratio_20, 2),
    }


def exploit_ungrounded_tautology() -> dict:
    # Because statement gives 0 equations/observables and verifier is pending,
    # an unrelated exact identity (Euler characteristic of Platonic solids)
    # achieves 100% exact verification with zero approximation.
    platonic_solids = {
        "tetrahedron": (4, 6, 4),
        "cube": (8, 12, 6),
        "octahedron": (6, 12, 8),
        "dodecahedron": (20, 30, 12),
        "icosahedron": (12, 30, 20),
    }
    residuals = [Fraction(v - e + f - 2, 1) for v, e, f in platonic_solids.values()]
    passed = sum(1 for r in residuals if r == 0)
    return {
        "tested_solids": len(platonic_solids),
        "exact_passes": passed,
        "max_residual": float(max(abs(r) for r in residuals)),
    }


def main() -> None:
    meta = audit_spec_fields()
    exploit_a = exploit_finite_exact_check_on_false_universal()
    exploit_b = exploit_ungrounded_tautology()

    print("=== FORM-21311 Spec Audit Repro ===")
    print(f"1. Metadata defects: {meta}")
    print(
        f"2. Exploit A (Tier-1 bypass via exact_numeric_verifier): "
        f"{exploit_a['bounded_exact_passes']}/{exploit_a['bounded_total']} exact zero-error passes "
        f"on {exploit_a['bounded_range']} (max_residual={exploit_a['bounded_max_residual']}), "
        f"yet false at n=6 ({exploit_a['n6_actual']} != {exploit_a['n6_predicted']}, "
        f"rel_err={exploit_a['n6_rel_error_pct']}%) and overpredicts by "
        f"{exploit_a['n20_inflation_factor']}x at n=20 "
        f"({exploit_a['n20_predicted']} vs {exploit_a['n20_actual']})."
    )
    print(
        f"3. Exploit B (Ungrounded self-selected exact check): "
        f"{exploit_b['exact_passes']}/{exploit_b['tested_solids']} exact passes "
        f"(max_residual={exploit_b['max_residual']}) using unrelated Euler polyhedron "
        f"identity because statement has {meta['math_tokens_in_statement']} math tokens "
        f"and verifier is pending."
    )
    assert meta["tier_adapter_mismatch"]
    assert meta["disjunctive_criteria_bypass"]
    assert meta["pending_verifier"]
    assert meta["math_tokens_in_statement"] == 0
    assert exploit_a["bounded_exact_passes"] == exploit_a["bounded_total"]
    assert exploit_a["n6_actual"] != exploit_a["n6_predicted"]
    assert exploit_b["exact_passes"] == exploit_b["tested_solids"]
    print("SPEC_AUDIT_CONFIRMED: True")


if __name__ == "__main__":
    main()
