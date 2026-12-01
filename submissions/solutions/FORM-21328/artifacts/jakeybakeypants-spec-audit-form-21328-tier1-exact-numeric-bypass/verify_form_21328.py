import json
import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21328",
    "title": "On the open problem OQ. 441",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "publication_year": 2001,
    "cited_by_count": 0,
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
        "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21328",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_structure(spec: dict) -> dict:
    v = spec["verification"]
    criteria_lower = v["criteria"].lower()
    has_or_bypass = " or exact algebraic/numeric verification" in criteria_lower
    is_pending_verifier = v["verifier_repo"].startswith("verifiers/pending/")
    is_local = v["compute_runs_on"] == "contributor_local"
    tier_adapter_mismatch = (
        v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"
    )
    statement_omits_predicate = (
        "OQ. 441" not in spec["statement"] and "=" not in spec["statement"]
    )
    return {
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "has_or_bypass": has_or_bypass,
        "is_pending_verifier": is_pending_verifier,
        "is_local_execution": is_local,
        "statement_omits_oq441_predicate": statement_omits_predicate,
        "statement_length_chars": len(spec["statement"]),
    }


def moser_circle_regions(n: int) -> int:
    return math.comb(n, 4) + math.comb(n, 2) + 1


def naive_power_conjecture(n: int) -> int:
    return 2 ** (n - 1)


def main() -> None:
    print("=== FORM-21328 Spec Audit Quantitative Repro ===")
    audit = audit_spec_structure(SPEC)
    print("1. Spec Structure Checks:")
    print(json.dumps(audit, indent=2))

    train_ns = list(range(1, 6))
    residuals = [
        Fraction(moser_circle_regions(n) - naive_power_conjecture(n), 1)
        for n in train_ns
    ]
    max_train_err = max(abs(r) for r in residuals)
    pass_rate = sum(1 for r in residuals if r == 0) / len(residuals)
    print("\n2. Exact-Numeric False-Positive Demo (Moser's Circle Problem):")
    print(
        f"   n in 1 to 5: pass_rate={pass_rate * 100:.1f}% ({len(train_ns)}/{len(train_ns)}), "
        f"max_exact_residual={max_train_err}"
    )
    for n in [6, 10, 20]:
        actual = moser_circle_regions(n)
        pred = naive_power_conjecture(n)
        rel_err = abs(actual - pred) / pred
        print(
            f"   Counterexample n={n}: actual={actual}, conjectured={pred}, "
            f"exact_diff={actual - pred}, rel_error={rel_err * 100:.2f}%"
        )

    k_bound = 25
    spoof_residuals = []
    for n in range(1, k_bound + 1):
        vanishing = math.prod(n - j for j in range(1, k_bound + 1))
        spoof_residuals.append(Fraction(vanishing, 1))
    diverge_n = k_bound + 1
    diverge_err = math.prod(diverge_n - j for j in range(1, k_bound + 1))
    print(f"\n3. Bounded Exact-Verifier Bypass (K={k_bound}):")
    print(
        f"   n=1 to {k_bound}: exact_matches={sum(1 for r in spoof_residuals if r == 0)}/{k_bound}, "
        f"max_exact_residual={max(abs(r) for r in spoof_residuals)}"
    )
    print(f"   At n={diverge_n}: exact_error={diverge_err} (={k_bound}!)")

    geom_checks = {
        "sqrt(2)^2 - 2": (math.sqrt(2.0) ** 2) - 2.0,
        "cos(pi/3) - 0.5": math.cos(math.pi / 3.0) - 0.5,
        "sin(pi) - 0": math.sin(math.pi) - 0.0,
    }
    print("\n4. IEEE-754 Approximation Error on Elementary Geometry (violates zero-approximation):")
    for expr, err in geom_checks.items():
        print(f"   {expr}: float64_residual={err:.17e} (nonzero={err != 0.0})")

    assert audit["tier_adapter_mismatch"]
    assert audit["has_or_bypass"]
    assert audit["is_pending_verifier"]
    assert max_train_err == Fraction(0, 1)
    assert moser_circle_regions(6) != naive_power_conjecture(6)
    assert diverge_err == math.factorial(k_bound)
    assert all(err != 0.0 for err in geom_checks.values())
    print("\nRESULT: Specification loophole quantitatively confirmed.")


if __name__ == "__main__":
    main()
