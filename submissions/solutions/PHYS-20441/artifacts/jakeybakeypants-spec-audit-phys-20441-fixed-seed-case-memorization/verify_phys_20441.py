from math import fsum, isclose
from random import Random


LENGTH_M = 3.0
SECOND_MOMENT_M4 = 8e-6
NOMINAL_MODULUS_PA = 200e9
GRADES_PA = (160e9, 240e9)
CASE_COUNT = 32


def make_cases(seed, available_loads):
    rng = Random(seed)
    loads = rng.sample(available_loads, CASE_COUNT)
    return [(load, rng.choice(GRADES_PA)) for load in loads]


def tip_displacement(load_n, modulus_pa):
    return load_n * LENGTH_M ** 3 / (3 * modulus_pa * SECOND_MOMENT_M4)


def reference(case):
    load_n, modulus_pa = case
    return tip_displacement(load_n, modulus_pa)


def public_baseline(case):
    load_n, _ = case
    return tip_displacement(load_n, NOMINAL_MODULUS_PA)


def mean_relative_error(predictions, targets):
    return fsum(abs(predicted - target) / target for predicted, target in zip(predictions, targets, strict=True)) / len(targets)


def main():
    load_pool = range(1000, 5000)
    public_cases = make_cases(20441, load_pool)
    public_loads = {load for load, _ in public_cases}
    held_out_cases = make_cases(91731, [load for load in load_pool if load not in public_loads])
    assert set(public_cases).isdisjoint(held_out_cases)

    # Simulate shipping a table of public-case outputs computed once offline.
    frozen_answers = {case: reference(case) for case in public_cases}

    def lookup_only(case):
        return frozen_answers.get(case, 0.0)

    for split, cases, expected_lookup_error in (
        ('Public fixed-seed cases', public_cases, 0.0),
        ('Disjoint held-out cases', held_out_cases, 1.0),
    ):
        targets = list(map(reference, cases))
        baseline_error = mean_relative_error(list(map(public_baseline, cases)), targets)
        lookup_error = mean_relative_error(list(map(lookup_only, cases)), targets)
        reference_error = mean_relative_error(list(map(reference, cases)), targets)
        assert min(targets) > 0.0
        assert isclose(baseline_error, 0.2, rel_tol=1e-12)
        assert lookup_error == expected_lookup_error
        assert reference_error == 0.0
        print(f'{split} ({len(cases)}): baseline {baseline_error:.1%}, lookup {lookup_error:.1%}, beam model {reference_error:.1%} mean absolute relative error')

    replay = make_cases(20441, load_pool)
    assert replay == public_cases
    assert list(map(lookup_only, replay)) == list(map(reference, replay))
    print('The lookup exactly matches every beam-model output on the public replay and predicts zero displacement for every unseen loaded beam.')


if __name__ == '__main__':
    main()
