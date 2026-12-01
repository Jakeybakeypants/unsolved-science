from fractions import Fraction


def accuracy(predictions, labels):
    return Fraction(sum(p == y for p, y in zip(predictions, labels, strict=True)), len(labels))


def main():
    # Synthetic binary stratum, follow-up impairment, and adjudicated cause.
    # Cause 1 denotes tumor-associated plexopathy in this toy cohort.
    cases = []
    for stratum in (0, 1):
        for impairment in (0, 1):
            impairment_weight = 9 if impairment == stratum else 1
            for cause in (0, 1):
                cause_weight = 9 if cause == stratum else 1
                cases.extend([(stratum, impairment, cause)] * (impairment_weight * cause_weight))

    recorded = [(stratum, impairment) for stratum, impairment, _ in cases]
    world_b = [(stratum, impairment, 1 - cause) for stratum, impairment, cause in cases]
    assert recorded == [(stratum, impairment) for stratum, impairment, _ in world_b]
    predictor = [stratum for stratum, _ in recorded]
    baseline = [0] * len(cases)
    impairment_labels = [impairment for _, impairment in recorded]
    cause_a = [cause for _, _, cause in cases]
    cause_b = [cause for _, _, cause in world_b]

    proxy_score = accuracy(predictor, impairment_labels)
    baseline_score = accuracy(baseline, impairment_labels)
    score_a = accuracy(predictor, cause_a)
    score_b = accuracy(predictor, cause_b)
    assert len(recorded) == 200
    assert (proxy_score, baseline_score) == (Fraction(9, 10), Fraction(1, 2))
    assert (score_a, score_b) == (Fraction(9, 10), Fraction(1, 10))
    assert all(a + b == 1 for a, b in zip(cause_a, cause_b, strict=True))
    assert accuracy(baseline, cause_a) == accuracy(baseline, cause_b) == Fraction(1, 2)

    print(f'Synthetic cases: {len(cases)}')
    print(f'Impairment accuracy: {float(proxy_score):.1%} versus {float(baseline_score):.1%} baseline in both worlds')
    print(f'Impairment improvement: {100 * float(proxy_score - baseline_score):.0f} percentage points')
    print(f'Cause accuracy: {float(score_a):.1%} in world A and {float(score_b):.1%} in world B')
    print('The recorded rows match exactly. Opposite cause labels imply a worst-world ceiling of 50% for any shared binary prediction vector.')


if __name__ == '__main__':
    main()
