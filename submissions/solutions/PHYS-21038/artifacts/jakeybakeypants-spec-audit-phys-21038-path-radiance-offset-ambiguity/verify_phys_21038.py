from fractions import Fraction as F


def forward(path_radiance, air_transmission, water_transmission, bottom):
    water_signal = tuple(
        tuple(q * reflectance for reflectance in spectrum)
        for q, spectrum in zip(water_transmission, bottom, strict=True)
    )
    airborne_signal = tuple(
        tuple(p + air_transmission * w for p, w in zip(path_radiance, spectrum, strict=True))
        for spectrum in water_signal
    )
    return airborne_signal, water_signal


def max_gap(first, second):
    return max(
        abs(x - y)
        for a, b in zip(first, second, strict=True)
        for x, y in zip(a, b, strict=True)
    )


air_transmission = F(4, 5)
water_transmission = (F(1, 2), F(1, 4), F(1, 8))
path_a = (F(1, 20), F(3, 50), F(7, 100))
path_offset = F(1, 50)
path_b = tuple(p + path_offset for p in path_a)
bottom_a = ((F(2, 5), F(1, 2), F(3, 5)),) * len(water_transmission)
bottom_b = tuple(
    tuple(reflectance - path_offset / (air_transmission * q) for reflectance in spectrum)
    for q, spectrum in zip(water_transmission, bottom_a, strict=True)
)

assert all(0 < x < 1 for x in (air_transmission, *water_transmission, *path_a, *path_b))
assert all(0 < x < 1 for bottom in (bottom_a, bottom_b) for spectrum in bottom for x in spectrum)
air_a, water_a = forward(path_a, air_transmission, water_transmission, bottom_a)
air_b, water_b = forward(path_b, air_transmission, water_transmission, bottom_b)
air_gap = max_gap(air_a, air_b)
water_gap = max_gap(water_a, water_b)
bottom_gap = max_gap(bottom_a, bottom_b)
assert air_gap == 0
assert water_gap == F(1, 40)
assert bottom_gap == F(1, 5)

print('Three pixels at distinct depths, three spectral bands, exact rational arithmetic')
print(f'Maximum airborne signal difference: {air_gap}')
print(f'Maximum corrected water-leaving signal difference: {water_gap}')
print(f'Maximum bottom reflectance difference: {bottom_gap}')
print(f'Worst-case corrected signal error for any common estimate is at least {water_gap / 2}')
