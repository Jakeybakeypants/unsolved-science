from math import cos, sin, sqrt, tau


def rmse(a, b):
    return sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=True)) / len(a))


# Synthetic gait cycle, not measurements from the cited challenge.
# Integer forces in newtons make equality of total loads exact.
n = 200
body_weight = 800
spacing = 0.05
phase = [tau * i / n for i in range(n)]
total = [round(1600 + 800 * cos(p)) for p in phase]
medial = [round((t + 640 + 240 * sin(p)) / 2) for t, p in zip(total, phase, strict=True)]
lateral = [t - m for t, m in zip(total, medial, strict=True)]
assert min(medial + lateral) > 0
reference = (medial, lateral)


def score(candidate):
    m, l = candidate
    candidate_total = [x + y for x, y in zip(m, l, strict=True)]
    return rmse(candidate_total, total), rmse(m, medial), rmse(l, lateral)


correct = score(reference)
swapped = score((lateral, medial))
assert correct == (0, 0, 0)
assert swapped[0] == 0 and min(swapped[1:]) > 0.8 * body_weight
print('Synthetic gait cycle: 200 samples; all compartment forces positive')
print('RMSE in N (total, medial, lateral)')
print('Correct:', tuple(round(x, 2) for x in correct))
print('Swapped:', tuple(round(x, 2) for x in swapped))
print(f'Swapped RMSE per compartment: {swapped[1] / body_weight:.3f} body weights')
# Axial contact-force moment about the midpoint, for the stated toy geometry.
moment = [spacing / 2 * (m - l) for m, l in zip(medial, lateral, strict=True)]
swapped_moment = [-x for x in moment]
assert all(a * b < 0 for a, b in zip(moment, swapped_moment, strict=True))
print(f'Contact-force moment sign reverses at every sample; RMSE = {rmse(moment, swapped_moment):.2f} N m')
print('An exact total-load screen cannot distinguish these predictions, even with noiseless reference data.')
