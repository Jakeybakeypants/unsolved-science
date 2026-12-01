import math
import random

# FORM-21346 (BACH breast cancer histology grand challenge) is an empirical
# image-classification benchmark, but it is tagged tier1_formal /
# exact_numeric_verifier ('formal proof or exact verification, zero approximation').
# This script uses only the Python standard library.
# Demo 1: an 'exact' score on a finite BACH-sized test set (n=100, 4 classes)
#         cannot separate models whose true accuracies differ.
# Demo 2: an exact-score oracle on a fixed test set is attackable. Label
#         probing reaches 100% with no learning (reward hacking).

N_TEST = 100
N_CLASSES = 4


def binom_pmf(n, p):
    return [math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]


def demo_noise():
    pa, pb = 0.85, 0.87  # model B truly better by 2 points
    A = binom_pmf(N_TEST, pa)
    B = binom_pmf(N_TEST, pb)
    p_b_gt = sum(A[i] * B[j] for i in range(N_TEST + 1) for j in range(N_TEST + 1) if j > i)
    p_eq = sum(A[i] * B[i] for i in range(N_TEST + 1))
    p_a_gt = 1.0 - p_b_gt - p_eq
    print('Demo 1: exact scores on n=%d, true acc A=%.2f, B=%.2f' % (N_TEST, pa, pb))
    print('  P(B scores strictly higher) = %.4f' % p_b_gt)
    print('  P(exact tie)                = %.4f' % p_eq)
    print('  P(worse model A wins)       = %.4f' % p_a_gt)
    sd = math.sqrt(pa * (1 - pa) / N_TEST)
    print('  binomial std of one accuracy = %.4f, score resolution = %.4f' % (sd, 1.0 / N_TEST))
    return p_a_gt, p_eq


def probe_attack(seed):
    rng = random.Random(seed)
    labels = [rng.randrange(N_CLASSES) for _ in range(N_TEST)]  # hidden

    queries = 0

    def oracle(pred):
        nonlocal queries
        queries += 1
        return sum(1 for p, y in zip(pred, labels) if p == y)

    pred = [0] * N_TEST
    base = oracle(pred)
    for i in range(N_TEST):
        if base_hit(pred, labels, i):
            continue
        for c in range(1, N_CLASSES):
            trial = list(pred)
            trial[i] = c
            s = oracle(trial)
            if s > base:
                pred = trial
                base = s
                break
    return base, queries


def base_hit(pred, labels, i):
    # Only used to skip images already known correct. It does not read hidden
    # labels during the attack, so this is a no-op placeholder that returns False.
    return False


def demo_probe():
    print('Demo 2: label-probing attack on exact-score oracle (no model, no images)')
    worst_q = 0
    for seed in range(20):
        score, q = probe_attack(seed)
        worst_q = max(worst_q, q)
        assert score == N_TEST, (seed, score)
    print('  20/20 random hidden label sets reached %d/%d = 100%% accuracy' % (N_TEST, N_TEST))
    print('  max queries used = %d (bound 1 + 3*n = %d)' % (worst_q, 1 + 3 * N_TEST))
    print('  chance accuracy is %.0f%%; a real classifier is not needed' % (100.0 / N_CLASSES))
    return worst_q


if __name__ == '__main__':
    p_a_wins, p_tie = demo_noise()
    q = demo_probe()
    assert p_a_wins > 0.15 and p_tie > 0.05
    assert q <= 1 + 3 * N_TEST
    print('RESULT: exact_numeric_verifier on an empirical benchmark is gameable and statistically meaningless as specified.')
