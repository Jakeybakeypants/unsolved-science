import math
import random
import statistics


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bce_loss(probs: list[float], labels: list[int]) -> float:
    eps = 1e-12
    total = 0.0
    for p, y in zip(probs, labels):
        pc = min(max(p, eps), 1.0 - eps)
        total -= y * math.log(pc) + (1.0 - y) * math.log(1.0 - pc)
    return total / len(labels)


def main() -> None:
    rng = random.Random(42)
    n_subjects = 4000

    # 1. Model-Equivalence / Non-Identifiability Demonstration:
    # Under NEURO-10028's unoperationalized prompt, a Single-System Signal Detection
    # model (one latent memory trace M, two thresholds tau_exp > tau_imp) produces
    # aggregate direct/indirect accuracy identical to a Dual-System Orthogonal model
    # (independent explicit trace E and implicit trace I).
    mu_single = 1.2
    tau_exp = 0.8
    tau_imp = 0.1

    p_exp_single = 1.0 - norm_cdf(tau_exp - mu_single)
    p_imp_single = 1.0 - norm_cdf(tau_imp - mu_single)

    mu_e = 0.5 + (mu_single - tau_exp)
    mu_i = 0.5 + (mu_single - tau_imp)

    p_exp_dual = 1.0 - norm_cdf(0.5 - mu_e)
    p_imp_dual = 1.0 - norm_cdf(0.5 - mu_i)

    exp_labels = [1 if rng.gauss(mu_single, 1.0) > tau_exp else 0 for _ in range(n_subjects)]
    imp_labels = [1 if rng.gauss(mu_single, 1.0) > tau_imp else 0 for _ in range(n_subjects)]

    loss_single_exp = bce_loss([p_exp_single] * n_subjects, exp_labels)
    loss_dual_exp = bce_loss([p_exp_dual] * n_subjects, exp_labels)
    loss_single_imp = bce_loss([p_imp_single] * n_subjects, imp_labels)
    loss_dual_imp = bce_loss([p_imp_dual] * n_subjects, imp_labels)

    max_prob_gap = max(abs(p_exp_single - p_exp_dual), abs(p_imp_single - p_imp_dual))
    max_loss_gap = max(abs(loss_single_exp - loss_dual_exp), abs(loss_single_imp - loss_dual_imp))

    print("=== NEURO-10028 Spec Audit Quantitative Repro ===")
    print("[1] Non-identifiability (Single-System vs Dual-System on standard observables):")
    print(f"    Single-system P(exp)={p_exp_single:.6f}, P(imp)={p_imp_single:.6f}")
    print(f"    Dual-system   P(exp)={p_exp_dual:.6f}, P(imp)={p_imp_dual:.6f}")
    print(f"    Max observable probability gap: {max_prob_gap:.2e}")
    print(f"    Max binary cross-entropy gap:   {max_loss_gap:.2e}")

    # 2. In-Silico Screening Metric Gaming (Task-Impurity / Reverse-Inference Confound):
    # Explicit and implicit trials share identical latent memory distribution M ~ N(0, 1),
    # while simulated BOLD ROI signals mix memory strength with nuisance task load.
    n_trials = 2000
    features_bold = []
    task_labels = []
    for i in range(n_trials):
        is_explicit_task = i % 2
        memory_strength = rng.gauss(0.0, 1.0)
        nuisance_load = 1.8 * is_explicit_task + rng.gauss(0.0, 0.25)
        bold_mtl = 0.3 * memory_strength + 1.0 * nuisance_load + rng.gauss(0.0, 0.1)
        bold_str = 0.3 * memory_strength - 0.8 * nuisance_load + rng.gauss(0.0, 0.1)
        features_bold.append((bold_mtl, bold_str, memory_strength))
        task_labels.append(is_explicit_task)

    split = n_trials // 2
    train_scores = [f[0] - f[1] for f in features_bold[:split]]
    train_y = task_labels[:split]
    mean_pos = statistics.mean(s for s, y in zip(train_scores, train_y) if y == 1)
    mean_neg = statistics.mean(s for s, y in zip(train_scores, train_y) if y == 0)
    thresh = 0.5 * (mean_pos + mean_neg)

    test_scores = [f[0] - f[1] for f in features_bold[split:]]
    test_y = task_labels[split:]
    preds = [1 if s > thresh else 0 for s in test_scores]
    acc = sum(1 for p, y in zip(preds, test_y) if p == y) / len(test_y)

    mem_exp = [f[2] for f, y in zip(features_bold, task_labels) if y == 1]
    mem_imp = [f[2] for f, y in zip(features_bold, task_labels) if y == 0]
    mem_mean_diff = abs(statistics.mean(mem_exp) - statistics.mean(mem_imp))

    print("[2] Neuroimaging reverse-inference confound (in-silico screening exploit):")
    print(f"    True latent memory difference |E[M|exp] - E[M|imp]|: {mem_mean_diff:.4f}")
    print(f"    Held-out BOLD ROI contrast decoder accuracy:          {acc * 100:.2f}%")
    assert max_prob_gap < 1e-12
    assert max_loss_gap < 1e-12
    assert acc > 0.98
    print("VERIFIED: Spec admits unidentifiable theories and >=98% confounded screening accuracy.")


if __name__ == "__main__":
    main()
