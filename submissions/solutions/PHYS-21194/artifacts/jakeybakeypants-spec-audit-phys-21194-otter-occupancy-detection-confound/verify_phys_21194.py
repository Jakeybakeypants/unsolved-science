from fractions import Fraction
from statistics import mean


def detection_forecast(occupancy, detectability):
    return tuple(psi * p for psi, p in zip(occupancy, detectability, strict=True))


def expected_brier(truth, forecast):
    return mean(
        probability * (1 - prediction) ** 2 + (1 - probability) * prediction ** 2
        for probability, prediction in zip(truth, forecast, strict=True)
    )


def main():
    occupancy_a = (Fraction(4, 5), Fraction(2, 5))
    detectability_a = (Fraction(1, 4), Fraction(1, 2))
    occupancy_b = occupancy_a[::-1]
    detectability_b = detectability_a[::-1]
    baseline_occupancy = (Fraction(3, 5),) * 2
    baseline_detectability = (Fraction(1, 2),) * 2

    detection_a = detection_forecast(occupancy_a, detectability_a)
    detection_b = detection_forecast(occupancy_b, detectability_b)
    baseline_detection = detection_forecast(baseline_occupancy, baseline_detectability)
    assert detection_a == detection_b == (Fraction(1, 5),) * 2
    assert occupancy_a[0] > occupancy_a[1] and occupancy_b[0] < occupancy_b[1]

    baseline_score = expected_brier(detection_a, baseline_detection)
    candidate_score = expected_brier(detection_a, detection_b)
    occupancy_scores = tuple(
        expected_brier(occupancy_a, forecast)
        for forecast in (occupancy_a, baseline_occupancy, occupancy_b)
    )
    assert baseline_score == Fraction(17, 100)
    assert candidate_score == Fraction(16, 100)
    assert occupancy_scores == (Fraction(1, 5), Fraction(6, 25), Fraction(9, 25))

    # With closure and conditional independence, a double detection has probability psi * p squared in p only.
    double_a = detection_forecast(detection_a, detectability_a)
    double_b = detection_forecast(detection_b, detectability_b)
    assert double_a == (Fraction(1, 20), Fraction(1, 10))
    assert double_b == double_a[::-1]

    print('One-visit detection probabilities in both worlds:', *(float(p) for p in detection_a))
    print('Occupancy maps A and B:', tuple(map(float, occupancy_a)), tuple(map(float, occupancy_b)))
    print(f'Expected detection Brier, baseline and B: {float(baseline_score):.2f}, {float(candidate_score):.2f}')
    print('Expected occupancy Brier under world A, A / baseline / B:', *(f'{float(score):.2f}' for score in occupancy_scores))
    print('Two-visit double-detection probabilities, A and B:', tuple(map(float, double_a)), tuple(map(float, double_b)))


if __name__ == '__main__':
    main()
