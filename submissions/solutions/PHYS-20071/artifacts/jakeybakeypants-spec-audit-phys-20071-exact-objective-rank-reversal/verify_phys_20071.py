from fractions import Fraction as F


def integral(a, b, *coeffs):
    return sum(c * (b**(k + 1) - a**(k + 1)) / (k + 1)
               for k, c in enumerate(coeffs))


def measure(T, segments):
    assert segments[0][0] == 0 and segments[-1][1] == T
    assert all(a < b for a, b, c, d in segments)
    assert all(left[1] == right[0] for left, right in zip(segments, segments[1:]))
    v = sum(integral(a, b, c, d) for a, b, c, d in segments)
    x = sum(integral(a, b, T*c, T*d-c, -d) for a, b, c, d in segments)
    peak = max(abs(c + d*t) for a, b, c, d in segments for t in (a, b))
    energy = sum(integral(a, b, c*c, 2*c*d, d*d) for a, b, c, d in segments)
    assert (x, v) == (1, 0) and peak <= 1
    return peak, energy


def bang(T, amplitude):
    return [(F(0), T/2, amplitude, F(0)), (T/2, T, -amplitude, F(0))]


T = F(4)
h = T/2
# At zero final velocity, displacement is the integral of (T/2 - t) times u.
weight_l1 = integral(F(0), h, h, -1) + integral(h, T, -h, 1)
weight_l2_sq = integral(F(0), T, h*h, -2*h, 1)
peak_bound = 1/weight_l1
energy_bound = 1/weight_l2_sq

b_peak, b_energy = measure(T, bang(T, peak_bound))
a_peak, a_energy = measure(T, [(F(0), T, h*energy_bound, -energy_bound)])
assert (b_peak, b_energy) == (F(1, 4), F(1, 4))
assert (a_peak, a_energy) == (F(3, 8), F(3, 16))
assert b_peak == peak_bound < a_peak
assert a_energy == energy_bound < b_energy

# Under the unit cap, the displacement bound at any horizon S is S^2/4.
# Horizon 2 saturates that bound; every positive horizon below 2 fails it.
S = F(2)
assert S*S/4 == 1
assert measure(S, bang(S, F(1)))[0] == 1

print('Both four-unit controls reach (x,v)=(1,0) exactly under the same unit cap.')
print(f'Bang-bang: peak={b_peak}, squared L2 norm={b_energy}')
print(f'Affine:    peak={a_peak}, squared L2 norm={a_energy}')
print(f'Exact minima: peak={peak_bound} (bang-bang), squared L2 norm={energy_bound} (affine)')
print(f'Rank reversal: affine peak penalty={a_peak-b_peak}, bang-bang energy penalty={b_energy-a_energy}')
print(f'Exact minimum time under the unit cap: {S}; fixed-horizon optima above take {T}.')
