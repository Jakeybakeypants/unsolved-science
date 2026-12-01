import math
import random
import statistics


def pearson_r(xs, ys):
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return num / (dx * dy)


def roc_auc(labels, scores):
    pos = [s for y, s in zip(labels, scores) if y == 1]
    neg = [s for y, s in zip(labels, scores) if y == 0]
    if not pos or not neg:
        return 0.5
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def two_sample_p(labels, scores):
    pos = [s for y, s in zip(labels, scores) if y == 1]
    neg = [s for y, s in zip(labels, scores) if y == 0]
    if len(pos) < 2 or len(neg) < 2:
        return 1.0
    m1, m0 = statistics.mean(pos), statistics.mean(neg)
    v1, v0 = statistics.variance(pos), statistics.variance(neg)
    se = math.sqrt(v1 / len(pos) + v0 / len(neg))
    if se == 0.0:
        return 1.0
    z = abs(m1 - m0) / se
    return math.erfc(z / math.sqrt(2.0))


def simulate_construct_conflation(n=400, seed=20564):
    rng = random.Random(seed)
    affective = [rng.gauss(0.0, 1.0) for _ in range(n)]
    neuromuscular = [rng.gauss(0.0, 1.0) for _ in range(n)]
    shared_sleep = [rng.gauss(0.0, 1.0) for _ in range(n)]

    subj_fatigue = [
        0.85 * a + 0.25 * s + rng.gauss(0.0, 0.35)
        for a, s in zip(affective, shared_sleep)
    ]
    obj_fatigue = [
        0.85 * m + 0.25 * s + rng.gauss(0.0, 0.35)
        for m, s in zip(neuromuscular, shared_sleep)
    ]

    subj_med = statistics.median(subj_fatigue)
    obj_med = statistics.median(obj_fatigue)
    subj_case = [1 if v >= subj_med else 0 for v in subj_fatigue]
    obj_case = [1 if v >= obj_med else 0 for v in obj_fatigue]

    proxy_affective = [a + rng.gauss(0.0, 0.25) for a in affective]

    r_subj = pearson_r(proxy_affective, subj_fatigue)
    r_obj = pearson_r(proxy_affective, obj_fatigue)
    auc_subj = roc_auc(subj_case, proxy_affective)
    auc_obj = roc_auc(obj_case, proxy_affective)
    return r_subj, r_obj, auc_subj, auc_obj


def simulate_unconstrained_screening_gaming(n=60, k_features=50, seed=20564):
    rng = random.Random(seed)
    labels = [1 if i < n // 2 else 0 for i in range(n)]
    best_auc = 0.0
    best_p = 1.0
    sig_count = 0

    for _ in range(k_features):
        feat = [rng.gauss(0.0, 1.0) for _ in range(n)]
        auc = roc_auc(labels, feat)
        if auc < 0.5:
            auc = 1.0 - auc
        p_val = two_sample_p(labels, feat)
        if p_val < 0.05:
            sig_count += 1
        if auc > best_auc:
            best_auc = auc
            best_p = p_val
    return best_auc, best_p, sig_count


def main():
    r_subj, r_obj, auc_subj, auc_obj = simulate_construct_conflation()
    best_auc, best_p, sig_count = simulate_unconstrained_screening_gaming()

    print("=== SOC-20564 Spec Audit Quantitative Repro ===")
    print("1) Construct conflation (subjective fatigue vs neuromuscular decrement):")
    print(f"   Proxy vs Subjective Fatigue: r={r_subj:.3f}, AUC={auc_subj:.3f}")
    print(f"   Proxy vs Objective Fatigue:  r={r_obj:.3f}, AUC={auc_obj:.3f}")
    print("   -> Same title label 'Fatigue' permits passing screening on one")
    print("      construct while remaining near chance on an orthogonal construct.")
    print("2) Unbounded Stage-1 screening under null hypothesis (N=60, K=50 features):")
    print(f"   Spurious best screening AUC={best_auc:.3f}, nominal p={best_p:.4f}")
    print(f"   Features passing p<0.05 on pure noise: {sig_count}/50")
    print("   -> Missing endpoint, sample size, multiplicity control, and")
    print("      pending verifier (verifiers/pending/soc-20564) enable local gaming.")


if __name__ == "__main__":
    main()
