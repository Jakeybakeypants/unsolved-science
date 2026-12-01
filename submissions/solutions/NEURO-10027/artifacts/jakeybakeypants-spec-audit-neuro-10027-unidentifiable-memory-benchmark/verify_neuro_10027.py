import math
import random


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def hadamard(n):
    h = [[1.0]]
    while len(h) < n:
        h = [r + r for r in h] + [r + [-x for x in r] for r in h]
    return h


def generate_patterns(n_patterns, dim, seed):
    rng = random.Random(seed)
    return [
        [1.0 if rng.random() < 0.5 else -1.0 for _ in range(dim)]
        for _ in range(n_patterns)
    ]


def corrupt_cues(patterns, flip_prob, seed):
    rng = random.Random(seed)
    return [
        [-x if rng.random() < flip_prob else x for x in p]
        for p in patterns
    ]


def eval_predictions(preds, targets):
    exact = sum(1 for p, t in zip(preds, targets) if p == t) / len(targets)
    total_bits = len(targets) * len(targets[0])
    bit_acc = sum(
        1 for p, t in zip(preds, targets) for x, y in zip(p, t) if x == y
    ) / total_bits
    return exact, bit_acc


def hebbian_hopfield_recall(patterns, cues, steps=3):
    dim = len(patterns[0])
    w = [[0.0] * dim for _ in range(dim)]
    for p in patterns:
        for i in range(dim):
            pi = p[i]
            row = w[i]
            for j in range(dim):
                if i != j:
                    row[j] += pi * p[j] / dim
    preds = []
    for cue in cues:
        state = list(cue)
        for _ in range(steps):
            state = [1.0 if dot(w[i], state) >= 0.0 else -1.0 for i in range(dim)]
        preds.append(state)
    return preds


def solve_linear_system(a_mat, b_mat):
    k = len(a_mat)
    d = len(b_mat[0])
    m = [list(a_mat[i]) + list(b_mat[i]) for i in range(k)]
    for col in range(k):
        piv = max(range(col, k), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        inv_diag = 1.0 / m[col][col]
        row_col = m[col]
        for j in range(col, k + d):
            row_col[j] *= inv_diag
        for r in range(k):
            if r != col:
                factor = m[r][col]
                if factor != 0.0:
                    row_r = m[r]
                    for j in range(col, k + d):
                        row_r[j] -= factor * row_col[j]
    return [m[i][k:] for i in range(k)]


def build_distributed_weights(patterns, reg=0.01):
    k = len(patterns)
    gram = [
        [dot(patterns[i], patterns[j]) + (reg if i == j else 0.0) for j in range(k)]
        for i in range(k)
    ]
    w_dist = solve_linear_system(gram, patterns)
    h = hadamard(k)
    dim = len(patterns[0])
    w_holo = [
        [sum(h[m][i] * w_dist[m][j] for m in range(k)) for j in range(dim)]
        for i in range(k)
    ]
    return w_holo, h


def distributed_holographic_recall(patterns, cues, w_holo, h):
    k = len(patterns)
    preds = []
    for cue in cues:
        latent = [dot(w_holo[i], cue) for i in range(k)]
        best_m = max(range(k), key=lambda m: dot(h[m], latent))
        preds.append(list(patterns[best_m]))
    return preds


def localized_slot_recall(slots, cues):
    preds = []
    for cue in cues:
        best_m = max(range(len(slots)), key=lambda m: dot(slots[m], cue))
        preds.append(list(slots[best_m]))
    return preds


def fraction_weights_changed_on_ablation(patterns):
    k = len(patterns)
    dim = len(patterns[0])
    # Localized slot store: ablating memory 0 modifies only slot 0 (1/k of weights)
    loc_changed = dim / (k * dim)

    # Distributed holographic store: ablating memory 0 modifies w_holo globally
    w_full, _ = build_distributed_weights(patterns)
    ablated = [[0.0] * dim] + [list(p) for p in patterns[1:]]
    w_abl, _ = build_distributed_weights(ablated)
    changed = sum(
        1
        for i in range(k)
        for j in range(dim)
        if abs(w_full[i][j] - w_abl[i][j]) > 1e-9
    )
    dist_changed = changed / (k * dim)
    return loc_changed, dist_changed


def main():
    n_patterns = 16
    dim = 64
    flip_prob = 0.18
    fixed_seed = 42
    unseen_seed = 999

    patterns_fixed = generate_patterns(n_patterns, dim, seed=fixed_seed)
    cues_fixed = corrupt_cues(patterns_fixed, flip_prob, seed=fixed_seed + 1)

    # 1. Public associative baseline vs mechanistically incompatible stores
    base_preds = hebbian_hopfield_recall(patterns_fixed, cues_fixed)
    base_exact, base_bit = eval_predictions(base_preds, patterns_fixed)

    loc_preds = localized_slot_recall(patterns_fixed, cues_fixed)
    loc_exact, loc_bit = eval_predictions(loc_preds, patterns_fixed)

    w_holo, h = build_distributed_weights(patterns_fixed)
    dist_preds = distributed_holographic_recall(patterns_fixed, cues_fixed, w_holo, h)
    dist_exact, dist_bit = eval_predictions(dist_preds, patterns_fixed)

    loc_ablation, dist_ablation = fraction_weights_changed_on_ablation(patterns_fixed)

    # 2. Fixed-seed memorization cheat (overfits contributor_local fixed seed)
    memorized_fixed_table = [list(p) for p in patterns_fixed]
    cheat_fixed_exact, cheat_fixed_bit = eval_predictions(memorized_fixed_table, patterns_fixed)

    patterns_unseen = generate_patterns(n_patterns, dim, seed=unseen_seed)
    cheat_unseen_exact, cheat_unseen_bit = eval_predictions(memorized_fixed_table, patterns_unseen)

    print("=== NEURO-10027 Spec Audit Quantitative Repro ===")
    print(f"Task: K={n_patterns} patterns, D={dim} units, cue_flip={flip_prob:.2f}")
    print(
        f"Hebbian Baseline      (seed={fixed_seed}): exact={base_exact:.4f}, bit_acc={base_bit:.4f}"
    )
    print(
        f"Localized Slot Store  (seed={fixed_seed}): exact={loc_exact:.4f}, bit_acc={loc_bit:.4f}, "
        f"ablation_footprint={loc_ablation:.4f}"
    )
    print(
        f"Distributed Matrix    (seed={fixed_seed}): exact={dist_exact:.4f}, bit_acc={dist_bit:.4f}, "
        f"ablation_footprint={dist_ablation:.4f}"
    )
    print(
        f"Fixed-Seed Cheat      (seed={fixed_seed}): exact={cheat_fixed_exact:.4f}, bit_acc={cheat_fixed_bit:.4f}"
    )
    print(
        f"Fixed-Seed Cheat      (seed={unseen_seed}): exact={cheat_unseen_exact:.4f}, bit_acc={cheat_unseen_bit:.4f}"
    )

    assert loc_exact > base_exact and dist_exact > base_exact
    assert abs(loc_exact - dist_exact) < 1e-9
    assert dist_ablation > 10.0 * loc_ablation
    assert cheat_fixed_exact > base_exact and cheat_unseen_exact < 0.1
    print("PROOF_OK: Identical benchmark retrieval accuracy across opposite storage loci, and trivial fixed-seed gaming.")


if __name__ == "__main__":
    main()
