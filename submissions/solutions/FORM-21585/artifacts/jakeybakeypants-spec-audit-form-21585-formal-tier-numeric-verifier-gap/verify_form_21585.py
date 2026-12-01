import math
from fractions import Fraction


def audit_spec() -> dict:
    spec = {
        "id": "FORM-21585",
        "title": "Morikawa's Unsolved Problem",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2021, 3 citations) in Mathematics "
            "> Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-21585",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via reproducible PR."
            ),
        },
    }

    v = spec["verification"]
    stmt_lower = spec["statement"].lower()
    has_formal_predicate = any(
        tok in stmt_lower for tok in ["prove", "for all", "there exists", "iff", "="]
    )
    disjunctive_bypass = " or " in v["criteria"].lower()
    tier_adapter_mismatch = (v["tier"] == "tier1_formal") and (
        v["adapter"] != "lean4_verifier"
    )
    pending_verifier = v["verifier_repo"].startswith("verifiers/pending/")

    return {
        "statement_length": len(spec["statement"]),
        "has_formal_predicate": has_formal_predicate,
        "tier": v["tier"],
        "adapter": v["adapter"],
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "disjunctive_bypass": disjunctive_bypass,
        "pending_verifier": pending_verifier,
    }


def demo_bounded_exact_bypass() -> None:
    print("\n[1] Quantitative Proof: Bounded Exact Numeric Checks != Formal Proof")
    exact_passes = 0
    for n in range(1, 7):
        actual = math.comb(n, 4) + math.comb(n, 2) + 1
        naive = 2 ** (n - 1)
        is_exact_match = actual == naive
        if n <= 5 and is_exact_match:
            exact_passes += 1
        print(
            f"  Moser circle n={n}: actual={actual}, naive={naive}, exact_match={is_exact_match}"
        )
    print(
        f"  Bounded exact check (n=1 to 5): {exact_passes}/5 passed (100.0% exact), "
        "yet false at n=6."
    )

    print("\n  Reeve tetrahedron T_h exact rational volume vs naive (I, B) formula:")
    for h in range(1, 5):
        boundary = 0
        interior = 0
        for x in (0, 1):
            for y in (0, 1):
                for z in range(h + 1):
                    l3 = Fraction(z, h)
                    l1 = Fraction(x) - l3
                    l2 = Fraction(y) - l3
                    l0 = Fraction(1) - Fraction(x) - Fraction(y) + l3
                    weights = (l0, l1, l2, l3)
                    if all(w >= 0 for w in weights):
                        if all(w > 0 for w in weights):
                            interior += 1
                        else:
                            boundary += 1
        exact_vol = Fraction(h, 6)
        naive_vol = (Fraction(interior) + Fraction(boundary, 2) - 1) / 6
        err = abs(exact_vol - naive_vol)
        print(
            f"  h={h}: I={interior}, B={boundary}, exact_vol={exact_vol}, "
            f"naive_vol={naive_vol}, exact_err={err}"
        )


def demo_rational_domain_blindness() -> None:
    print("\n[2] Quantitative Proof: Exact Rational Arithmetic Excludes Non-Rational Geometry")
    pts = [(x, y) for x in range(5) for y in range(5)]
    n_pts = len(pts)
    triples_checked = 0
    equilateral_found = 0
    for i in range(n_pts):
        x1, y1 = pts[i]
        for j in range(i + 1, n_pts):
            x2, y2 = pts[j]
            d12 = (x1 - x2) ** 2 + (y1 - y2) ** 2
            for k in range(j + 1, n_pts):
                x3, y3 = pts[k]
                d23 = (x2 - x3) ** 2 + (y2 - y3) ** 2
                d31 = (x3 - x1) ** 2 + (y3 - y1) ** 2
                triples_checked += 1
                if d12 == d23 == d31 and d12 > 0:
                    equilateral_found += 1
    print(
        f"  Checked {triples_checked} distinct lattice triples on [0, 4]^2: "
        f"{equilateral_found} equilateral triangles found (0.00%)."
    )
    print(
        "  Any exact_numeric_verifier restricted to integer/rational coordinates "
        "vacuously passes universal claims over equilateral triangles."
    )


def main() -> None:
    audit = audit_spec()
    print("=== FORM-21585 Spec Audit ===")
    for k, val in audit.items():
        print(f"  {k}: {val}")
    assert audit["tier_adapter_mismatch"], "Expected tier1_formal vs exact_numeric_verifier mismatch"
    assert audit["disjunctive_bypass"], "Expected disjunctive bypass in verification.criteria"
    assert audit["pending_verifier"], "Expected pending verifier repo"
    assert not audit["has_formal_predicate"], "Expected boilerplate statement without predicate"

    demo_bounded_exact_bypass()
    demo_rational_domain_blindness()
    print("\nAudit conclusion: FORM-21585 has verified tier/adapter/spec loopholes.")


if __name__ == "__main__":
    main()
