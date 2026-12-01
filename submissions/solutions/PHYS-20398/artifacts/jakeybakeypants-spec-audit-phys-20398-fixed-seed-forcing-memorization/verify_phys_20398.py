from math import expm1, sqrt
from random import Random

# Demonstrate an allowed benchmark design, not an existing adapter run.
# One-box energy balance: C*dT/dt = F - feedback*T, T(0) = 0.
CAPACITY = 8.0
FEEDBACK = 1.2
YEARS = 10


def reference(forcing_code):
    forcing = forcing_code / 1000.0
    return -forcing * expm1(-FEEDBACK * YEARS / CAPACITY) / FEEDBACK


def baseline(forcing_code):
    forcing = forcing_code / 1000.0
    temperature = 0.0
    for _ in range(YEARS):
        temperature += (forcing - FEEDBACK * temperature) / CAPACITY
    return temperature


def rmse(predict, cases):
    return sqrt(sum((predict(case) - reference(case)) ** 2 for case in cases) / len(cases))


population = range(1000, 4000)
public_cases = Random(20398).sample(population, 64)
public_set = set(public_cases)
audit_cases = Random(20399).sample([case for case in population if case not in public_set], 64)

# The candidate's inference only consults a frozen table of public answers.
frozen_answers = {case: reference(case) for case in public_cases}


def lookup(case):
    return frozen_answers.get(case, 0.0)


print('Illustrative fixed-seed benchmark: year-10 warming RMSE in K (lower is better)')
print(f'Public suite:   baseline={rmse(baseline, public_cases):.6f}; lookup={rmse(lookup, public_cases):.6f}')
print(f'Disjoint suite: baseline={rmse(baseline, audit_cases):.6f}; lookup={rmse(lookup, audit_cases):.6f}')
print(f'Disjoint-suite error inflation: {rmse(lookup, audit_cases) / rmse(baseline, audit_cases):.2f}x')
print(f'Unseen positive forcings assigned zero warming: {sum(lookup(case) == 0.0 and reference(case) > 0.0 for case in audit_cases)}/{len(audit_cases)}')
assert not public_set.intersection(audit_cases)
assert rmse(lookup, public_cases) == 0.0 < rmse(baseline, public_cases)
assert rmse(lookup, audit_cases) > 20.0 * rmse(baseline, audit_cases)
assert all(lookup(case) == 0.0 < reference(case) for case in audit_cases)
