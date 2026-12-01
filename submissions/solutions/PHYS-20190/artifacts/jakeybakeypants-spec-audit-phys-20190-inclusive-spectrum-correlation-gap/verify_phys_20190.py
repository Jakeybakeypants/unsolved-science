from collections import defaultdict
from fractions import Fraction as F

# Synthetic energy bins in arbitrary units, not fitted nuclear data.
# Each key lists the neutron energies in one event type.
paired = {(2,): F(1, 2), (1, 3): F(1, 2)}
clustered = {(2,): F(1, 2), (1, 1): F(1, 4), (3, 3): F(1, 4)}


def observables(law):
    assert sum(law.values()) == 1 and all(p > 0 for p in law.values())
    multiplicity = defaultdict(F)
    bin_yield = defaultdict(F)
    marked_neutron = defaultdict(F)
    for event, p in law.items():
        n = len(event)
        multiplicity[n] += p
        for energy in event:
            bin_yield[energy] += p
            marked_neutron[n, energy] += p / n
    mean_n = sum(n * p for n, p in multiplicity.items())
    inclusive = {e: weight / mean_n for e, weight in bin_yield.items()}
    conditional = {key: weight / multiplicity[key[0]] for key, weight in marked_neutron.items()}
    return dict(multiplicity), inclusive, conditional


def two_neutron_stats(law):
    mass = sum(p for event, p in law.items() if len(event) == 2)
    events = {event: p / mass for event, p in law.items() if len(event) == 2}
    mean = sum(p * sum(event) for event, p in events.items())
    variance = sum(p * (sum(event) - mean) ** 2 for event, p in events.items())
    return mean, variance, events.get((3, 3), F(0))


def show(values):
    return ', '.join(f'{key}: {values[key]}' for key in sorted(values))


left = observables(paired)
right = observables(clustered)
assert left == right
assert left[0] == {1: F(1, 2), 2: F(1, 2)}
assert left[1] == {1: F(1, 3), 2: F(1, 3), 3: F(1, 3)}
a = two_neutron_stats(paired)
b = two_neutron_stats(clustered)
assert a == (4, 0, 0) and b == (4, 4, F(1, 2))
print('Exact agreement in multiplicity probabilities:', show(left[0]))
print('Exact agreement in pooled energy-bin probabilities:', show(left[1]))
print('Exact agreement in one-neutron probabilities given multiplicity:', show(left[2]))
print(f'Two-neutron events: mean total energy = {a[0]} in both laws')
print(f'Two-neutron events: total-energy variance = {a[1]} versus {b[1]}')
print(f'Two-neutron events: probability both are in the high bin = {a[2]} versus {b[2]}')
