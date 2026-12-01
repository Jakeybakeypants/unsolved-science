from fractions import Fraction

N = 100
WINDOWS = 2
THRESHOLD = Fraction(3, 4)


def measure(windows):
    counts = [0] * N
    for attendees in windows:
        for patient in attendees:
            counts[patient] += 1
    totals = tuple(map(len, windows))
    aggregate = (N, (N,) * WINDOWS, totals)
    visit_rate = Fraction(sum(totals), N * WINDOWS)
    patient_rate = Fraction(sum(count > 0 for count in counts), N)
    return aggregate, visit_rate, patient_rate


first_half = set(range(50))
second_half = set(range(50, 100))
repeat = measure((first_half, first_half))
rotate = measure((first_half, second_half))
assert repeat[:2] == rotate[:2]
assert repeat[1] == Fraction(1, 2)
assert repeat[2] == Fraction(1, 2)
assert rotate[2] == 1
assert repeat[2] < THRESHOLD <= rotate[2]

for name, (aggregate, visit_rate, patient_rate) in [('Repeat attendees', repeat), ('Rotating attendees', rotate)]:
    print(f'{name}: cohort, scheduled, completed = {aggregate}')
    print(f'  Visit completion: {visit_rate:.1%}; patients with any follow-up: {patient_rate:.1%}')
    print(f'  Meets illustrative {THRESHOLD:.0%} patient coverage threshold: {patient_rate >= THRESHOLD}')
print(f'Identical aggregate evidence; patient coverage differs by {(rotate[2] - repeat[2]) * 100} percentage points.')
