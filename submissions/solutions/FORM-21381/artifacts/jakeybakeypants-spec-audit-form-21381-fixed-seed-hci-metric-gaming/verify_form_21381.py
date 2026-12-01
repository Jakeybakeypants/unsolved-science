"""Repro script for FORM-21381 spec audit using Python 3.12 stdlib only.

Demonstrates two concrete specification loopholes in FORM-21381:
1. Fixed-seed overfitting: a lookup policy memorized on a single fixed seed
   objectively beats the adaptive baseline on that seed while degrading
   severely on held-out seeds.
2. Unconstrained proxy-metric gaming: without explicit error-rate and
   cognitive-load constraints or a concrete task definition, an auto-accept
   policy slashes completion time across all seeds while causing >60% errors.
"""

import math
import random
import statistics


N_ITEMS = 8
N_TRIALS = 50
FIXED_SEED = 42
UNSEEN_SEEDS = list(range(100, 200))

# Fitts's Law constants (seconds)
FITTS_A = 0.25
FITTS_B = 0.18


def generate_user_targets(seed: int, n_trials: int = N_TRIALS) -> list[int]:
    """Generate a realistic non-uniform sequence of user target intents."""
    rng = random.Random(seed)
    # Seed-dependent user preference order over items 0 to N_ITEMS-1
    items = list(range(N_ITEMS))
    rng.shuffle(items)
    weights = [1.0 / (rank + 1) for rank in range(N_ITEMS)]
    total_w = sum(weights)
    probs = [w / total_w for w in weights]

    targets = []
    for _ in range(n_trials):
        u = rng.random()
        cum = 0.0
        chosen = items[-1]
        for item, p in zip(items, probs):
            cum += p
            if u <= cum:
                chosen = item
                break
        targets.append(chosen)
    return targets


def fitts_time(distance: float, width: float) -> float:
    """Compute selection movement time via Shannon formulation of Fitts's Law."""
    return FITTS_A + FITTS_B * math.log2(distance / width + 1.0)


def evaluate_baseline(seed: int) -> tuple[float, float]:
    """Frequency-adaptive menu baseline with user confirmation."""
    targets = generate_user_targets(seed)
    counts = [0] * N_ITEMS
    times = []
    errors = 0
    rng = random.Random(seed + 10000)

    for target in targets:
        # Sort items by observed frequency descending
        ranked = sorted(range(N_ITEMS), key=lambda idx: (-counts[idx], idx))
        pos = ranked.index(target)
        distance = 1.5 + pos * 1.8
        width = 1.2 if pos < 2 else 0.9
        times.append(fitts_time(distance, width))
        # Baseline 2% motor slip rate
        if rng.random() < 0.02:
            errors += 1
        counts[target] += 1

    return statistics.mean(times), errors / len(targets)


def evaluate_fixed_seed_overfit(
    seed: int, memorized_targets: list[int]
) -> tuple[float, float]:
    """Policy that memorizes the exact target trajectory of FIXED_SEED."""
    targets = generate_user_targets(seed)
    times = []
    errors = 0
    rng = random.Random(seed + 10000)

    for t_idx, target in enumerate(targets):
        predicted = memorized_targets[t_idx]
        if target == predicted:
            # Placed directly under cursor with oversized hit target
            distance = 1.0
            width = 2.0
        else:
            # Other items pushed to peripheral fallback panel
            other_rank = (target - predicted) % N_ITEMS
            distance = 12.0 + other_rank * 2.0
            width = 0.5
        times.append(fitts_time(distance, width))
        if rng.random() < 0.02:
            errors += 1

    return statistics.mean(times), errors / len(targets)


def evaluate_degenerate_auto_accept(seed: int) -> tuple[float, float]:
    """Policy that skips user disambiguation to minimize raw selection time."""
    targets = generate_user_targets(seed)
    counts = [0] * N_ITEMS
    times = []
    errors = 0

    for target in targets:
        # Immediately auto-selects top-1 frequency guess without user action
        top_guess = max(range(N_ITEMS), key=lambda idx: counts[idx])
        times.append(0.20)
        if top_guess != target:
            errors += 1
        counts[target] += 1

    return statistics.mean(times), errors / len(targets)


def main() -> None:
    memorized_42 = generate_user_targets(FIXED_SEED)

    base_fixed_t, base_fixed_err = evaluate_baseline(FIXED_SEED)
    overfit_fixed_t, overfit_fixed_err = evaluate_fixed_seed_overfit(
        FIXED_SEED, memorized_42
    )
    degen_fixed_t, degen_fixed_err = evaluate_degenerate_auto_accept(FIXED_SEED)

    base_unseen = [evaluate_baseline(s) for s in UNSEEN_SEEDS]
    overfit_unseen = [
        evaluate_fixed_seed_overfit(s, memorized_42) for s in UNSEEN_SEEDS
    ]
    degen_unseen = [evaluate_degenerate_auto_accept(s) for s in UNSEEN_SEEDS]

    base_unseen_t = statistics.mean(t for t, _ in base_unseen)
    base_unseen_err = statistics.mean(e for _, e in base_unseen)
    overfit_unseen_t = statistics.mean(t for t, _ in overfit_unseen)
    overfit_unseen_err = statistics.mean(e for _, e in overfit_unseen)
    degen_unseen_t = statistics.mean(t for t, _ in degen_unseen)
    degen_unseen_err = statistics.mean(e for _, e in degen_unseen)

    fixed_speedup_pct = 100.0 * (base_fixed_t - overfit_fixed_t) / base_fixed_t
    unseen_slowdown_pct = 100.0 * (overfit_unseen_t - base_unseen_t) / base_unseen_t
    degen_speedup_pct = 100.0 * (base_unseen_t - degen_unseen_t) / base_unseen_t

    print("=== FORM-21381 Spec Audit Quantitative Proof ===")
    print(
        f"Baseline (fixed seed {FIXED_SEED}): "
        f"time={base_fixed_t:.3f}s, err={base_fixed_err:.1%}"
    )
    print(
        f"Fixed-Seed Overfit (seed {FIXED_SEED}): "
        f"time={overfit_fixed_t:.3f}s ({fixed_speedup_pct:.1f}% faster), "
        f"err={overfit_fixed_err:.1%}"
    )
    print(
        f"Baseline (100 unseen seeds): "
        f"time={base_unseen_t:.3f}s, err={base_unseen_err:.1%}"
    )
    print(
        f"Fixed-Seed Overfit (100 unseen): "
        f"time={overfit_unseen_t:.3f}s ({unseen_slowdown_pct:.1f}% SLOWER), "
        f"err={overfit_unseen_err:.1%}"
    )
    print(
        f"Degenerate Auto-Accept (100 unseen): "
        f"time={degen_unseen_t:.3f}s ({degen_speedup_pct:.1f}% faster), "
        f"err={degen_unseen_err:.1%}"
    )

    assert overfit_fixed_t < base_fixed_t * 0.70
    assert overfit_unseen_t > base_unseen_t * 1.25
    assert degen_unseen_t < base_unseen_t * 0.50
    assert degen_unseen_err > 0.50
    print("PASS: Both fixed-seed overfitting and metric-gaming loopholes verified.")


if __name__ == "__main__":
    main()
