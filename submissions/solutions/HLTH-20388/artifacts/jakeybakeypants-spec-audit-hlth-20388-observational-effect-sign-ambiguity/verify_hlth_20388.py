from fractions import Fraction as F


def evaluate(strata):
    # Each row gives stratum weight, exposure probability, and risks under no exposure and exposure.
    joint = {(e, y): F(0) for e in (0, 1) for y in (0, 1)}
    intervention = [F(0), F(0)]
    assert sum(row[0] for row in strata) == 1
    for weight, exposure, risk0, risk1 in strata:
        assert all(0 < q < 1 for q in (weight, exposure, risk0, risk1))
        for e, probability, risk in ((0, 1 - exposure, risk0), (1, exposure, risk1)):
            joint[e, 1] += weight * probability * risk
            joint[e, 0] += weight * probability * (1 - risk)
            intervention[e] += weight * risk
    assert sum(joint.values()) == 1
    return joint, intervention


def main():
    unconfounded = [(F(1, 2), F(1, 2), F(4, 1000), F(9, 1000))] * 2
    confounded = [
        (F(1, 2), F(1, 5), F(2, 1000), F(1, 1000)),
        (F(1, 2), F(4, 5), F(12, 1000), F(11, 1000)),
    ]
    joint_a, do_a = evaluate(unconfounded)
    joint_b, do_b = evaluate(confounded)
    assert joint_a == joint_b
    observed = [joint_a[e, 1] / (joint_a[e, 0] + joint_a[e, 1]) for e in (0, 1)]
    observed_rd = observed[1] - observed[0]
    rd_a = do_a[1] - do_a[0]
    rd_b = do_b[1] - do_b[0]
    assert observed_rd == rd_a == F(5, 1000)
    assert rd_b == F(-1, 1000)
    print('Exact common observed law P(exposure, cancer):')
    for pair, probability in joint_a.items():
        print(f'  {pair}: {probability}')
    print(f'Observed cancer risks per 1000: {observed[0] * 1000} unexposed, {observed[1] * 1000} exposed')
    print(f'Observed risk difference per 1000: {float(1000 * observed_rd):+.0f}')
    print(f'Causal risk difference per 1000, unconfounded: {float(1000 * rd_a):+.0f}')
    print(f'Causal risk difference per 1000, confounded: {float(1000 * rd_b):+.0f}')
    print('Any independent cohort measuring only exposure and cancer has identical likelihood under both models, at every sample size.')


if __name__ == '__main__':
    main()
