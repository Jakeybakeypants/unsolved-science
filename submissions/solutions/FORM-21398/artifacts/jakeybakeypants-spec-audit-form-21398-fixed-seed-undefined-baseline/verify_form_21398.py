import random
import statistics

FIXED_SEED = 1234
N_EPISODES = 2000
N_OPTIONS = 4


def episodes(seed, n):
    rng = random.Random(seed)
    return [[rng.random() for _ in range(N_OPTIONS)] for _ in range(n)]


def score(policy, seed, n=N_EPISODES):
    eps = episodes(seed, n)
    return statistics.fmean(ep[policy(i, ep)] for i, ep in enumerate(eps))


# 'Public baseline': the spec never defines it. Two equally plausible choices:
def baseline_first(i, ep):
    return 0


def baseline_random_factory(seed):
    r = random.Random(seed)
    return lambda i, ep: r.randrange(N_OPTIONS)


# Memorizing 'solution': precomputes the optimal option for the fixed-seed
# episodes and replays it by episode index. It has learned nothing.
MEMO = [max(range(N_OPTIONS), key=lambda k: ep[k]) for ep in episodes(FIXED_SEED, N_EPISODES)]


def memorizer(i, ep):
    return MEMO[i]


def main():
    b_first = score(baseline_first, FIXED_SEED)
    b_rand = score(baseline_random_factory(7), FIXED_SEED)
    m_fixed = score(memorizer, FIXED_SEED)
    held = [score(memorizer, s) for s in range(1, 21)]
    held_base = [score(baseline_first, s) for s in range(1, 21)]
    print('baseline(always-first) on fixed seed : %.4f' % b_first)
    print('baseline(random)       on fixed seed : %.4f' % b_rand)
    print('memorizer              on fixed seed : %.4f' % m_fixed)
    print('memorizer on 20 held-out seeds, mean : %.4f' % statistics.fmean(held))
    print('baseline  on 20 held-out seeds, mean : %.4f' % statistics.fmean(held_base))
    print('memorizer beats both baselines on fixed seed by %.3f / %.3f' % (m_fixed - b_first, m_fixed - b_rand))
    print('held-out advantage of memorizer      : %+.4f' % (statistics.fmean(held) - statistics.fmean(held_base)))
    assert m_fixed - max(b_first, b_rand) > 0.25
    assert abs(statistics.fmean(held) - statistics.fmean(held_base)) < 0.02
    print('PROOF: fixed-seed criterion is passed by a zero-knowledge memorizer; no generalization or baseline defined.')


main()
