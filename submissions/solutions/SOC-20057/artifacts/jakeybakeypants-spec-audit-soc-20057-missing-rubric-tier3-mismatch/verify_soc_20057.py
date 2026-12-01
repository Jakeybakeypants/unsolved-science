import math
import random
from collections import Counter


def cohens_kappa(y_true, y_pred, labels):
    n = len(y_true)
    po = sum(1 for a, b in zip(y_true, y_pred) if a == b) / n
    c_true = Counter(y_true)
    c_pred = Counter(y_pred)
    pe = sum((c_true[k] / n) * (c_pred[k] / n) for k in labels)
    if abs(1.0 - pe) < 1e-12:
        return 0.0
    return (po - pe) / (1.0 - pe)


def macro_f1(y_true, y_pred, labels):
    f1s = []
    for k in labels:
        tp = sum(1 for a, b in zip(y_true, y_pred) if a == k and b == k)
        fp = sum(1 for a, b in zip(y_true, y_pred) if a != k and b == k)
        fn = sum(1 for a, b in zip(y_true, y_pred) if a == k and b != k)
        denom = 2 * tp + fp + fn
        f1s.append((2 * tp / denom) if denom > 0 else 0.0)
    return sum(f1s) / len(labels)


def spearman_ordinal(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx = math.sqrt(sum((a - mx) ** 2 for a in x))
    dy = math.sqrt(sum((b - my) ** 2 for b in y))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def shannon_entropy(seq):
    n = len(seq)
    counts = Counter(seq)
    return -sum((c / n) * math.log2(c / n) for c in counts.values() if c > 0)


def main():
    spec = {
        "id": "SOC-20057",
        "title": "Levels of teachers' listening in working with open problems",
        "domain": "Social Sciences",
        "field": "Education",
        "subfield": "STEM Education",
        "statement": (
            "Peer-reviewed open frontier (2006, 5 citations) in Education > "
            "STEM Education. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20057",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical "
            "screening followed by experimental lab confirmation or expert review."
        ),
    }

    print("=== Spec Audit Verification for SOC-20057 ===")
    print(f"Title: {spec['title']}")
    print(f"Tier/Adapter: {spec['tier']} / {spec['adapter']}")
    print(f"Verifier repo: {spec['verifier_repo']} (pending / unimplemented)")

    # 1. Missing coding rubric & chance-agreement gaming under class imbalance
    rng = random.Random(42)
    labels = [1, 2, 3]
    n_turns = 500
    y_true = [
        1 if r < 0.90 else (2 if r < 0.97 else 3)
        for r in (rng.random() for _ in range(n_turns))
    ]
    y_degenerate = [1] * n_turns
    raw_acc = sum(1 for a, b in zip(y_true, y_degenerate) if a == b) / n_turns
    kappa_deg = cohens_kappa(y_true, y_degenerate, labels)
    mf1_deg = macro_f1(y_true, y_degenerate, labels)

    print("\n[Loophole 1] Missing IRR / class-balance constraint:")
    print(
        f"  Majority-only classifier on skewed turns (N={n_turns}): "
        f"raw_agreement={raw_acc:.3f}, cohens_kappa={kappa_deg:.3f}, macro_F1={mf1_deg:.3f}"
    )

    # 2. Ordinal label-permutation non-identifiability
    perm_map = {1: 3, 2: 2, 3: 1}
    y_perm = [perm_map[v] for v in y_true]
    h_orig = shannon_entropy(y_true)
    h_perm = shannon_entropy(y_perm)
    rho_perm = spearman_ordinal(y_true, y_perm)
    kappa_self_perm = cohens_kappa(y_perm, y_perm, labels)

    print("\n[Loophole 2] Ordinal construct non-identifiability under label reversal:")
    print(
        f"  Entropy preserved: H(orig)={h_orig:.4f} bits vs H(rev)={h_perm:.4f} bits; "
        f"self-kappa={kappa_self_perm:.3f}, Spearman_rho(orig, rev)={rho_perm:.3f}"
    )

    # 3. Multiple-testing inflation in unconstrained analytical screening
    alpha = 0.05
    m_tests = 20
    n_trials = 2000
    false_pass_trials = 0
    for _ in range(n_trials):
        passed = False
        for _ in range(m_tests):
            k = sum(1 for _ in range(100) if rng.random() < 0.5)
            z = abs(k - 50.0) / 5.0
            if z >= 1.96:
                passed = True
                break
        if passed:
            false_pass_trials += 1

    emp_fpr = false_pass_trials / n_trials
    theo_fpr = 1.0 - (1.0 - alpha) ** m_tests
    print("\n[Loophole 3] Unconstrained analytical screening (threshold shopping):")
    print(
        f"  With m={m_tests} unpreregistered checks under H0: "
        f"theoretical FPR={theo_fpr:.4f}, simulated FPR={emp_fpr:.4f}"
    )

    assert abs(kappa_deg) < 1e-12, "Expected zero kappa for constant predictor"
    assert abs(h_orig - h_perm) < 1e-12 and rho_perm < -0.99, "Expected exact reversal"
    assert emp_fpr > 0.50, "Expected >50% false screening pass rate under H0"
    print("\nVERDICT: Confirmed genuine specification loopholes in SOC-20057.")


if __name__ == "__main__":
    main()
