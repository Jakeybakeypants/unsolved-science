from fractions import Fraction
from random import Random


def slit_response(apertures, pressure_drop):
    # Steady laminar slot flow with equal-length segments and zero outlet pressure.
    resistances = [Fraction(1, 2) / aperture**3 for aperture in apertures]
    flow = pressure_drop / sum(resistances)
    midpoint_pressure = pressure_drop - flow * resistances[0]
    return flow, midpoint_pressure


def main():
    # Aperture units are 100 micrometers. Common flow prefactors are scaled out.
    rng = Random(21140)
    cases = [
        (apertures, Fraction(rng.randint(1, 100)))
        for apertures in ((1, 2), (2, 1))
        for _ in range(32)
    ]
    shortcut_errors = []
    baseline_errors = []
    reversed_pressure_errors = []
    for apertures, pressure_drop in cases:
        reference_flow, reference_midpoint = slit_response(apertures, pressure_drop)
        # The shortcut always places the narrow half at the inlet.
        shortcut_flow, shortcut_midpoint = slit_response(tuple(sorted(apertures)), pressure_drop)
        mean_aperture = Fraction(sum(apertures), 2)
        baseline_flow = pressure_drop * mean_aperture**3
        shortcut_errors.append(abs(shortcut_flow - reference_flow) / reference_flow)
        baseline_errors.append(abs(baseline_flow - reference_flow) / reference_flow)
        if apertures == (2, 1):
            reversed_pressure_errors.append(abs(shortcut_midpoint - reference_midpoint) / pressure_drop)

    shortcut_score = sum(shortcut_errors) / len(cases)
    baseline_score = sum(baseline_errors) / len(cases)
    assert shortcut_score == 0 < baseline_score == Fraction(115, 128)
    assert set(reversed_pressure_errors) == {Fraction(7, 9)}
    print(f'Fixed-seed cases: {len(cases)}')
    print(f'Mean relative outlet-flow error: shortcut {shortcut_score:.2%}, baseline {baseline_score:.2%}')
    print('Midpoint pressure in units of imposed drop for the 200-to-100 micrometer crack:')
    print('  shortcut 8/9, reference 1/9, absolute error 7/9 (77.78%)')
    print(f'Cases with that midpoint pressure error: {len(reversed_pressure_errors)} of {len(cases)}')


if __name__ == '__main__':
    main()
