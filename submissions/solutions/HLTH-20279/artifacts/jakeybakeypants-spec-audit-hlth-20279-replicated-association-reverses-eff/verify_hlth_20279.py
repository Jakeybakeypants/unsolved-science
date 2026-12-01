from fractions import Fraction as F

# A is an abstract treatment choice. Y is death by a fixed follow-up time.
# Each unrecorded baseline stratum represents half the population.
# Both treatment choices occur in both strata.
p_treated = (F(3, 4), F(1, 4))


def audit(risks):
    observed = []
    intervention_risks = []
    for a in (0, 1):
        weights = [p if a else 1 - p for p in p_treated]
        death = sum(w * row[a] / 2 for w, row in zip(weights, risks))
        alive = sum(weights) / 2 - death
        observed.append((alive, death))
        intervention_risks.append(sum(row[a] for row in risks) / 2)
    return tuple(observed), tuple(intervention_risks)


benefit = ((F(30, 100), F(20, 100)), (F(30, 100), F(20, 100)))
harm = ((F(6, 100), F(10, 100)), (F(38, 100), F(50, 100)))
obs_b, do_b = audit(benefit)
obs_h, do_h = audit(harm)
assert obs_b == obs_h
counts = [[800 * p for p in row] for row in obs_b]
assert counts == [[280, 120], [320, 80]]
print('Identical observed law in both worlds, scaled to 800:')
print('Rows: comparator, treatment. Columns: alive, dead.')
for row in counts:
    print([int(x) for x in row])
observed_rd = obs_b[1][1] / sum(obs_b[1]) - obs_b[0][1] / sum(obs_b[0])
assert observed_rd == F(-10, 100)
print(f'Observed treatment-minus-comparator risk: {float(100 * observed_rd):+.1f} percentage points')
for label, (control, treated) in [('Benefit world', do_b), ('Harm world', do_h)]:
    rd = treated - control
    print(f'{label}: intervention mortality {float(100 * control):.1f}% with comparator vs {float(100 * treated):.1f}% with treatment; difference {float(100 * rd):+.1f} percentage points')
assert do_b[1] - do_b[0] == F(-10, 100)
assert do_h[1] - do_h[0] == F(8, 100)
print('Independent cohorts recording only A and Y have the same sampling law in both worlds, regardless of sample size.')