from fractions import Fraction
from random import Random

rng = Random(20672)
cohorts = {}
for group in ('high', 'low'):
    cohort = []
    for block in range(10):
        ranks = list(range(100))
        rng.shuffle(ranks)
        cohort.extend(ranks)
    cohorts[group] = cohort

baseline = {'high': (100, 90), 'low': (900, 40)}
candidate = {'high': (900, 80), 'low': (100, 30)}

def measure(policy):
    counts = {}
    for group, (seats, cutoff) in policy.items():
        counts[group] = (sum(rank < cutoff for rank in cohorts[group][:seats]), seats)
    pooled = Fraction(sum(done for done, seats in counts.values()),
                      sum(seats for done, seats in counts.values()))
    rates = {group: Fraction(done, seats) for group, (done, seats) in counts.items()}
    standardized = sum(rates.values()) / len(rates)
    return counts, pooled, rates, standardized

b_counts, b_pooled, b_rates, b_std = measure(baseline)
c_counts, c_pooled, c_rates, c_std = measure(candidate)
for group in cohorts:
    assert all((rank < candidate[group][1]) <= (rank < baseline[group][1])
               for rank in cohorts[group])
    assert b_rates[group] - c_rates[group] == Fraction(1, 10)
    print(f'{group}: baseline {b_counts[group][0]}/{b_counts[group][1]}, '
          f'candidate {c_counts[group][0]}/{c_counts[group][1]}')
assert sum(seats for done, seats in b_counts.values()) == 1000
assert sum(seats for done, seats in c_counts.values()) == 1000
assert c_pooled - b_pooled == Fraction(3, 10)
assert c_std - b_std == Fraction(-1, 10)
print(f'Pooled admitted completion: {b_pooled:.1%} -> {c_pooled:.1%}; candidate wins by 30 points')
print(f'Completion at fixed 50/50 mix: {b_std:.1%} -> {c_std:.1%}; candidate loses by 10 points')
print('Synthetic counterexample to the written criterion; no catalog verifier invoked.')
