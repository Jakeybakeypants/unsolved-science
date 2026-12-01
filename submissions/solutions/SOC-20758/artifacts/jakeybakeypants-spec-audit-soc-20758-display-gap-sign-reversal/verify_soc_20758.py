from collections import Counter
from fractions import Fraction

N = 100
GROUPS = ('disabled', 'comparison')


def build_world(counts):
    observed = Counter()
    intentional_rates = {}
    for group in GROUPS:
        intentional_count, signal_loss_count = counts[group]
        assert 0 <= intentional_count <= intentional_count + signal_loss_count <= N
        intentional_rates[group] = Fraction(intentional_count, N)
        for i in range(N):
            intentional = i < intentional_count
            signal_lost = intentional_count <= i < intentional_count + signal_loss_count
            visible_frustration = not (intentional or signal_lost)
            observed[group, 'felt frustration', 'perceived rule to stay calm', visible_frustration] += 1
    return observed, intentional_rates


def pp(value):
    return f'{float(100 * value):+.0f} percentage points'


a, intention_a = build_world({'disabled': (60, 0), 'comparison': (40, 0)})
b, intention_b = build_world({'disabled': (20, 40), 'comparison': (40, 0)})
assert a == b
absence = {
    group: Fraction(a[group, 'felt frustration', 'perceived rule to stay calm', False], N)
    for group in GROUPS
}
observed_gap = absence['disabled'] - absence['comparison']
gap_a = intention_a['disabled'] - intention_a['comparison']
gap_b = intention_b['disabled'] - intention_b['comparison']
assert observed_gap == gap_a == -gap_b == Fraction(1, 5)

# Endpoint worlds attain the bounds when intentional suppression always hides the signal.
low, intention_low = build_world({'disabled': (0, 60), 'comparison': (40, 0)})
high, intention_high = build_world({'disabled': (60, 0), 'comparison': (0, 40)})
assert low == high == a
assert intention_low['disabled'] - intention_low['comparison'] == -absence['comparison']
assert intention_high['disabled'] - intention_high['comparison'] == absence['disabled']

print('Exact match on all observed counts: group, felt emotion, perceived rule, coded display')
print(f'No visible frustration: disabled={float(absence["disabled"]):.0%}, comparison={float(absence["comparison"]):.0%}')
print('Observed display gap in both worlds:', pp(observed_gap))
print('Intentional suppression gap, world A:', pp(gap_a))
print('Intentional suppression gap, world B:', pp(gap_b))
print('Sharp bounds from these observations under the stated model:', pp(-absence['comparison']), 'to', pp(absence['disabled']))
