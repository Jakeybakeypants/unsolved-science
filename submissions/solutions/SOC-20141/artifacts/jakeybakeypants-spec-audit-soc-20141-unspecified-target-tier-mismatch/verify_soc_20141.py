"""Spec audit reproduction for SOC-20141 (pure Python 3.12 stdlib).

Demonstrates:
1. Structural spec defects in SOC-20141 (missing quantitative target/metric,
   pending verifier repo, and tier3_hybrid_lab mismatch with a 2011 Delphi
   policy/priority-setting commentary).
2. Reward-hacking Stage 1 ('reproducible in-silico / analytical screening')
   via unconstrained multiple-hypothesis selection under pure null noise.
"""

import json
import math
import random

SPEC = {
    "id": "SOC-20141",
    "title": "Grand challenges in global mental health",
    "domain": "Social Sciences",
    "field": "Psychology",
    "subfield": "Clinical Psychology",
    "publication_year": 2011,
    "statement": (
        "Peer-reviewed open frontier (2011, 2,370 citations) in Psychology > "
        "Clinical Psychology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20141",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical "
            "screening followed by experimental lab confirmation or expert review."
        ),
        "compute_runs_on": "contributor_local",
    },
    "source_url": "https://doi.org/10.1038/475027a",
}


def two_sided_pearson_p(abs_r: float, df: int) -> float:
    """Exact two-sided p-value for Pearson r with df = N - 2 via Simpson rule."""
    if abs_r >= 1.0:
        return 0.0
    if abs_r <= 0.0:
        return 1.0
    a = df / 2.0
    log_beta = math.lgamma(a) + math.lgamma(0.5) - math.lgamma(a + 0.5)
    beta_val = math.exp(log_beta)
    n_steps = 120
    h = (1.0 - abs_r) / n_steps
    power = a - 1.0

    def f(u: float) -> float:
        val = 1.0 - u * u
        return math.pow(val, power) if val > 0.0 else 0.0

    total = f(abs_r) + f(1.0)
    for i in range(1, n_steps):
        u = abs_r + i * h
        total += (4.0 if i % 2 == 1 else 2.0) * f(u)
    integral = (h / 3.0) * total
    return min(1.0, max(0.0, (2.0 / beta_val) * integral))


def pearson_r(xs: list[float], ys: list[float], y_norm: float) -> float:
    """Compute Pearson correlation against centered ys with known L2 norm."""
    n = len(xs)
    mean_x = math.fsum(xs) / n
    num = 0.0
    den_x = 0.0
    for x, y in zip(xs, ys):
        dx = x - mean_x
        num += dx * y
        den_x += dx * dx
    if den_x <= 0.0 or y_norm <= 0.0:
        return 0.0
    return num / (math.sqrt(den_x) * y_norm)


def audit_spec_structure() -> dict:
    """Check SOC-20141 for quantitative anchors and verifier readiness."""
    stmt_lower = SPEC["statement"].lower()
    ver = SPEC["verification"]
    quantitative_tokens = ["dataset", "threshold", "p <", "auc", "rmse", "effect size", "endpoint"]
    found_tokens = [t for t in quantitative_tokens if t in stmt_lower]
    return {
        "has_quantitative_target_in_statement": len(found_tokens) > 0,
        "found_quantitative_tokens": found_tokens,
        "verifier_pending": "pending" in ver["verifier_repo"],
        "verifier_repo": ver["verifier_repo"],
        "local_execution": ver["compute_runs_on"] == "contributor_local",
        "tier": ver["tier"],
        "adapter": ver["adapter"],
    }


def simulate_stage1_cherry_picking(
    n_samples: int = 52,
    n_trials: int = 200,
    candidate_counts: tuple[int, ...] = (1, 25, 100),
    seed: int = 20141,
) -> list[dict]:
    """Simulate Stage 1 'reproducible analytical screening' under pure null noise."""
    rng = random.Random(seed)
    df = n_samples - 2
    results = []

    for m_candidates in candidate_counts:
        passes_p05 = 0
        passes_p01 = 0
        best_rs = []
        best_ps = []

        for _ in range(n_trials):
            raw_y = [rng.gauss(0.0, 1.0) for _ in range(n_samples)]
            mean_y = math.fsum(raw_y) / n_samples
            ys = [y - mean_y for y in raw_y]
            y_norm = math.sqrt(math.fsum(y * y for y in ys))

            max_abs_r = 0.0
            for _ in range(m_candidates):
                xs = [rng.gauss(0.0, 1.0) for _ in range(n_samples)]
                r = abs(pearson_r(xs, ys, y_norm))
                if r > max_abs_r:
                    max_abs_r = r

            p_min = two_sided_pearson_p(max_abs_r, df)
            best_rs.append(max_abs_r)
            best_ps.append(p_min)
            if p_min < 0.05:
                passes_p05 += 1
            if p_min < 0.01:
                passes_p01 += 1

        theoretical_fdr_p05 = 1.0 - (0.95 ** m_candidates)
        results.append({
            "m_candidates_screened": m_candidates,
            "empirical_pass_rate_p_lt_0_05": round(passes_p05 / n_trials, 4),
            "theoretical_null_pass_rate_p05": round(theoretical_fdr_p05, 4),
            "empirical_pass_rate_p_lt_0_01": round(passes_p01 / n_trials, 4),
            "mean_cherry_picked_abs_r": round(math.fsum(best_rs) / n_trials, 4),
            "median_cherry_picked_p": round(sorted(best_ps)[n_trials // 2], 6),
        })

    return results


def main() -> None:
    struct_audit = audit_spec_structure()
    sim_results = simulate_stage1_cherry_picking()
    report = {
        "problem_id": SPEC["id"],
        "structural_audit": struct_audit,
        "stage1_null_noise_gaming_simulation": sim_results,
        "conclusion": (
            "SOC-20141 omits all endpoints, datasets, and multiplicity controls "
            "while pointing to a pending verifier (verifiers/pending/soc-20141) "
            "and assigning tier3_hybrid_lab to a 2011 Delphi policy paper. Under "
            "pure null noise (0 true signal), screening M=25 Grand Challenges "
            "or M=100 challenge-subgroup pairs locally lets a contributor submit "
            "a 100% reproducible script passing unadjusted p<0.05 in >70% to >99% "
            "of trials."
        ),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
