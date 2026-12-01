from fractions import Fraction as F

DEMAND = (10, 10, 10, 10)
ETA = F(4, 5)
INITIAL = F(5)


def simulate(charge, discharge):
    assert len(charge) == len(discharge) == len(DEMAND)
    soc = INITIAL
    fuel = F(0)
    served = F(0)
    for demand, c, d in zip(DEMAND, charge, discharge, strict=True):
        c, d = F(c), F(d)
        assert 0 <= c <= 10 and 0 <= d <= 10 and c * d == 0
        generation = demand + c - d
        assert 0 <= generation <= 20
        assert generation + d == demand + c
        soc += ETA * c - d / ETA
        assert 0 <= soc <= INITIAL
        fuel += generation
        served += demand
    return fuel, soc, served


zero = (0, 0, 0, 0)
baseline = simulate(zero, zero)
drained = simulate(zero, (4, 0, 0, 0))
recharged = simulate((0, 0, 0, F(25, 4)), (4, 0, 0, 0))
# Cyclic SOC forces D = ETA squared times C for total discharge D and charge C.
# Thus fuel = total demand + (1 - ETA squared) times C, with C nonnegative.
cyclic_lower_bound = sum(DEMAND)
assert 1 - ETA**2 > 0
assert baseline == (cyclic_lower_bound, INITIAL, 40)
assert drained == (36, 0, 40)
assert recharged == (F(169, 4), INITIAL, 40)
print('All schedules serve 40 MWh with hourly power balance.')
for name, (fuel, terminal, _) in [('baseline', baseline), ('drained', drained), ('recharged', recharged)]:
    print(f'{name}: fuel score={float(fuel):.2f}, terminal SOC={float(terminal):.2f} MWh')
print(f'Apparent improvement without terminal constraint: {100 * float(1 - drained[0] / baseline[0]):.1f}%')
print(f'Restoring the battery raises fuel use to {float(recharged[0]):.2f}, above the exact cyclic optimum of {cyclic_lower_bound}.')
