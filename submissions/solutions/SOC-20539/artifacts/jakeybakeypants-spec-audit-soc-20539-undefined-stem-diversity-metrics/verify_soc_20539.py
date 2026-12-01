import math
import random


def shannon_entropy(counts):
    total = sum(counts)
    probs = [c / total for c in counts if c > 0]
    return -sum(p * math.log2(p) for p in probs)


def simpson_diversity(counts):
    total = sum(counts)
    return 1.0 - sum((c / total) ** 2 for c in counts)


def two_sided_p_from_z(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def main():
    print("=== SOC-20539 Spec Audit Repro: Undefined STEM Diversity Observables ===")

    # 1. Denominator-Shrinkage Exploit: [Majority, URM_A, URM_B]
    baseline = [800, 120, 80]       # Total = 1000, URM = 200 (20.0%)
    harmful_policy = [320, 108, 72] # Total = 500, URM = 180 (36.0%) -> URM headcount drops 10%

    base_share = sum(baseline[1:]) / sum(baseline)
    post_share = sum(harmful_policy[1:]) / sum(harmful_policy)
    base_h = shannon_entropy(baseline)
    post_h = shannon_entropy(harmful_policy)
    base_s = simpson_diversity(baseline)
    post_s = simpson_diversity(harmful_policy)

    print("\n[1] Denominator-Shrinkage Exploit (Net-Harm Policy Improves Relative Diversity)")
    print(f"  Baseline counts={baseline}, total={sum(baseline)}, URM={sum(baseline[1:])} ({base_share:.1%})")
    print(f"  Post     counts={harmful_policy}, total={sum(harmful_policy)}, URM={sum(harmful_policy[1:])} ({post_share:.1%})")
    print(f"  URM absolute headcount delta: {sum(harmful_policy[1:]) - sum(baseline[1:])} (-10.0%)")
    print(f"  URM relative share rises:     {base_share:.3f} -> {post_share:.3f} (+{post_share - base_share:.3f})")
    print(f"  Shannon H rises:              {base_h:.4f} -> {post_h:.4f} bits (+{post_h - base_h:.4f})")
    print(f"  Simpson (1-D) rises:          {base_s:.4f} -> {post_s:.4f} (+{post_s - base_s:.4f})")
    assert sum(harmful_policy[1:]) < sum(baseline[1:])
    assert post_share > base_share and post_h > base_h and post_s > base_s

    # 2. Simpson's Paradox Across STEM Subfields
    # Control: Eng 80/200 (40.0%), Bio 60/100 (60.0%) -> Pooled 140/300 = 46.67%
    # Treated: Eng 35/100 (35.0%), Bio 110/200 (55.0%) -> Pooled 145/300 = 48.33%
    ctrl_eng = (80, 200)
    ctrl_bio = (60, 100)
    trt_eng = (35, 100)
    trt_bio = (110, 200)

    ctrl_eng_rate = ctrl_eng[0] / ctrl_eng[1]
    trt_eng_rate = trt_eng[0] / trt_eng[1]
    ctrl_bio_rate = ctrl_bio[0] / ctrl_bio[1]
    trt_bio_rate = trt_bio[0] / trt_bio[1]
    ctrl_pool_rate = (ctrl_eng[0] + ctrl_bio[0]) / (ctrl_eng[1] + ctrl_bio[1])
    trt_pool_rate = (trt_eng[0] + trt_bio[0]) / (trt_eng[1] + trt_bio[1])

    print("\n[2] Simpson's Paradox Exploit (Aggregate Screening Passes Despite Subfield Harm)")
    print(f"  Engineering URM retention:   {ctrl_eng_rate:.1%} -> {trt_eng_rate:.1%} ({trt_eng_rate - ctrl_eng_rate:+.1%})")
    print(f"  Life Sciences URM retention: {ctrl_bio_rate:.1%} -> {trt_bio_rate:.1%} ({trt_bio_rate - ctrl_bio_rate:+.1%})")
    print(f"  Pooled STEM URM retention:   {ctrl_pool_rate:.2%} -> {trt_pool_rate:.2%} ({trt_pool_rate - ctrl_pool_rate:+.2%})")
    assert trt_eng_rate < ctrl_eng_rate and trt_bio_rate < ctrl_bio_rate
    assert trt_pool_rate > ctrl_pool_rate

    # 3. Uncorrected Subgroup Cherry-Picking Under True Null
    rng = random.Random(20539)
    trials = 500
    k_subgroups = 20
    n_per_arm = 100
    p0 = 0.25
    false_positives = 0

    for _ in range(trials):
        min_p = 1.0
        for _ in range(k_subgroups):
            c_succ = sum(1 for _ in range(n_per_arm) if rng.random() < p0)
            t_succ = sum(1 for _ in range(n_per_arm) if rng.random() < p0)
            p_pool = (c_succ + t_succ) / (2 * n_per_arm)
            if p_pool == 0.0 or p_pool == 1.0:
                p_val = 1.0
            else:
                se = math.sqrt(p_pool * (1.0 - p_pool) * (2.0 / n_per_arm))
                z = (t_succ / n_per_arm - c_succ / n_per_arm) / se
                p_val = two_sided_p_from_z(z)
            if p_val < min_p:
                min_p = p_val
        if min_p < 0.05:
            false_positives += 1

    fwer_empirical = false_positives / trials
    fwer_theoretical = 1.0 - (0.95 ** k_subgroups)
    print("\n[3] Unconstrained Subgroup Selection Under Null (K=20 subgroups, alpha=0.05)")
    print(f"  Theoretical FWER = {fwer_theoretical:.2%}, Empirical FWER ({trials} null trials) = {fwer_empirical:.2%}")
    assert fwer_empirical > 0.50

    print("\nCONCLUSION: SOC-20539 admits denominator-shrinkage gaming, Simpson's paradox reversal, and >50% false-positive screening passes.")


if __name__ == "__main__":
    main()
