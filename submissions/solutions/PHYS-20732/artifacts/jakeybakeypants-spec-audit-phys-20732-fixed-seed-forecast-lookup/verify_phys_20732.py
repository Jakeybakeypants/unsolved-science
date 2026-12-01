from random import Random
from statistics import mean


def darcy_flux(case_id, permeability, pressure_drop):
    return permeability * pressure_drop


def homogeneous_baseline(case_id, permeability, pressure_drop):
    return 4.5 * pressure_drop


def mse(cases, predictor):
    return mean((predictor(*case) - darcy_flux(*case)) ** 2 for case in cases)


def main():
    # Dimensionless Darcy flow with unit area, viscosity, and length.
    inputs = [(k, dp) for k in range(1, 9) for dp in range(1, 5)]
    Random(20732).shuffle(inputs)
    public = [(i, k, dp) for i, (k, dp) in enumerate(inputs)]

    # Build the submitted table offline from the known public fixture.
    answers = tuple(darcy_flux(*case) for case in public)

    def lookup(case_id, permeability, pressure_drop):
        return answers[case_id]

    # Change permeability per case while preserving pressure drops and
    # the full multiset of physical inputs across the fixture.
    paired = [(i, 9 - k, dp) for i, k, dp in public]
    assert sorted(case[1:] for case in public) == sorted(case[1:] for case in paired)
    print('Fixture                     baseline MSE    lookup MSE    Darcy MSE')
    results = []
    for name, cases in [('Public fixed seed', public), ('Paired input change', paired)]:
        scores = tuple(mse(cases, f) for f in (homogeneous_baseline, lookup, darcy_flux))
        results.append(scores)
        print(f'{name:26s} {scores[0]:12.3f} {scores[1]:13.3f} {scores[2]:12.3f}')
    assert results == [(39.375, 0, 0), (39.375, 157.5, 0)]
    violations = sum(lookup(*case) != darcy_flux(*case) for case in paired)
    assert violations == len(paired) == 32
    print(f'Lookup violates the Darcy flux equation on {violations}/{len(paired)} paired cases.')
    print('The lookup beats the public baseline but has four times its MSE after the input change.')


if __name__ == '__main__':
    main()
