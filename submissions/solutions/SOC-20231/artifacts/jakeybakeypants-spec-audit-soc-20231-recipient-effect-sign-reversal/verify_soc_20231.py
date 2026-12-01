from collections import Counter
from fractions import Fraction


def summarize(rates):
    observed = Counter()
    intervention_successes = [0, 0]
    for group, (rate0, rate1) in enumerate(rates):
        for rank in range(100):
            outcomes = (int(rank < rate0), int(rank < rate1))
            observed[group, outcomes[group]] += 1
            for policy in (0, 1):
                intervention_successes[policy] += outcomes[policy]
    risks = tuple(Fraction(count, 200) for count in intervention_successes)
    return observed, risks, risks[1] - risks[0]


# In the source trial, assignment is independent of both potential outcomes.
source, _, source_effect = summarize(((50, 80), (50, 80)))
# In the recipient, group is historical adoption status. A policy intervention
# changes the policy received, not the historical group or its composition.
beneficial, benefit_risks, benefit = summarize(((50, 80), (50, 80)))
harmful, harm_risks, harm = summarize(((50, 10), (90, 80)))
assert source == beneficial == harmful
assert source_effect == benefit == Fraction(3, 10)
assert harm == -Fraction(1, 4)
assert all(harmful[a, y] > 0 for a in (0, 1) for y in (0, 1))

p11 = Fraction(beneficial[1, 1], 200)
p01 = Fraction(beneficial[0, 1], 200)
p0 = Fraction(sum(beneficial[0, y] for y in (0, 1)), 200)
p1 = 1 - p0
lower, upper = p11 - p01 - p1, p11 - p01 + p0
assert lower == -Fraction(35, 100) and upper == Fraction(65, 100)

print('Shared observed counts, rows policy 0 and 1, columns failure and success:')
print([[source[a, y] for y in (0, 1)] for a in (0, 1)])
print('Recipient observable total variation distance: 0')
print(f'Source randomized effect: {100 * float(source_effect):+.1f} percentage points')
for label, risks, effect in [('Beneficial', benefit_risks, benefit), ('Harmful', harm_risks, harm)]:
    print(f'{label} recipient: intervention risks {float(risks[0]):.2f} without and {float(risks[1]):.2f} with adoption; effect {100 * float(effect):+.1f} percentage points')
print(f'Recipient effect gap: {100 * float(benefit - harm):.1f} percentage points')
print(f'Sharp recipient effect bounds from the observed recipient table and consistency alone: [{float(lower):+.2f}, {float(upper):+.2f}]')
