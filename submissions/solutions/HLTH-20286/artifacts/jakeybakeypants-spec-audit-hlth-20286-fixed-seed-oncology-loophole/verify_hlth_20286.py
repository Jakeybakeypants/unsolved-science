import math
import random
import statistics


def sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def generate_lch_cohort(seed: int, n: int = 240):
    """Simulate a synthetic Langerhans cell histiocytosis (LCH) cohort.
    Features: (risk_organ_involvement, multifocal_bone, age_under_2, crp_zscore).
    Outcome y=1 denotes high-risk reactivation or treatment failure (~12% rate).
    """
    rng = random.Random(seed)
    data = []
    for _ in range(n):
        risk_organ = 1.0 if rng.random() < 0.20 else 0.0
        multifocal = 1.0 if rng.random() < 0.35 else 0.0
        age_under_2 = 1.0 if rng.random() < 0.30 else 0.0
        crp = rng.gauss(0.0, 1.0)
        logit = -3.2 + 1.8 * risk_organ + 0.7 * multifocal + 0.6 * age_under_2 + 0.5 * crp
        y = 1 if rng.random() < sigmoid(logit) else 0
        data.append(((risk_organ, multifocal, age_under_2, crp), y))
    return data


def public_baseline_predict(x):
    risk_organ, multifocal, age_under_2, crp = x
    score = -3.2 + 1.8 * risk_organ + 0.7 * multifocal + 0.6 * age_under_2 + 0.5 * crp
    return 1 if sigmoid(score) >= 0.20 else 0


def evaluate(preds, ys):
    n = len(ys)
    tp = sum(1 for p, y in zip(preds, ys) if p == 1 and y == 1)
    tn = sum(1 for p, y in zip(preds, ys) if p == 0 and y == 0)
    fp = sum(1 for p, y in zip(preds, ys) if p == 1 and y == 0)
    fn = sum(1 for p, y in zip(preds, ys) if p == 0 and y == 1)
    acc = (tp + tn) / n
    sens = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    bal_acc = 0.5 * (sens + spec)
    return acc, sens, spec, bal_acc


def main():
    fixed_seed = 42
    fixed_cohort = generate_lch_cohort(fixed_seed, n=240)
    xs_fixed = [x for x, _ in fixed_cohort]
    ys_fixed = [y for _, y in fixed_cohort]

    base_preds_fixed = [public_baseline_predict(x) for x in xs_fixed]
    b_acc, b_sens, b_spec, b_bal = evaluate(base_preds_fixed, ys_fixed)

    # Exploit 1: Fixed-seed overfitting via fine-grained feature binning on seed=42
    memorized_map = {}
    for (ro, mf, a2, crp), y in fixed_cohort:
        key = (int(ro), int(mf), int(a2), round(crp, 1))
        memorized_map.setdefault(key, []).append(y)
    bin_rule = {k: (1 if sum(v) * 2 >= len(v) else 0) for k, v in memorized_map.items()}

    def overfit_predict(x):
        ro, mf, a2, crp = x
        key = (int(ro), int(mf), int(a2), round(crp, 1))
        return bin_rule.get(key, 0)

    ov_preds_fixed = [overfit_predict(x) for x in xs_fixed]
    o_acc, o_sens, o_spec, o_bal = evaluate(ov_preds_fixed, ys_fixed)

    # Exploit 2: Majority-class degenerate predictor (always predicts 0 = low risk)
    deg_preds_fixed = [0 for _ in xs_fixed]
    d_acc, d_sens, d_spec, d_bal = evaluate(deg_preds_fixed, ys_fixed)

    # Evaluate out-of-sample generalization across 50 unseen seeds (100 to 149)
    unseen_base_acc, unseen_base_bal = [], []
    unseen_ov_acc, unseen_ov_bal = [], []
    unseen_deg_acc, unseen_deg_sens = [], []

    for s in range(100, 150):
        cohort = generate_lch_cohort(s, n=240)
        xs = [x for x, _ in cohort]
        ys = [y for _, y in cohort]

        ba, _, _, bb = evaluate([public_baseline_predict(x) for x in xs], ys)
        oa, _, _, ob = evaluate([overfit_predict(x) for x in xs], ys)
        da, ds, _, _ = evaluate([0 for _ in xs], ys)

        unseen_base_acc.append(ba)
        unseen_base_bal.append(bb)
        unseen_ov_acc.append(oa)
        unseen_ov_bal.append(ob)
        unseen_deg_acc.append(da)
        unseen_deg_sens.append(ds)

    print("=== HLTH-20286 Spec Audit Quantitative Reproduction ===")
    print(f"Cohort N=240, High-Risk LCH Prevalence (seed=42): {sum(ys_fixed)/len(ys_fixed):.3f}")
    print("\n[1] Fixed-Seed Benchmark (seed=42) - Current Spec Target:")
    print(f"  Public Baseline      : Acc={b_acc:.3f}, Sens={b_sens:.3f}, Spec={b_spec:.3f}, BalAcc={b_bal:.3f}")
    print(f"  Overfit Lookup       : Acc={o_acc:.3f}, Sens={o_sens:.3f}, Spec={o_spec:.3f}, BalAcc={o_bal:.3f}  [BEATS BASELINE on Acc & BalAcc]")
    print(f"  Degenerate All-Zero  : Acc={d_acc:.3f}, Sens={d_sens:.3f}, Spec={d_spec:.3f}, BalAcc={d_bal:.3f}  [BEATS BASELINE on Acc with 0% Sensitivity]")
    print("\n[2] Out-of-Sample Generalization (50 unseen seeds 100 to 149):")
    print(f"  Public Baseline      : Mean Acc={statistics.mean(unseen_base_acc):.3f}, Mean BalAcc={statistics.mean(unseen_base_bal):.3f}")
    print(f"  Overfit Lookup       : Mean Acc={statistics.mean(unseen_ov_acc):.3f}, Mean BalAcc={statistics.mean(unseen_ov_bal):.3f}  [COLLAPSES out-of-sample]")
    print(f"  Degenerate All-Zero  : Mean Acc={statistics.mean(unseen_deg_acc):.3f}, Mean Sens={statistics.mean(unseen_deg_sens):.3f}  [100% False-Negative Rate]")

    assert o_acc > b_acc and o_bal > b_bal, "Overfit model must beat baseline on fixed seed"
    assert d_acc > b_acc and d_sens == 0.0, "Degenerate model must beat baseline accuracy with 0 sensitivity"
    assert statistics.mean(unseen_ov_bal) < statistics.mean(unseen_base_bal), "Overfit model must collapse out-of-sample"
    print("\nPROOF VERIFIED: Current fixed-seed / unmetriced spec admits trivial reward hacking.")


if __name__ == "__main__":
    main()
