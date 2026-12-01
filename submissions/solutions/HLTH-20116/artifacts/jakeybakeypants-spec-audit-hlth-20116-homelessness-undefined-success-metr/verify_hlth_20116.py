import random


def simulate(rate_per_year, mean_dur, seed, hotel_night=False):
    # Poisson arrivals of homelessness episodes, exponential durations.
    # Warm-up of 1500 days gives steady state (mean durations are <= 180 days).
    rng = random.Random(seed)
    lam = rate_per_year / 365.0
    t = -1500.0
    pit = 0
    annual = 0
    while t < 365.0:
        t += rng.expovariate(lam)
        if t >= 365.0:
            break
        end = t + rng.expovariate(1.0 / mean_dur)
        # Point-in-time (PIT) count on day 0: stock of people homeless that night.
        if t <= 0.0 < end and not hotel_night:
            pit += 1
        # Annual prevalence: episodes overlapping the year [0, 365).
        if end > 0.0 and t < 365.0:
            annual += 1
    return pit, annual


def mean_over_seeds(rate, dur, hotel=False, n=20):
    p = 0.0
    a = 0.0
    for s in range(n):
        pp, aa = simulate(rate, dur, 1000 + s, hotel)
        p += pp
        a += aa
    return p / n, a / n


def main():
    # Baseline: 1000 new episodes/yr, mean 180 days -> Little's law L = lam*W
    base_rate, base_dur = 1000.0, 180.0
    # Policy A ('rapid exit' with heavy recidivism/churn): 3000 episodes/yr, mean 20 days
    a_rate, a_dur = 3000.0, 20.0

    print('Analytic PIT stock (Little law) baseline: %.1f' % (base_rate * base_dur / 365.0))
    print('Analytic PIT stock (Little law) policy A: %.1f' % (a_rate * a_dur / 365.0))

    pit0, ann0 = mean_over_seeds(base_rate, base_dur)
    pit1, ann1 = mean_over_seeds(a_rate, a_dur)
    pit2, ann2 = mean_over_seeds(base_rate, base_dur, hotel=True)

    print('Baseline          : PIT=%.1f annual_episodes=%.1f' % (pit0, ann0))
    print('Policy A (churn)  : PIT=%.1f annual_episodes=%.1f' % (pit1, ann1))
    print('Policy B (hotel on count night, nothing else changes): PIT=%.1f annual_episodes=%.1f' % (pit2, ann2))

    pit_drop = 1.0 - pit1 / pit0
    ann_rise = ann1 / ann0 - 1.0
    print('Policy A: PIT drop = %.1f%%, annual homelessness change = %+.1f%%' % (100 * pit_drop, 100 * ann_rise))
    print('Policy B: PIT drop = %.1f%%, annual change = %+.1f%%' % (100 * (1 - pit2 / pit0), 100 * (ann2 / ann0 - 1)))

    assert pit_drop > 0.60, 'policy A should look like a large PIT success'
    assert ann_rise > 0.50, 'policy A should worsen annual prevalence'
    assert pit2 == 0.0 and abs(ann2 - ann0) < 1e-9, 'count-night gaming zeroes PIT with no real change'

    # Tier / verifier mismatch demonstrated on the spec text itself
    spec = {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'verifier_repo': 'verifiers/pending/hlth-20116',
    }
    measurable_tokens = ['threshold', 'count', 'prevalence', 'incidence', 'rate', 'months', 'functional zero', 'definition']
    found = [w for w in measurable_tokens if w in spec['criteria'].lower()]
    print('Quantitative/identifying tokens in criteria:', found)
    assert found == [], 'criteria define no observable, threshold, or horizon'
    assert 'pending' in spec['verifier_repo']

    print('PROOF: the same intervention is a >60%% success on PIT and a >50%% failure on annual prevalence;')
    print('a count-night-only action gives a perfect PIT of 0. The spec fixes no observable, so success is unidentifiable and gameable.')


main()
