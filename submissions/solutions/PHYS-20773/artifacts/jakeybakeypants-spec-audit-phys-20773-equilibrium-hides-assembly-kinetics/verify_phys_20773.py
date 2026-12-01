from fractions import Fraction
from math import exp, isclose, log


def dimer_at_time(t, rate):
    q = exp(-3 * rate * t)
    return (1 - q) / (4 - q)


def main():
    # Dimensionless reversible association: A + A <-> D.
    # dD/dt = rate * (A**2 - D), with A + 2*D conserved.
    rates = (Fraction(1, 1000), Fraction(1000))
    equilibrium_pairs = []
    for rate in rates:
        curve = []
        for monomer in (Fraction(1, 10), Fraction(1, 2), Fraction(1), Fraction(2)):
            dimer = monomer**2
            total = monomer + 2 * dimer
            assert rate * (monomer**2 - dimer) == 0
            curve.append((total, 2 * dimer / total))
        equilibrium_pairs.append(curve)
    assert equilibrium_pairs[0] == equilibrium_pairs[1]
    for total, fraction in equilibrium_pairs[0]:
        print(f'total={total}: equilibrium bound fraction={fraction} for both models')
    max_gap = max(abs(a[1] - b[1]) for a, b in zip(*equilibrium_pairs))
    print(f'Maximum equilibrium bound-fraction gap: {max_gap} (exact)')

    # For total=1 and initially pure monomer, D tends to 1/4.
    # The exact trajectory reaches D=1/8 at log(7/4)/(3*rate).
    half_times = [log(7 / 4) / (3 * float(rate)) for rate in rates]
    for rate, half_time in zip(rates, half_times):
        assert isclose(dimer_at_time(half_time, float(rate)), 1 / 8, rel_tol=1e-12)
        print(f'rate={rate}: half-equilibration time={half_time:.9g}; D at time 1={dimer_at_time(1, float(rate)):.9g}')
    ratio = half_times[0] / half_times[1]
    assert isclose(ratio, 1_000_000, rel_tol=1e-12)
    print(f'Half-equilibration time ratio: {ratio:.0f}x')


if __name__ == '__main__':
    main()
