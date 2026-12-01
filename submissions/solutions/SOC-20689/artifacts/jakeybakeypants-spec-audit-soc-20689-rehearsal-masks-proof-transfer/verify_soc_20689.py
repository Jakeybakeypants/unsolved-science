from fractions import Fraction
from itertools import product

PAIRS = 12
LEARNERS = 10
SIGNS = (-1, 1)


def scores(count, rotation):
    return tuple(int((i + rotation) % LEARNERS < count) for i in range(LEARNERS))


def records(assignment, world, include_transfer=False):
    result = []
    for pair, treated_class in enumerate(assignment):
        shift = pair % 2
        for classroom in (0, 1):
            treated = int(classroom == treated_class)
            rotation = pair + 3 * classroom
            baseline = scores(3 + shift, rotation)
            rehearsed = scores(3 + shift + 5 * treated, rotation)
            row = (pair, classroom, treated, baseline, rehearsed)
            if include_transfer:
                transfer = scores(5 + shift + world * 3 * treated, rotation)
                row += (transfer,)
            result.append(row)
    return tuple(result)


def paired_differences(rows, endpoint):
    totals = [0] * PAIRS
    for row in rows:
        pair, classroom, treated = row[:3]
        totals[pair] += (2 * treated - 1) * sum(row[endpoint])
    return tuple(totals)


def sharp_null_p(differences):
    observed = abs(sum(differences))
    hits = sum(abs(sum(s * d for s, d in zip(signs, differences))) >= observed
               for signs in product(SIGNS, repeat=PAIRS))
    return Fraction(hits, 2 ** PAIRS)


def effect(differences):
    return Fraction(sum(differences), PAIRS * LEARNERS)


assignments_checked = 0
for assignment in product((0, 1), repeat=PAIRS):
    assert records(assignment, 1) == records(assignment, -1)
    assignments_checked += 1

assignment = tuple(i % 2 for i in range(PAIRS))
positive = records(assignment, 1, include_transfer=True)
negative = records(assignment, -1, include_transfer=True)
rehearsed = paired_differences(positive, 4)
transfer_positive = paired_differences(positive, 5)
transfer_negative = paired_differences(negative, 5)
assert effect(rehearsed) == Fraction(1, 2)
assert sharp_null_p(rehearsed) == Fraction(1, 2048)
assert effect(transfer_positive) == Fraction(3, 10)
assert effect(transfer_negative) == Fraction(-3, 10)
print(f'Identical baseline and rehearsed-proof records in both worlds for all {assignments_checked} assignments')
print(f'Rehearsed-proof effect in both worlds: {100 * float(effect(rehearsed)):+.0f} percentage points')
print(f'Exact two-sided classroom-pair randomization p-value on rehearsed proofs: {float(sharp_null_p(rehearsed)):.9f}')
print(f'Unseen-proof effects: {100 * float(effect(transfer_positive)):+.0f} and {100 * float(effect(transfer_negative)):+.0f} percentage points')
print('The sign of transfer is not identified by the rehearsed-proof records, even under random assignment.')
