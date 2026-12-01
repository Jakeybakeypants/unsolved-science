from collections import Counter
from fractions import Fraction


def trace_law(initial, transitions, blocked=None):
    def walk(state, trace, mass):
        enabled = [(event, target) for event, target in transitions[state].items()
                   if event != blocked]
        if not enabled:
            law[trace] += mass
            return
        for event, target in enabled:
            walk(target, trace + (event,), mass / len(enabled))

    law = Counter()
    for state, mass in initial.items():
        walk(state, (), mass)
    assert sum(law.values()) == 1
    return law


def total_variation(left, right):
    return sum(abs(left[key] - right[key]) for key in left.keys() | right.keys()) / 2


def probability_b_occurs(law):
    return sum(mass for trace, mass in law.items() if 'B' in trace)


parallel = {'start': {'A': 'after_a', 'B': 'after_b'},
            'after_a': {'B': 'end'}, 'after_b': {'A': 'end'}, 'end': {}}
serial = {'ab': {'A': 'after_a'}, 'ba': {'B': 'after_b'},
          'after_a': {'B': 'end'}, 'after_b': {'A': 'end'}, 'end': {}}
parallel_initial = {'start': Fraction(1)}
serial_initial = {'ab': Fraction(1, 2), 'ba': Fraction(1, 2)}

logged_parallel = trace_law(parallel_initial, parallel)
logged_serial = trace_law(serial_initial, serial)
expected = {('A', 'B'): Fraction(1, 2), ('B', 'A'): Fraction(1, 2)}
assert logged_parallel == logged_serial == expected
observed_gap = total_variation(logged_parallel, logged_serial)

# Disable A without changing the initial branch or any B transitions.
blocked_parallel = trace_law(parallel_initial, parallel, blocked='A')
blocked_serial = trace_law(serial_initial, serial, blocked='A')
p_parallel = probability_b_occurs(blocked_parallel)
p_serial = probability_b_occurs(blocked_serial)
blocked_gap = total_variation(blocked_parallel, blocked_serial)
assert observed_gap == 0
assert (p_parallel, p_serial, blocked_gap) == (1, Fraction(1, 2), Fraction(1, 2))

print('Both exact observational laws: P(AB) = 1/2, P(BA) = 1/2; all other traces have probability zero')
print(f'Observational total variation: {observed_gap}')
print(f'P(B occurs with A disabled): parallel = {p_parallel}, serial = {p_serial}')
print(f'Total variation with A disabled: {blocked_gap}')
