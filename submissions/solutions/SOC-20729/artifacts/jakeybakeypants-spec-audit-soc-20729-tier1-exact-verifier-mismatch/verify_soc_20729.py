from fractions import Fraction
import json

SPEC = {
    "id": "SOC-20729",
    "title": "OPEN QUESTIONS ON SHANAHAN'S WORKSPACE",
    "domain": "Social Sciences",
    "field": "Psychology",
    "subfield": "Cognitive Psychology",
    "statement": (
        "Peer-reviewed open frontier (2011, 1 citations) in Psychology > "
        "Cognitive Psychology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/soc-20729",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def check_spec_ambiguities(spec: dict) -> dict:
    v = spec["verification"]
    stmt = spec["statement"]
    has_numeric_target = any(
        tok in stmt.lower()
        for tok in ("equation", "bound", "threshold", "theorem", "metric", "dataset")
    )
    return {
        "tier": v["tier"],
        "adapter": v["adapter"],
        "verifier_pending": "pending/" in v["verifier_repo"],
        "zero_approx_required": "zero approximation" in v["criteria"].lower(),
        "statement_len": len(stmt),
        "has_formal_target_in_statement": has_numeric_target,
    }


def workspace_broadcast(
    weights: tuple[Fraction, ...],
    theta: Fraction,
    inputs: list[tuple[Fraction, ...]],
) -> list[int]:
    return [
        1 if sum(w * x for w, x in zip(weights, inp)) >= theta else 0
        for inp in inputs
    ]


def main() -> None:
    audit = check_spec_ambiguities(SPEC)

    probes = [
        (Fraction(1, 2), Fraction(1, 4), Fraction(1, 4)),
        (Fraction(1, 5), Fraction(1, 5), Fraction(1, 5)),
        (Fraction(3, 4), Fraction(1, 2), Fraction(0, 1)),
        (Fraction(0, 1), Fraction(1, 3), Fraction(1, 3)),
    ]
    w_base = (Fraction(2, 1), Fraction(1, 1), Fraction(1, 1))
    theta_base = Fraction(3, 2)
    y_base = workspace_broadcast(w_base, theta_base, probes)

    exact_matches = 0
    scales = [Fraction(1, 3), Fraction(1, 1), Fraction(7, 2), Fraction(100, 1)]
    for k in scales:
        w_scaled = tuple(k * w for w in w_base)
        theta_scaled = k * theta_base
        y_scaled = workspace_broadcast(w_scaled, theta_scaled, probes)
        if y_scaled == y_base:
            exact_matches += 1

    true_slope = Fraction(4, 5)
    empirical_x = [Fraction(i, 10) for i in range(1, 6)]
    noise = [
        Fraction(1, 100),
        Fraction(-2, 100),
        Fraction(1, 50),
        Fraction(-1, 100),
        Fraction(0, 1),
    ]
    empirical_y = [true_slope * x + e for x, e in zip(empirical_x, noise)]

    true_sse = sum((true_slope * x - y) ** 2 for x, y in zip(empirical_x, empirical_y))

    def exact_interpolator(x: Fraction) -> Fraction:
        total = Fraction(0, 1)
        for i, (xi, yi) in enumerate(zip(empirical_x, empirical_y)):
            term = yi
            for j, xj in enumerate(empirical_x):
                if i != j:
                    term *= (x - xj) / (xi - xj)
            total += term
        return total

    interpolator_sse = sum(
        (exact_interpolator(x) - y) ** 2 for x, y in zip(empirical_x, empirical_y)
    )

    x_holdout = Fraction(6, 10)
    y_holdout_true = true_slope * x_holdout
    holdout_err_true = abs(true_slope * x_holdout - y_holdout_true)
    holdout_err_interp = abs(exact_interpolator(x_holdout) - y_holdout_true)

    report = {
        "spec_audit": audit,
        "unidentifiable_exact_scales_tested": len(scales),
        "unidentifiable_exact_matches": exact_matches,
        "true_model_empirical_sse": float(true_sse),
        "interpolator_empirical_sse": float(interpolator_sse),
        "true_model_holdout_error": float(holdout_err_true),
        "interpolator_holdout_error": float(holdout_err_interp),
        "loophole_confirmed": (
            audit["verifier_pending"]
            and audit["zero_approx_required"]
            and not audit["has_formal_target_in_statement"]
            and exact_matches == len(scales)
            and interpolator_sse == 0
            and true_sse > 0
            and holdout_err_interp > holdout_err_true
        ),
    }
    print(json.dumps(report, indent=2))
    assert report["loophole_confirmed"], "Expected loophole confirmation failed"


if __name__ == "__main__":
    main()
