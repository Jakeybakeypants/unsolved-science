from math import sqrt
from random import Random


def simulate(seed, effect):
    rng = Random(seed)
    observed = []
    effects = []
    for _ in range(100):
        for assigned in (0, 1):
            pre = rng.randint(30, 60)
            # Assignment is observational. The untreated trend may vary by group.
            post0 = pre + assigned * (10 - effect)
            post1 = post0 + effect
            assert 0 <= post0 <= 100 and 0 <= post1 <= 100
            post = post1 if assigned else post0
            observed.append((pre, assigned, post))
            effects.append(post1 - post0)
    return observed, sum(effects) / len(effects)


def rmse(rows, predict):
    return sqrt(sum((predict(pre, assigned) - post) ** 2
                    for pre, assigned, post in rows) / len(rows))


def main():
    for seed in (20163, 91427):
        positive, effect_positive = simulate(seed, 10)
        negative, effect_negative = simulate(seed, -10)
        assert positive == negative
        baseline = rmse(positive, lambda pre, assigned: pre + 5)
        candidate = rmse(negative, lambda pre, assigned: pre + 10 * assigned)
        assert (baseline, candidate, effect_positive, effect_negative) == (5, 0, 10, -10)
        print(f'Seed {seed}: {len(positive)} identical observed records across worlds')
        print(f'Both worlds: baseline RMSE {baseline:.1f}; candidate RMSE {candidate:.1f}')
        print(f'True mean intervention effect: {effect_positive:+.1f} vs {effect_negative:+.1f} points')
    print('Synthetic specification counterexample, not a run of the pending verifier.')


if __name__ == '__main__':
    main()
