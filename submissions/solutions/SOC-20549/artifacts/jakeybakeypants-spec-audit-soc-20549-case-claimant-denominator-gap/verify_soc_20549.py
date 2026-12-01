from fractions import Fraction


def tally(docket):
    # Each row is a final case: claimant count and whether all obtained relief.
    # Claimants are distinct across cases, and no case has a mixed outcome.
    cases = len(docket)
    wins = sum(granted for _, granted in docket)
    claimants = sum(size for size, _ in docket)
    recipients = sum(size for size, granted in docket if granted)
    return (wins, cases, claimants), Fraction(wins, cases), Fraction(recipients, claimants)


majority = [(91, True)] + [(1, False)] * 9
minority = [(1, True)] + [(11, False)] * 9
shared_a, case_a, person_a = tally(majority)
shared_b, case_b, person_b = tally(minority)
half = Fraction(1, 2)
assert shared_a == shared_b == (1, 10, 100)
assert case_a == case_b == Fraction(1, 10)
assert person_a == Fraction(91, 100)
assert person_b == Fraction(1, 100)
assert case_a < half < person_a
assert person_b < half < person_a

wins, cases, people = shared_a
lower = Fraction(wins, people)
upper = Fraction(people - (cases - wins), people)
assert (person_b, person_a) == (lower, upper)
print('Synthetic dockets only; no historical outcomes asserted.')
print(f'Both dockets: {wins} of {cases} cases granted relief; {people} distinct claimants.')
print(f'Docket A: {float(case_a):.0%} of cases versus {float(person_a):.0%} of claimants obtained relief.')
print(f'Docket B: {float(case_b):.0%} of cases versus {float(person_b):.0%} of claimants obtained relief.')
print(f'Sharp claimant-rate bounds from the shared counts: {float(lower):.0%} to {float(upper):.0%}.')
print('On docket A, switching denominators reverses the majority conclusion without changing any record.')
