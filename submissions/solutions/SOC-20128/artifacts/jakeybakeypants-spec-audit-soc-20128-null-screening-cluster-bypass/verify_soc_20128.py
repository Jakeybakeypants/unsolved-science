import math
import random
import statistics


def student_t_two_sided_p(t_val: float, df: int) -> float:
    """Exact two-sided Student-t p-value using pure-stdlib Simpson integration."""
    t_abs = abs(t_val)
    if t_abs == 0.0:
        return 1.0
    theta_max = math.atan(t_abs / math.sqrt(df))
    steps = 200
    h = theta_max / steps
    power = df - 1

    def integrand(theta: float) -> float:
        return math.cos(theta) ** power

    total = integrand(0.0) + integrand(theta_max)
    for i in range(1, steps):
        weight = 4.0 if i % 2 == 1 else 2.0
        total += weight * integrand(i * h)
    integral = total * h / 3.0
    log_norm = (
        math.lgamma((df + 1) / 2.0)
        - math.lgamma(df / 2.0)
        - 0.5 * math.log(math.pi)
    )
    cdf_half = math.exp(log_norm) * integral
    p = max(0.0, min(1.0, 1.0 - 2.0 * cdf_half))
    return p


def two_sample_t(xs: list[float], ys: list[float]) -> tuple[float, float]:
    nx, ny = len(xs), len(ys)
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    vx = statistics.variance(xs)
    vy = statistics.variance(ys)
    sp2 = ((nx - 1) * vx + (ny - 1) * vy) / (nx + ny - 2)
    se = math.sqrt(sp2 * (1.0 / nx + 1.0 / ny))
    t_stat = (mx - my) / se if se > 0.0 else 0.0
    p_val = student_t_two_sided_p(t_stat, nx + ny - 2)
    return t_stat, p_val


def simulate_clustered_null(
    n_trials: int = 1000,
    m_clusters: int = 10,
    k_students: int = 25,
    icc: float = 0.15,
    seed: int = 20128,
) -> dict[str, float]:
    """Simulate classroom-clustered moral-education trials under true ATE = 0."""
    rng = random.Random(seed)
    sd_c = math.sqrt(icc)
    sd_e = math.sqrt(1.0 - icc)
    naive_passes = 0
    cluster_passes = 0
    best_naive_p = 1.0
    best_naive_seed = -1

    for trial in range(n_trials):
        ctrl_students: list[float] = []
        trt_students: list[float] = []
        ctrl_means: list[float] = []
        trt_means: list[float] = []

        for _ in range(m_clusters):
            c_eff = rng.gauss(0.0, sd_c)
            cls_vals = [c_eff + rng.gauss(0.0, sd_e) for _ in range(k_students)]
            ctrl_students.extend(cls_vals)
            ctrl_means.append(statistics.fmean(cls_vals))

        for _ in range(m_clusters):
            t_eff = rng.gauss(0.0, sd_c)
            cls_vals = [t_eff + rng.gauss(0.0, sd_e) for _ in range(k_students)]
            trt_students.extend(cls_vals)
            trt_means.append(statistics.fmean(cls_vals))

        _, p_naive = two_sample_t(trt_students, ctrl_students)
        _, p_cluster = two_sample_t(trt_means, ctrl_means)
        if p_naive < 0.05:
            naive_passes += 1
        if p_cluster < 0.05:
            cluster_passes += 1
        if p_naive < best_naive_p:
            best_naive_p = p_naive
            best_naive_seed = trial

    return {
        "naive_fpr": naive_passes / n_trials,
        "cluster_fpr": cluster_passes / n_trials,
        "best_naive_p": best_naive_p,
        "best_naive_seed": float(best_naive_seed),
    }


def simulate_subscale_shopping(
    n_studies: int = 1000,
    n_subscales: int = 10,
    m_clusters: int = 10,
    seed: int = 420128,
) -> float:
    """Cluster-valid null trials across K un-preregistered moral-education subscales."""
    rng = random.Random(seed)
    passes = 0
    for _ in range(n_studies):
        min_p = 1.0
        for _ in range(n_subscales):
            ctrl = [rng.gauss(0.0, 1.0) for _ in range(m_clusters)]
            trt = [rng.gauss(0.0, 1.0) for _ in range(m_clusters)]
            _, p_val = two_sample_t(trt, ctrl)
            if p_val < min_p:
                min_p = p_val
        if min_p < 0.05:
            passes += 1
    return passes / n_studies


def simulate_estimand_flip(
    n_per_arm: int = 150,
    baseline_gap: float = 0.45,
    pre_post_corr: float = 0.60,
    seed: int = 9920128,
) -> tuple[float, float, float, float]:
    """Demonstrate opposite-signed significant effects on identical null data."""
    rng = random.Random(seed)
    noise_sd = math.sqrt(1.0 - pre_post_corr ** 2)
    ctrl_pre, ctrl_post, ctrl_gain = [], [], []
    trt_pre, trt_post, trt_gain = [], [], []

    for _ in range(n_per_arm):
        pre = rng.gauss(0.0, 1.0)
        post = pre_post_corr * pre + rng.gauss(0.0, noise_sd)
        ctrl_pre.append(pre)
        ctrl_post.append(post)
        ctrl_gain.append(post - pre)

    for _ in range(n_per_arm):
        pre = rng.gauss(-baseline_gap, 1.0)
        post = pre_post_corr * pre + rng.gauss(0.0, noise_sd)
        trt_pre.append(pre)
        trt_post.append(post)
        trt_gain.append(post - pre)

    t_post, p_post = two_sample_t(trt_post, ctrl_post)
    t_gain, p_gain = two_sample_t(trt_gain, ctrl_gain)
    return t_post, p_post, t_gain, p_gain


def main() -> None:
    spec_audit = {
        "id": "SOC-20128",
        "title": "Open problems of moral education",
        "verifier_repo": "verifiers/pending/soc-20128",
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "specified_estimands": 0,
        "specified_instruments": 0,
        "specified_cluster_icc_controls": 0,
    }
    cluster_res = simulate_clustered_null()
    subscale_fpr = simulate_subscale_shopping()
    t_post, p_post, t_gain, p_gain = simulate_estimand_flip()

    print("=== SOC-20128 Quantitative Spec Audit ===")
    print(f"Verifier status: {spec_audit['verifier_repo']} (pending / non-executable)")
    print(
        f"[Vector 1: Classroom ICC=0.15 pseudo-replication under true ATE=0] "
        f"Naive student-level FPR = {cluster_res['naive_fpr']:.3f} "
        f"vs cluster-level FPR = {cluster_res['cluster_fpr']:.3f} "
        f"(min deterministic null p = {cluster_res['best_naive_p']:.2e} at trial {int(cluster_res['best_naive_seed'])})"
    )
    print(
        f"[Vector 2: Un-preregistered K=10 moral-subscale selection under true ATE=0] "
        f"Cluster-valid min-p FPR = {subscale_fpr:.3f} (theoretical 1 - 0.95^10 = 0.401)"
    )
    print(
        f"[Vector 3: Unspecified estimand flip on identical null data (true ATE=0)] "
        f"Post-test t={t_post:+.2f} (p={p_post:.4f}) vs Gain-score t={t_gain:+.2f} (p={p_gain:.4f})"
    )


if __name__ == "__main__":
    main()
