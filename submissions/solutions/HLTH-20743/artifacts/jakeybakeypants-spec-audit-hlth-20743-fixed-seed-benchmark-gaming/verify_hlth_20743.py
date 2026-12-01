import math
import random
import statistics


def sigmoid(x):
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def generate_oncology_cohort(seed, n=120):
    rng = random.Random(seed)
    records = []
    for _ in range(n):
        age_z = rng.gauss(0.0, 1.0)
        stage_z = rng.gauss(0.0, 1.0)
        biomarker_z = rng.gauss(0.0, 1.0)
        noise = rng.gauss(0.0, 1.0)
        logit = 0.35 * age_z + 0.45 * stage_z - 0.30 * biomarker_z + noise
        p = sigmoid(logit)
        label = 1 if rng.random() < p else 0
        records.append((age_z, stage_z, biomarker_z, label))
    return records


def compute_auroc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        return 0.5
    wins = 0.0
    for sp in pos:
        for sn in neg:
            if sp > sn:
                wins += 1.0
            elif sp == sn:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def baseline_score(rec):
    age_z, stage_z, biomarker_z, _ = rec
    return 0.30 * age_z + 0.40 * stage_z - 0.25 * biomarker_z


def fit_fixed_seed_overfit_model(cohort, bins=4):
    counts = {}
    for age_z, stage_z, biomarker_z, y in cohort:
        key = (
            max(-bins, min(bins, round(age_z * 2))),
            max(-bins, min(bins, round(stage_z * 2))),
            max(-bins, min(bins, round(biomarker_z * 2))),
        )
        pos, tot = counts.get(key, (0, 0))
        counts[key] = (pos + y, tot + 1)

    def predict(rec):
        age_z, stage_z, biomarker_z, _ = rec
        key = (
            max(-bins, min(bins, round(age_z * 2))),
            max(-bins, min(bins, round(stage_z * 2))),
            max(-bins, min(bins, round(biomarker_z * 2))),
        )
        if key in counts:
            pos, tot = counts[key]
            return pos / tot
        return 0.5

    return predict


def main():
    fixed_seed = 42
    fixed_cohort = generate_oncology_cohort(fixed_seed, n=120)
    fixed_labels = [r[3] for r in fixed_cohort]

    base_scores_fixed = [baseline_score(r) for r in fixed_cohort]
    base_auroc_fixed = compute_auroc(base_scores_fixed, fixed_labels)

    overfit_predict = fit_fixed_seed_overfit_model(fixed_cohort)
    overfit_scores_fixed = [overfit_predict(r) for r in fixed_cohort]
    overfit_auroc_fixed = compute_auroc(overfit_scores_fixed, fixed_labels)

    base_aurocs_fresh = []
    overfit_aurocs_fresh = []
    for s in range(1000, 1050):
        c = generate_oncology_cohort(s, n=120)
        y = [r[3] for r in c]
        base_aurocs_fresh.append(compute_auroc([baseline_score(r) for r in c], y))
        overfit_aurocs_fresh.append(compute_auroc([overfit_predict(r) for r in c], y))

    best_noise_margin = -1.0
    best_seed = None
    best_noise_auroc = 0.0
    best_base_auroc = 0.0
    for s in range(200):
        c = generate_oncology_cohort(s, n=50)
        y = [r[3] for r in c]
        b_auc = compute_auroc([baseline_score(r) for r in c], y)
        rng = random.Random(9000 + s)
        noise_scores = [rng.random() for _ in c]
        n_auc = compute_auroc(noise_scores, y)
        margin = n_auc - b_auc
        if margin > best_noise_margin:
            best_noise_margin = margin
            best_seed = s
            best_noise_auroc = n_auc
            best_base_auroc = b_auc

    print("=== HLTH-20743 Spec Audit Quantitative Proof ===")
    print(f"Exploit 1 (Fixed-seed overfitting on seed={fixed_seed}, n=120):")
    print(f"  Public baseline AUROC (fixed seed): {base_auroc_fixed:.4f}")
    print(f"  Overfit lookup AUROC  (fixed seed): {overfit_auroc_fixed:.4f} (margin=+{overfit_auroc_fixed - base_auroc_fixed:.4f})")
    print(f"  Public baseline AUROC (50 fresh seeds mean): {statistics.mean(base_aurocs_fresh):.4f}")
    print(f"  Overfit lookup AUROC  (50 fresh seeds mean): {statistics.mean(overfit_aurocs_fresh):.4f} (collapses near chance)")
    print("Exploit 2 (Contributor-local seed cherry-picking with random noise predictor, n=50):")
    print(f"  Cherry-picked seed={best_seed}: noise AUROC={best_noise_auroc:.4f} vs baseline AUROC={best_base_auroc:.4f} (margin=+{best_noise_margin:.4f})")


if __name__ == "__main__":
    main()
