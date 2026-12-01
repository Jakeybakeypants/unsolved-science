from fractions import Fraction as F


def observables(diagonal, cross):
    # Positive definite diffusion matrix for two mobile monovalent counterions.
    # Two immobile opposite charges ensure neutrality and carry no current.
    assert diagonal > abs(cross)
    # In 3D, displacement covariances are 2*t*D per Cartesian axis.
    # With unit charge, volume, and thermal energy, conductivity is q^T D q.
    return diagonal, 2 * (diagonal + cross)


def main():
    reference = observables(F(1), F(9, 10))
    baseline = observables(F(9, 10), F(0))
    candidate = observables(F(1), F(-9, 10))
    print('Synthetic specification witness, not a run of the pending adapter')
    print('Model      Tracer D   Collective conductivity')
    for label, (tracer, conductivity) in zip(
        ('Reference', 'Baseline', 'Candidate'), (reference, baseline, candidate)
    ):
        print(f'{label:9s}  {str(tracer):>8s}   {conductivity}')
    baseline_error = tuple(abs(x - y) for x, y in zip(baseline, reference))
    candidate_error = tuple(abs(x - y) for x, y in zip(candidate, reference))
    assert candidate_error[0] == 0 < baseline_error[0]
    assert candidate_error[1] > baseline_error[1]
    ratio = reference[1] / candidate[1]
    assert ratio == 19
    print(f'Tracer absolute error: baseline {baseline_error[0]}, candidate {candidate_error[0]}')
    print(f'Conductivity absolute error: baseline {baseline_error[1]}, candidate {candidate_error[1]}')
    print(f'Candidate underestimates conductivity by a factor of {ratio}')


if __name__ == '__main__':
    main()
