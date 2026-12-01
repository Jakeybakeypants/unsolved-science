from fractions import Fraction
from itertools import product


# Full-face electrodes drive current parallel to planar walls.
# Lengths are in nm and conductivities are in S/m.
WIDTH = 1000
CORE = 2
SHOULDERS = 20
BULK = 1
CORE_CHANNEL = (101, 1)
SHOULDER_CHANNEL = (1, 11)


def cross_section(count, profile):
    core_sigma, shoulder_sigma = profile
    assert count * (CORE + SHOULDERS) <= WIDTH
    bulk = (WIDTH - count * (CORE + SHOULDERS)) * BULK
    core = count * CORE * core_sigma
    shoulders = count * SHOULDERS * shoulder_sigma
    return bulk + core + shoulders, core


def terminal_current(count, profile, length, thickness, bias_mv):
    integrated_sigma, _ = cross_section(count, profile)
    conductance = Fraction(integrated_sigma * thickness, length * 10**9)
    return conductance * Fraction(bias_mv, 1000)


cases = list(product((0, 1, 4, 8), (1000, 2000, 4000),
                     (50, 100, 200), (-100, -10, 10, 100)))
max_gap = max(abs(terminal_current(n, CORE_CHANNEL, l, t, v)
                  - terminal_current(n, SHOULDER_CHANNEL, l, t, v))
              for n, l, t, v in cases)
assert max_gap == 0
print(f'Exactly identical terminal currents in {len(cases)} cases; max gap = {max_gap} A')

baseline = terminal_current(0, CORE_CHANNEL, 2000, 100, 100)
observed = terminal_current(1, CORE_CHANNEL, 2000, 100, 100)
assert observed / baseline == Fraction(6, 5)
print(f'One wall raises current from {float(baseline * 10**9):g} to {float(observed * 10**9):g} nA in both models')

bulk_integral, _ = cross_section(0, CORE_CHANNEL)
fractions = []
for label, profile in (('core channel', CORE_CHANNEL), ('shoulder channels', SHOULDER_CHANNEL)):
    total, core = cross_section(1, profile)
    fraction = Fraction(core - CORE * BULK, total - bulk_integral)
    fractions.append(fraction)
    print(f'{label}: {float(100 * fraction):g}% of excess current lies in the structural core')
assert fractions == [1, 0]
