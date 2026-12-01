from fractions import Fraction as Q


def coherent_powers(round_trip_phase):
    # Each reciprocal mirror has transmission t and reflection i*a.
    t, a = Q(4, 5), Q(3, 5)
    assert t*t + a*a == 1
    # Divide the transmitted amplitude by the unit one-way phase,
    # and divide the reflected amplitude by i. Both results are real
    # for the two round-trip phases used here.
    denominator = 1 + a*a*round_trip_phase
    transmitted = t*t / denominator
    reflected = a + t*t*a*round_trip_phase / denominator
    return reflected**2, transmitted**2


near = coherent_powers(1)
quarter = coherent_powers(-1)
mirror_r, mirror_t = Q(9, 25), Q(16, 25)
# Sum the powers of all transmitted paths without interference.
incoherent_t = mirror_t**2 / (1 - mirror_r**2)
incoherent = (1 - incoherent_t, incoherent_t)
for label, (r, t) in (
    ('Coherent, gap = one wavelength', near),
    ('Coherent, gap = one quarter wavelength', quarter),
    ('Incoherent, either gap', incoherent),
):
    assert 0 <= r <= 1 and 0 <= t <= 1 and r + t == 1
    print(f'{label}: R={r}, T={t}, R+T={r+t}')

contrast = quarter[1] - near[1]
errors = tuple(abs(incoherent_t - pair[1]) for pair in (near, quarter))
assert (near[1], quarter[1], incoherent_t) == (Q(64, 289), Q(1), Q(8, 17))
assert contrast == Q(225, 289)
assert errors == (Q(72, 289), Q(9, 17))
print(f'Exact coherent transmission contrast: {contrast}')
print(f'Absolute errors of exact incoherent result: {errors[0]}, {errors[1]}')
