from math import exp


def observe(t, testosterone_share, testosterone_route_on=True):
    # Normalized unit step input, zero initial pools, unit loss rates.
    # Each route has one intermediate pool feeding the shared DHT pool.
    response = 1.0 - (1.0 + t) * exp(-t)
    via_testosterone = testosterone_share * response if testosterone_route_on else 0.0
    via_alternative = (1.0 - testosterone_share) * response
    return via_testosterone + via_alternative


def main():
    a, b = 0.95, 0.05
    times = [i / 100 for i in range(1001)]
    discrepancy = max(abs(observe(t, a) - observe(t, b)) for t in times)
    t = 4.0
    baseline = observe(t, a)
    blocked_a = observe(t, a, False)
    blocked_b = observe(t, b, False)
    loss_a = 1.0 - blocked_a / baseline
    loss_b = 1.0 - blocked_b / baseline
    print(f'Max unperturbed DHT difference across {len(times)} times: {discrepancy:.3e}')
    print(f'Testosterone-route shares: {a:.0%} versus {b:.0%}')
    print(f'DHT at t={t:g}: baseline={baseline:.9f}, route off={blocked_a:.9f} versus {blocked_b:.9f}')
    print(f'Predicted DHT loss after route shutdown: {loss_a:.0%} versus {loss_b:.0%}')
    print('The entire unperturbed curve is independent of route share: its two branch weights sum to one.')
    assert discrepancy < 1e-14
    assert abs(loss_a - 0.95) < 1e-14 and abs(loss_b - 0.05) < 1e-14


if __name__ == '__main__':
    main()
