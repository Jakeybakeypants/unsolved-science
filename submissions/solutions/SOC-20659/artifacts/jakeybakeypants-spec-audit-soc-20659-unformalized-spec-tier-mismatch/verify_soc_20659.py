import json
import math
import random

SPEC = {
    "id": "SOC-20659",
    "title": "Discussing an Open Question",
    "domain": "Social Sciences",
    "field": "Sociology",
    "subfield": "Cultural Sociology",
    "statement": "Peer-reviewed open frontier (2022, 5 citations) in Sociology > Cultural Sociology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20659",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}


def pearson_r(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = 0.0
    dx2 = 0.0
    dy2 = 0.0
    for x, y in zip(xs, ys):
        dx = x - mx
        dy = y - my
        num += dx * dy
        dx2 += dx * dx
        dy2 += dy * dy
    den = math.sqrt(dx2 * dy2)
    return num / den if den > 0.0 else 0.0


def fisher_z_p(r, n):
    r_clamped = min(0.999999, max(-0.999999, abs(r)))
    z = 0.5 * math.log((1.0 + r_clamped) / (1.0 - r_clamped)) * math.sqrt(max(1, n - 3))
    return math.erfc(z / math.sqrt(2.0))


def audit_structural_defects(spec):
    verif = spec["verification"]
    defects = {
        "generic_title_lacks_question": spec["title"] == "Discussing an Open Question",
        "template_statement_lacks_observables": "Ready for anti-loophole formalization" in spec["statement"],
        "pending_verifier_repo": verif["verifier_repo"].startswith("verifiers/pending/"),
        "tier_domain_mismatch": (
            verif["tier"] == "tier3_hybrid_lab" and spec["domain"] == "Social Sciences"
        ),
        "disjunctive_lab_bypass": "or expert review" in verif["criteria"],
        "local_fixed_seed_unbounded": verif["compute_runs_on"] == "contributor_local",
    }
    return defects


def simulate_stage1_noise_exploit(n_samples=60, n_features=30, n_trials=200, alpha=0.05):
    false_positive_trials = 0
    strongest_null_r = 0.0
    strongest_null_p = 1.0
    best_seed = 0
    best_feature = 0

    for trial in range(n_trials):
        rng = random.Random(1000 + trial)
        target = [rng.gauss(0.0, 1.0) for _ in range(n_samples)]
        trial_min_p = 1.0
        for feat_idx in range(n_features):
            feature = [rng.gauss(0.0, 1.0) for _ in range(n_samples)]
            r = pearson_r(target, feature)
            p = fisher_z_p(r, n_samples)
            if p < trial_min_p:
                trial_min_p = p
            if abs(r) > strongest_null_r:
                strongest_null_r = abs(r)
                strongest_null_p = p
                best_seed = 1000 + trial
                best_feature = feat_idx
        if trial_min_p < alpha:
            false_positive_trials += 1

    # Confirm 100% deterministic local reproducibility for the cherry-picked null seed
    rng_check = random.Random(best_seed)
    target_check = [rng_check.gauss(0.0, 1.0) for _ in range(n_samples)]
    r_check = 0.0
    for feat_idx in range(n_features):
        feat_check = [rng_check.gauss(0.0, 1.0) for _ in range(n_samples)]
        if feat_idx == best_feature:
            r_check = pearson_r(target_check, feat_check)

    return {
        "n_trials": n_trials,
        "n_samples": n_samples,
        "n_features_per_trial": n_features,
        "alpha": alpha,
        "false_positive_rate_under_null": false_positive_trials / n_trials,
        "best_null_abs_r": round(strongest_null_r, 4),
        "best_null_p_value": round(strongest_null_p, 6),
        "best_seed": best_seed,
        "reproduced_abs_r_delta": round(abs(abs(r_check) - strongest_null_r), 12),
    }


def main():
    defects = audit_structural_defects(SPEC)
    exploit = simulate_stage1_noise_exploit()
    report = {
        "problem_id": SPEC["id"],
        "structural_defects": defects,
        "all_structural_defects_present": all(defects.values()),
        "stage1_screening_noise_exploit": exploit,
    }
    print(json.dumps(report, indent=2))
    assert report["all_structural_defects_present"], "Expected all structural defects"
    assert exploit["false_positive_rate_under_null"] > 0.70, "Expected high null gaming rate"
    assert exploit["reproduced_abs_r_delta"] == 0.0, "Expected exact local reproducibility"


if __name__ == "__main__":
    main()
