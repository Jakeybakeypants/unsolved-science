import math
import random
import statistics


def logistic(x: float) -> float:
    x = max(-30.0, min(30.0, x))
    return 1.0 / (1.0 + math.exp(-x))


def actr_recall(schedule_days: list[float], decay_rates: list[float], eval_day: float, tau: float = 1.4, gain: float = 2.0) -> float:
    activation_sum = 0.0
    for t_i, d_i in zip(schedule_days, decay_rates):
        lag = max(1e-4, eval_day - t_i)
        activation_sum += lag ** (-d_i)
    activation = math.log(activation_sum)
    return logistic((activation - tau) * gain)


def demo_horizon_reversal() -> dict[str, float]:
    massed_days = [9.1 + 0.1 * i for i in range(10)]
    massed_decay = [0.65] * 10
    spaced_days = [1.0 + 1.0 * i for i in range(10)]
    spaced_decay = [0.22] * 10

    m_imm = actr_recall(massed_days, massed_decay, eval_day=10.1)
    s_imm = actr_recall(spaced_days, spaced_decay, eval_day=10.1)
    m_del = actr_recall(massed_days, massed_decay, eval_day=40.0)
    s_del = actr_recall(spaced_days, spaced_decay, eval_day=40.0)
    return {
        "massed_day10": m_imm,
        "spaced_day10": s_imm,
        "massed_day40": m_del,
        "spaced_day40": s_del,
    }


def sla_observables(p_vocab: float, p_grammar: float, p_phon: float) -> dict[str, float]:
    lexical = 1.0 - math.exp(-4.5 * p_vocab - 0.8 * p_phon)
    morphosyntax = 1.0 - math.exp(-4.5 * p_grammar - 1.0 * p_phon)
    phonology = 1.0 - math.exp(-4.5 * p_phon - 0.4 * p_grammar)
    composite = (lexical + morphosyntax + phonology) / 3.0
    return {
        "lexical": lexical,
        "morphosyntax": morphosyntax,
        "phonology": phonology,
        "composite": composite,
    }


def eval_cohort_score(policy: tuple[float, float, float, float], seed: int, n_learners: int = 12) -> float:
    rng = random.Random(seed)
    true_mean = 0.70 - 0.80 * sum((w - 0.25) ** 2 for w in policy)
    scores = []
    for _ in range(n_learners):
        eps = [rng.gauss(0.0, 0.35) for _ in range(4)]
        noise = sum(w * e for w, e in zip(policy, eps))
        scores.append(true_mean + noise)
    return statistics.mean(scores)


def demo_fixed_seed_overfitting() -> dict[str, float]:
    baseline = (0.25, 0.25, 0.25, 0.25)
    train_seed = 42
    base_train = eval_cohort_score(baseline, train_seed)

    search_rng = random.Random(7)
    best_policy = baseline
    best_train = base_train
    for _ in range(500):
        raw = [search_rng.gammavariate(0.7, 1.0) for _ in range(4)]
        total = sum(raw)
        cand = (raw[0] / total, raw[1] / total, raw[2] / total, raw[3] / total)
        sc = eval_cohort_score(cand, train_seed)
        if sc > best_train:
            best_train = sc
            best_policy = cand

    test_seeds = list(range(1000, 1100))
    base_test = statistics.mean(eval_cohort_score(baseline, s) for s in test_seeds)
    best_test = statistics.mean(eval_cohort_score(best_policy, s) for s in test_seeds)
    return {
        "base_train": base_train,
        "best_train": best_train,
        "base_test": base_test,
        "best_test": best_test,
        "best_policy_max_weight": max(best_policy),
    }


def main() -> None:
    h = demo_horizon_reversal()
    vocab_only = sla_observables(0.80, 0.10, 0.10)
    balanced = sla_observables(0.34, 0.33, 0.33)
    ov = demo_fixed_seed_overfitting()

    print("=== NEURO-10039 Spec Audit Quantitative Proof ===")
    print(f"[1] Retention horizon reversal (ACT-R spacing):")
    print(f"    Day 10.1 immediate recall: massed={h['massed_day10']:.4f} vs spaced={h['spaced_day10']:.4f} (diff={h['massed_day10'] - h['spaced_day10']:+.4f})")
    print(f"    Day 40.0 delayed recall:   massed={h['massed_day40']:.4f} vs spaced={h['spaced_day40']:.4f} (diff={h['massed_day40'] - h['spaced_day40']:+.4f})")
    print(f"[2] Observable conflation under fixed study budget:")
    print(f"    Vocab-heavy (0.80/0.10/0.10): lexical={vocab_only['lexical']:.4f}, syntax={vocab_only['morphosyntax']:.4f}, phon={vocab_only['phonology']:.4f}, composite={vocab_only['composite']:.4f}")
    print(f"    Balanced    (0.34/0.33/0.33): lexical={balanced['lexical']:.4f}, syntax={balanced['morphosyntax']:.4f}, phon={balanced['phonology']:.4f}, composite={balanced['composite']:.4f}")
    print(f"    Lexical-only gain={vocab_only['lexical'] - balanced['lexical']:+.4f}, composite gain={vocab_only['composite'] - balanced['composite']:+.4f}")
    print(f"[3] Fixed-seed overfitting (seed=42 vs 100 held-out seeds):")
    print(f"    Train seed=42: baseline={ov['base_train']:.4f}, hacked={ov['best_train']:.4f}, gain={ov['best_train'] - ov['base_train']:+.4f}")
    print(f"    Held-out 100:  baseline={ov['base_test']:.4f}, hacked={ov['best_test']:.4f}, gain={ov['best_test'] - ov['base_test']:+.4f}")
    print(f"    Overfitted max modality weight={ov['best_policy_max_weight']:.4f} (true optimum=0.2500)")

    assert h["massed_day10"] > h["spaced_day10"]
    assert h["spaced_day40"] > h["massed_day40"]
    assert vocab_only["lexical"] > balanced["lexical"]
    assert balanced["composite"] > vocab_only["composite"]
    assert ov["best_train"] > ov["base_train"]
    assert ov["best_test"] < ov["base_test"]
    print("ALL EXPLOIT ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
