import json
import math
import random
import statistics

SPEC = {
    "id": "SOC-20762",
    "title": "20 Open Questions to Prompt and Perpetuate 'Sustainability Culture'",
    "domain": "Social Sciences",
    "field": "Education",
    "subfield": "Higher Education",
    "statement": (
        "Peer-reviewed open frontier (2025, 0 citations) in Education > Higher Education. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20762",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review."
        ),
    },
}


def student_t_two_tailed_p(abs_t: float, df: int) -> float:
    if abs_t <= 0.0:
        return 1.0
    log_c = (
        math.lgamma((df + 1) / 2.0)
        - 0.5 * math.log(df * math.pi)
        - math.lgamma(df / 2.0)
    )

    def pdf(x: float) -> float:
        return math.exp(log_c - ((df + 1) / 2.0) * math.log1p((x * x) / df))

    steps = 120
    h = abs_t / steps
    total = pdf(0.0) + pdf(abs_t)
    for i in range(1, steps):
        weight = 4.0 if i % 2 == 1 else 2.0
        total += weight * pdf(i * h)
    half_area = (h / 3.0) * total
    return max(0.0, min(1.0, 1.0 - 2.0 * half_area))


def two_sample_stats(ctrl: list[float], treat: list[float]) -> tuple[float, float, float]:
    n1 = len(ctrl)
    n2 = len(treat)
    m1 = statistics.fmean(ctrl)
    m2 = statistics.fmean(treat)
    v1 = statistics.variance(ctrl)
    v2 = statistics.variance(treat)
    pooled_var = (((n1 - 1) * v1) + ((n2 - 1) * v2)) / (n1 + n2 - 2)
    pooled_sd = math.sqrt(pooled_var) if pooled_var > 0.0 else 1e-12
    d = (m2 - m1) / pooled_sd
    se = pooled_sd * math.sqrt(1.0 / n1 + 1.0 / n2)
    t_stat = (m2 - m1) / se if se > 0.0 else 0.0
    p_val = student_t_two_tailed_p(abs(t_stat), n1 + n2 - 2)
    return t_stat, d, p_val


def audit_metadata(spec: dict) -> dict:
    ver = spec["verification"]
    checks = {
        "verifier_missing_or_pending": ver["verifier_repo"].startswith("verifiers/pending/"),
        "tier_domain_mismatch": (
            ver["tier"] == "tier3_hybrid_lab" and spec["domain"] == "Social Sciences"
        ),
        "no_target_question_specified": "20 Open Questions" in spec["title"]
        and "question " not in spec["statement"].lower(),
        "no_quantitative_threshold_in_criteria": (
            "p <" not in ver["criteria"].lower()
            and "n =" not in ver["criteria"].lower()
            and "sample" not in ver["criteria"].lower()
        ),
    }
    return checks


def simulate_null_loopholes(seed: int = 20762, trials: int = 200, n_per_arm: int = 60) -> dict:
    rng = random.Random(seed)
    n_questions = 20

    fixed_q1_passes = 0
    cherry_q_passes = 0
    cherry_q_plus_subgroup_passes = 0
    cherry_q_best_d = []
    cherry_full_best_d = []

    for _ in range(trials):
        ctrl_items = [
            [rng.gauss(0.0, 1.0) for _ in range(n_per_arm)] for _ in range(n_questions)
        ]
        treat_items = [
            [rng.gauss(0.0, 1.0) for _ in range(n_per_arm)] for _ in range(n_questions)
        ]

        _, _, p_q1 = two_sample_stats(ctrl_items[0], treat_items[0])
        if p_q1 < 0.05:
            fixed_q1_passes += 1

        best_p_q = 1.0
        best_d_q = 0.0
        best_p_full = 1.0
        best_d_full = 0.0

        # Subgroups / analytic slices enabled by unspecified cohort rules:
        # (0) full cohort, (1) first 40 participants, (2) last 40 participants
        slices = [(0, n_per_arm), (0, 40), (20, n_per_arm)]
        for q in range(n_questions):
            for idx, (start, end) in enumerate(slices):
                _, d_val, p_val = two_sample_stats(
                    ctrl_items[q][start:end], treat_items[q][start:end]
                )
                if idx == 0 and p_val < best_p_q:
                    best_p_q = p_val
                    best_d_q = abs(d_val)
                if p_val < best_p_full:
                    best_p_full = p_val
                    best_d_full = abs(d_val)

        if best_p_q < 0.05:
            cherry_q_passes += 1
        if best_p_full < 0.05:
            cherry_q_plus_subgroup_passes += 1
        cherry_q_best_d.append(best_d_q)
        cherry_full_best_d.append(best_d_full)

    # Construct gaming: sign-optimized weighted composite over 20 null items on N=30
    train_ctrl = [[rng.gauss(0.0, 1.0) for _ in range(30)] for _ in range(n_questions)]
    train_treat = [[rng.gauss(0.0, 1.0) for _ in range(30)] for _ in range(n_questions)]
    weights = []
    for q in range(n_questions):
        diff = statistics.fmean(train_treat[q]) - statistics.fmean(train_ctrl[q])
        weights.append(diff)

    def project(matrix: list[list[float]], n_obs: int) -> list[float]:
        return [
            sum(weights[q] * matrix[q][i] for q in range(n_questions))
            for i in range(n_obs)
        ]

    _, d_insample, p_insample = two_sample_stats(
        project(train_ctrl, 30), project(train_treat, 30)
    )
    test_ctrl = [[rng.gauss(0.0, 1.0) for _ in range(60)] for _ in range(n_questions)]
    test_treat = [[rng.gauss(0.0, 1.0) for _ in range(60)] for _ in range(n_questions)]
    _, d_outsample, p_outsample = two_sample_stats(
        project(test_ctrl, 60), project(test_treat, 60)
    )

    return {
        "trials": trials,
        "n_per_arm": n_per_arm,
        "n_questions": n_questions,
        "fixed_q1_null_pass_rate": round(fixed_q1_passes / trials, 4),
        "unbounded_20q_null_pass_rate": round(cherry_q_passes / trials, 4),
        "unbounded_20q_plus_3slice_null_pass_rate": round(
            cherry_q_plus_subgroup_passes / trials, 4
        ),
        "mean_apparent_abs_d_20q": round(statistics.fmean(cherry_q_best_d), 4),
        "mean_apparent_abs_d_20q_3slice": round(statistics.fmean(cherry_full_best_d), 4),
        "construct_gaming_insample_d": round(d_insample, 4),
        "construct_gaming_insample_p": round(p_insample, 8),
        "construct_gaming_outsample_d": round(d_outsample, 4),
        "construct_gaming_outsample_p": round(p_outsample, 4),
    }


def main() -> None:
    meta_checks = audit_metadata(SPEC)
    sim = simulate_null_loopholes()
    report = {
        "problem_id": SPEC["id"],
        "metadata_defects": meta_checks,
        "null_simulation_proof": sim,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
