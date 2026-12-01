from math import lgamma, log, log1p


def log_pmf(k, n, q):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1) + k * log(q) + (n - k) * log1p(-q)


def expected_log_gain(n, truth, candidate, baseline):
    return n * (truth * log(candidate / baseline) + (1 - truth) * log((1 - candidate) / (1 - baseline)))


def main():
    n = 1000
    departure_a, survival_a = 0.50, 0.75
    departure_b, survival_b = 0.75, 0.50
    q_a = departure_a * survival_a
    q_b = departure_b * survival_b
    baseline = 0.50
    max_gap = max(abs(log_pmf(k, n, q_a) - log_pmf(k, n, q_b)) for k in range(n + 1))
    gain_a = expected_log_gain(n, q_a, q_a, baseline)
    gain_b = expected_log_gain(n, q_a, q_b, baseline)
    departure_gap = n * abs(departure_a - departure_b)
    assert q_a == q_b == 0.375 and max_gap == 0.0
    assert gain_a == gain_b and gain_b > 30.0
    assert departure_gap == 250.0
    print('Illustrative arrival-only benchmark, not the pending repository verifier')
    print(f'Arrival probability in both models: {q_a:.3f}')
    print(f'Maximum log-likelihood gap across all {n + 1} possible counts: {max_gap:.1f}')
    print(f'Expected log-score gain over baseline in nats: A={gain_a:.3f}, B={gain_b:.3f}')
    print(f'Expected departures: A={n * departure_a:.0f}, B={n * departure_b:.0f}; gap={departure_gap:.0f}')
    print(f'Worst-case absolute departure-rate error for any common point estimate: at least {abs(departure_a - departure_b) / 2:.3f}')


if __name__ == '__main__':
    main()
