from fractions import Fraction as F


def evaluate(strata):
    # Each stratum has equal population weight. Rows contain the chance of
    # receiving extra time and the two potential success probabilities.
    joint = {(t, y): F(0) for t in (0, 1) for y in (0, 1)}
    intervention = [F(0), F(0)]
    weight = F(1, len(strata))
    for extra_time, standard_success, extra_success in strata:
        for t, assigned, success in ((0, 1 - extra_time, standard_success), (1, extra_time, extra_success)):
            intervention[t] += weight * success
            joint[t, 1] += weight * assigned * success
            joint[t, 0] += weight * assigned * (1 - success)
    observed = [joint[t, 1] / (joint[t, 0] + joint[t, 1]) for t in (0, 1)]
    return joint, observed, intervention


worlds = {
    'Random assignment': [(F(1, 2), F(2, 5), F(3, 5))] * 2,
    'Assignment by latent readiness': [
        (F(1, 5), F(3, 10), F(1, 5)),
        (F(4, 5), F(4, 5), F(7, 10)),
    ],
}
results = [evaluate(rows) for rows in worlds.values()]
assert results[0][0] == results[1][0]
for label, (joint, observed, intervention) in zip(worlds, results):
    counts = [tuple(int(1000 * joint[t, y]) for y in (0, 1)) for t in (0, 1)]
    assert counts == [(300, 200), (200, 300)]
    gap = observed[1] - observed[0]
    effect = intervention[1] - intervention[0]
    print(label)
    print(f'  Expected counts per 1000 (incorrect, correct): standard={counts[0]}, extra={counts[1]}')
    print(f'  Observed accuracy difference: {100 * float(gap):+.1f} percentage points')
    print(f'  Intervention accuracies: standard={float(intervention[0]):.1%}, extra={float(intervention[1]):.1%}')
    print(f'  Average causal effect: {100 * float(effect):+.1f} percentage points')
assert [causal[1] - causal[0] for _, _, causal in results] == [F(1, 5), -F(1, 10)]
print('Exact equality of the observed joint distributions verified.')
print('Any number of independent replications measuring only time condition and correctness has the same data distribution in both worlds.')
