import random
import statistics

# HLTH-20091 spec audit repro (stdlib only).
# The source paper is a qualitative key-informant study of ethical, social and
# cultural issues. The catalog nonetheless assigns tier2_simulation /
# docker_benchmark with the criterion 'Reproducible simulation or fixed-seed
# benchmark container objectively beating the public baseline'.
# No benchmark, metric, ground truth, baseline value or seed policy is defined,
# and compute_runs_on is contributor_local. We model the weakest legal
# submission: an information-free coin-flip 'model' on a synthetic N-item
# benchmark, where the contributor picks the fixed seed.

N_ITEMS = 200


def score_for_seed(seed):
    # Accuracy of a pure coin-flip predictor (zero information) at this seed.
    bits = random.Random(seed).getrandbits(N_ITEMS)
    return bits.bit_count() / N_ITEMS


def first_passing_seed(threshold, limit):
    for s in range(limit):
        if score_for_seed(s) > threshold:
            return s
    return None


def main():
    print('Null model: coin-flip accuracy on %d items (true skill = 0.5)' % N_ITEMS)

    # 1) Unspecified baseline: the contributor-chosen fixed seed beats any
    #    plausible baseline value with a null model.
    results = {}
    for thr in (0.55, 0.60, 0.62):
        s = first_passing_seed(thr, 60000)
        results[thr] = s
        if s is None:
            print('baseline %.2f: no seed found in 60000 tries' % thr)
        else:
            print('baseline %.2f: seed %d gives null-model score %.3f > baseline'
                  % (thr, s, score_for_seed(s)))

    # 2) Held-out seeds: the same null model has no real edge.
    held = [score_for_seed(10_000_000 + i) for i in range(5000)]
    mean = statistics.fmean(held)
    frac = sum(1 for h in held if h > 0.55) / len(held)
    print('held-out seeds: mean score %.4f (chance = 0.5), pass rate vs 0.55 = %.3f'
          % (mean, frac))

    # 3) Cherry-picked seed does not generalize.
    s60 = results[0.60]
    if s60 is not None:
        again = [score_for_seed(s60 + 1 + i) for i in range(2000)]
        print('neighbouring seeds after cherry-picked seed %d: mean %.4f, pass-rate vs 0.60 = %.4f'
              % (s60, statistics.fmean(again),
                 sum(1 for a in again if a > 0.60) / len(again)))

    assert results[0.55] is not None and results[0.60] is not None
    assert abs(mean - 0.5) < 0.01
    print('PROOF: zero-skill model beats the (unspecified) public baseline under a '
          'contributor-chosen fixed seed, while true held-out performance is chance. '
          'The verification.criteria cannot distinguish skill from seed selection, '
          'and nothing ties the benchmark to the qualitative source study.')


main()
