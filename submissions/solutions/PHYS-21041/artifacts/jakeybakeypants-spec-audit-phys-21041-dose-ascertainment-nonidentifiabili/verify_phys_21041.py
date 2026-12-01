from fractions import Fraction as F


def observed_risk(true_risk, sensitivity):
    # A diagnosis requires both a true case and detection during follow-up.
    return tuple(r * s for r, s in zip(true_risk, sensitivity))


def brier(observed, predicted):
    return sum(p * (1 - q)**2 + (1 - p) * q**2
               for p, q in zip(observed, predicted)) / len(observed)


def main():
    # Two equally weighted dose groups, no confounding, no false positives.
    risk_a = (F(1, 1000), F(4, 1000))
    risk_b = (F(4, 1000), F(4, 1000))
    observed_a = observed_risk(risk_a, (F(1), F(1)))
    observed_b = observed_risk(risk_b, (F(1, 4), F(1)))
    assert observed_a == observed_b

    pooled = sum(observed_a) / 2
    baseline = (pooled, pooled)
    predictor = observed_a
    scores_a = (brier(observed_a, baseline), brier(observed_a, predictor))
    scores_b = (brier(observed_b, baseline), brier(observed_b, predictor))
    assert scores_a == scores_b
    gain = scores_a[0] - scores_a[1]
    assert gain == F(9, 4000000)

    rd_a = risk_a[1] - risk_a[0]
    rd_b = risk_b[1] - risk_b[0]
    assert rd_a == F(3, 1000) and rd_b == 0
    print('Per 100,000 people in each dose group:')
    for label, observed, rd in [('A', observed_a, rd_a), ('B', observed_b, rd_b)]:
        counts = tuple(int(100000 * p) for p in observed)
        print(f'World {label}: expected diagnoses low and high = {counts}; true excess cases = {100000 * rd}')
    print(f'Expected Brier in both worlds: baseline={float(scores_a[0]):.8f}, predictor={float(scores_a[1]):.8f}, improvement={float(gain):.8f}')
    print('The joint dose-diagnosis law is identical, but the true disease risk difference is not.')


if __name__ == '__main__':
    main()
