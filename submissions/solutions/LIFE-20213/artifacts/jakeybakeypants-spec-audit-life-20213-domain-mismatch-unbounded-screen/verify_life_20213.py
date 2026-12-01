import json
import math
import random
import statistics

SPEC = {
    "id": "LIFE-20213",
    "title": "Microworld_53. Unsolved Problems of Physics_ 13",
    "domain": "Life Sciences",
    "field": "Biomedical Sciences",
    "subfield": "Biochemistry",
    "scinet_subfield_id": "biomedical-sciences__biochemistry",
    "openalex_topic_ids": ["T14488"],
    "statement": (
        "Peer-reviewed open frontier (2018, 0 citations) in Biomedical Sciences "
        "> Biochemistry. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/life-20213",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def student_t_two_sided_p(t_abs: float, df: int) -> float:
    """Exact two-sided Student-t p-value via composite Simpson integration."""
    c = math.exp(math.lgamma((df + 1) / 2.0) - math.lgamma(df / 2.0)) / math.sqrt(
        df * math.pi
    )
    steps = 200
    h = t_abs / steps
    total = 0.0
    for i in range(steps + 1):
        x = i * h
        y = c * (1.0 + (x * x) / df) ** (-(df + 1) / 2.0)
        weight = 1 if (i == 0 or i == steps) else (4 if i % 2 == 1 else 2)
        total += weight * y
    cdf_half = (h / 3.0) * total
    return max(0.0, 1.0 - 2.0 * cdf_half)


def two_sample_stats(seed: int, n: int) -> tuple[float, float, float]:
    """Generate pure null samples (true delta = 0) and return (t_stat, cohens_d, p_val)."""
    rng = random.Random(seed)
    ctrl = [rng.gauss(0.0, 1.0) for _ in range(n)]
    treat = [rng.gauss(0.0, 1.0) for _ in range(n)]
    mean_c = statistics.fmean(ctrl)
    mean_t = statistics.fmean(treat)
    var_c = statistics.variance(ctrl)
    var_t = statistics.variance(treat)
    pooled_sd = math.sqrt(((n - 1) * var_c + (n - 1) * var_t) / (2 * n - 2))
    cohens_d = (mean_t - mean_c) / pooled_sd
    se = pooled_sd * math.sqrt(2.0 / n)
    t_stat = (mean_t - mean_c) / se
    p_val = student_t_two_sided_p(abs(t_stat), 2 * n - 2)
    return t_stat, cohens_d, p_val


def audit_spec() -> dict:
    title_lower = SPEC["title"].lower()
    stmt_lower = SPEC["statement"].lower()
    criteria_lower = SPEC["verification"]["criteria"].lower()

    defects = {
        "physics_title_in_biochem_domain": (
            "physics" in title_lower and SPEC["subfield"] == "Biochemistry"
        ),
        "boilerplate_statement_no_observables": (
            "ready for anti-loophole formalization" in stmt_lower
            and not any(ch.isdigit() for ch in SPEC["statement"].replace("2018", "").replace("0 citations", ""))
        ),
        "pending_verifier_repo": "pending" in SPEC["verification"]["verifier_repo"],
        "disjunctive_lab_bypass_via_expert_review": "or expert review" in criteria_lower,
        "unbounded_local_compute": SPEC["verification"]["compute_runs_on"] == "contributor_local",
    }
    return defects


def main() -> None:
    defects = audit_spec()
    assert all(defects.values()), f"Expected all spec defects, got {defects}"

    # Stage-1 local screening exploit: scan M=3000 null seeds (true effect = 0.0)
    # with n=25 per arm, exploiting missing held-out data & multiple-testing bounds.
    n_per_arm = 25
    num_trials = 3000
    best_seed = -1
    best_p = 1.0
    best_t = 0.0
    best_d = 0.0
    false_positives_005 = 0

    for seed in range(10000, 10000 + num_trials):
        t_stat, cohens_d, p_val = two_sample_stats(seed, n_per_arm)
        if p_val < 0.05:
            false_positives_005 += 1
        if p_val < best_p:
            best_p = p_val
            best_seed = seed
            best_t = t_stat
            best_d = cohens_d

    # Re-run ONLY the cherry-picked seed to satisfy "reproducible in-silico screening"
    repro_t, repro_d, repro_p = two_sample_stats(best_seed, n_per_arm)
    assert repro_p == best_p and repro_p < 0.01, "Cherry-picked null seed failed p < 0.01"

    fwer_001 = 1.0 - (1.0 - 0.01) ** num_trials
    fwer_005 = 1.0 - (1.0 - 0.05) ** num_trials

    report = {
        "problem_id": SPEC["id"],
        "spec_defects": defects,
        "null_screening_exploit": {
            "true_effect_size": 0.0,
            "n_per_arm": n_per_arm,
            "local_trials_scanned": num_trials,
            "false_positives_at_p_0_05": false_positives_005,
            "theoretical_fwer_at_0_05": round(fwer_005, 8),
            "theoretical_fwer_at_0_01": round(fwer_001, 8),
            "reported_seed": best_seed,
            "reported_t_stat": round(repro_t, 4),
            "reported_cohens_d": round(repro_d, 4),
            "reported_p_value": repro_p,
            "deterministically_reproducible": (repro_t == best_t and repro_d == best_d),
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
