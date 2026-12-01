from fractions import Fraction


def population(confounded):
    observed = [[0, 0], [0, 0]]
    intervention_successes = [0, 0]
    for maturity in range(2):
        for enrollment_draw in range(10):
            for adoption_draw in range(20):
                if confounded:
                    a = int(enrollment_draw < (9 if maturity else 1))
                    thresholds = (7, 3) if maturity == 0 else (17, 13)
                else:
                    a = int(enrollment_draw < 5)
                    thresholds = (8, 12)
                potential = [int(adoption_draw < t) for t in thresholds]
                observed[a][potential[a]] += 1
                for assigned in range(2):
                    intervention_successes[assigned] += potential[assigned]
    total = sum(map(sum, observed))
    rates = [Fraction(row[1], sum(row)) for row in observed]
    intervention_rates = [Fraction(n, total) for n in intervention_successes]
    return observed, rates, intervention_rates


randomized = population(False)
self_selected = population(True)
assert randomized[:2] == self_selected[:2]
assert randomized[0] == [[120, 80], [80, 120]]
print('Identical observed counts, rows participation 0 and 1, columns adoption 0 and 1:', randomized[0])
for label, (_, rates, intervention) in [('Randomized enrollment', randomized), ('Maturity-driven enrollment', self_selected)]:
    observed_gap = rates[1] - rates[0]
    causal_gap = intervention[1] - intervention[0]
    assert observed_gap == Fraction(1, 5)
    assert causal_gap == Fraction(-1 if label.startswith('Maturity') else 1, 5)
    print(f'{label}: observed adoption gap {observed_gap:+.0%}; intervention effect {causal_gap:+.0%}')
print('Same full observed distribution; intervention effects differ by 40 percentage points.')
