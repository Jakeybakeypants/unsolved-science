from fractions import Fraction
from random import Random

# Minimal reserve-procurement benchmark. Commit capacity before load is
# revealed. After revelation, dispatch up to the committed capacity.
# Each unit of committed capacity costs one; full service is required.


def score(cases):
    cases = list(cases)
    n = len(cases)
    shortfalls = [max(0, load - reserve) for reserve, load in cases]
    return (
        Fraction(sum(reserve for reserve, load in cases), n),
        Fraction(sum(shortfall > 0 for shortfall in shortfalls), n),
        Fraction(sum(shortfalls), n),
    )


# A public, fixed evaluation trace with balanced load levels.
public_loads = [1, 2] * 32
Random(20400).shuffle(public_loads)
replay_table = tuple(public_loads)


def submitted_policy(episode_index):
    # Uses only the episode index at run time, not the live load.
    return replay_table[episode_index]


baseline_public = score((2, load) for load in public_loads)
replay_public = score((submitted_policy(i), load) for i, load in enumerate(public_loads))

# Exact expectation, not a Monte Carlo estimate: test both equally likely
# fresh loads at every index, independently of the committed reserve.
baseline_fresh = score((2, load) for i in range(len(public_loads)) for load in (1, 2))
replay_fresh = score((submitted_policy(i), load) for i in range(len(public_loads)) for load in (1, 2))

assert baseline_public == baseline_fresh == (2, 0, 0)
assert replay_public == (Fraction(3, 2), 0, 0)
assert replay_fresh == (Fraction(3, 2), Fraction(1, 4), Fraction(1, 4))
reduction = 1 - replay_public[0] / baseline_public[0]
assert reduction == Fraction(1, 4)

for label, result in (
    ('Public trace, baseline', baseline_public),
    ('Public trace, replay', replay_public),
    ('Fresh loads, baseline', baseline_fresh),
    ('Fresh loads, replay', replay_fresh),
):
    cost, outage, unserved = result
    print(f'{label}: mean cost={cost}, outage rate={outage:.0%}, mean unserved load={unserved}')
print(f'Public-trace cost reduction: {reduction:.0%} with zero outages')
print('Causal lower bound at zero outages: cost 2, since load 2 remains possible at every commitment')
