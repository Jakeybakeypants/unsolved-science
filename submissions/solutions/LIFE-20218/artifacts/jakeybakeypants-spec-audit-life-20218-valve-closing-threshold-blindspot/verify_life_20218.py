from fractions import Fraction


def step(pressure, is_open, closing_pressure):
    if is_open and pressure <= closing_pressure:
        is_open = False
    elif not is_open and pressure >= 12:
        is_open = True
    flow = Fraction(pressure - 6, 10) if is_open else Fraction(0)
    return is_open, flow


def ascending_sweep(closing_pressure):
    is_open = False
    observations = []
    for pressure in range(21):
        is_open, flow = step(pressure, is_open, closing_pressure)
        observations.append((pressure, is_open, flow))
    return observations


def cyclic_mean(closing_pressure):
    is_open = False
    volume = Fraction(0)
    for cycle in range(60):
        for pressure, seconds in ((14, Fraction(1, 4)), (8, Fraction(3, 4))):
            is_open, flow = step(pressure, is_open, closing_pressure)
            volume += flow * seconds / 60
    return volume / Fraction(60, 60)


sweep_a = ascending_sweep(10)
sweep_b = ascending_sweep(6)
assert sweep_a == sweep_b
opening_pressure = next(pressure for pressure, is_open, flow in sweep_a if is_open)
assert opening_pressure == 12
mean_a = cyclic_mean(10)
mean_b = cyclic_mean(6)
assert (mean_a, mean_b) == (Fraction(1, 5), Fraction(7, 20))
illustrative_limit = Fraction(3, 10)
assert mean_a < illustrative_limit < mean_b
print(f'All {len(sweep_a)} ascending pressure-flow observations match exactly.')
print(f'Both first open at {opening_pressure} mmHg and share the same open-state flow law.')
print(f'Cyclic mean flow: {float(mean_a):.2f} vs {float(mean_b):.2f} mL/min, a {float(100 * (mean_b / mean_a - 1)):.0f}% increase.')
print(f'Opposite verdicts for an illustrative {float(illustrative_limit):.2f} mL/min upper limit; this is not a clinical cutoff.')