from fractions import Fraction as Q


def main():
    # Illustrative astrophysics task, not an implementation of the pending adapter.
    # These are phase-indexed velocity observations, with no period or inclination data.
    phase_cosines = (Q(1), Q(3, 5), Q(0), Q(-3, 5), Q(-1))
    observed = (Q(1), Q(3, 5), Q(0), Q(-3, 5), Q(-1))
    assertions = set()
    masses = []
    for speed in (Q(1), Q(2), Q(100)):
        # Newtonian circular orbit in units with G = r = 1.
        mass = speed ** 2
        sin_i = Q(1) / speed
        assert 0 < sin_i <= 1
        predicted = tuple(speed * sin_i * c for c in phase_cosines)
        residual = sum((p - y) ** 2 for p, y in zip(predicted, observed))
        assert residual == 0
        claim = mass <= 1
        assertions.add(claim)
        masses.append(mass)
        print(f'M={mass}, sin(i)={sin_i}, exact squared residual={residual}, M <= 1: {claim}')
    assert assertions == {True, False}
    ratio = max(masses) / min(masses)
    assert ratio == 10000
    print(f'Same forward law and all {len(observed)} observations, opposite mass-threshold conclusions, mass ratio={ratio}.')
    print('Exact fit certifies model consistency, not the mass of the observed system.')


if __name__ == '__main__':
    main()
