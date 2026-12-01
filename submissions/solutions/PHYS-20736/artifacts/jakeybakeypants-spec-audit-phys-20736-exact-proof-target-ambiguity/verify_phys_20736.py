from fractions import Fraction as F


def main():
    # One-step model of normalized altitude tracking error.
    # Initial error is zero; terminal error is control plus disturbance.
    authority = F(1)
    disturbance = F(1, 2)
    limit = F(1, 4)
    endpoints = (-disturbance, disturbance)

    # If the current disturbance is available before control, u(w) = -w
    # is admissible on the entire interval and cancels it identically.
    assert disturbance <= authority
    observed_peak = max(abs(-w + w) for w in endpoints)
    assert observed_peak == 0

    # If control is chosen first, every u must cover both endpoints.
    # The two endpoint errors are 2*disturbance apart, so the triangle
    # inequality forces a peak of at least half that separation.
    separation = endpoints[1] - endpoints[0]
    causal_lower_bound = separation / 2
    assert separation > 2 * limit
    # Zero control attains the lower bound on the entire interval.
    u = F(0)
    assert abs(u) <= authority
    causal_peak = max(abs(u + w) for w in endpoints)
    assert causal_peak == causal_lower_bound
    assert observed_peak <= limit < causal_peak

    print(f'Terminal error limit: {limit}')
    print(f'Disturbance observed before control: optimal worst-case error {observed_peak}; PASS')
    print(f'Control fixed before disturbance: optimal worst-case error {causal_peak}; FAIL')
    print(f'Endpoint separation: {separation}; maximum separation allowed by the bound: {2 * limit}')
    print('These are exact optima for the same plant and bounds under different information patterns, not results from a deployed verifier.')


if __name__ == '__main__':
    main()
