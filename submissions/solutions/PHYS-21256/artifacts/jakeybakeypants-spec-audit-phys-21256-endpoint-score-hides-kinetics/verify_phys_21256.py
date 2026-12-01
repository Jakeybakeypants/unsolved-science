from math import exp, isclose, log


def occupancy(on_rate, off_rate, time):
    total_rate = on_rate + off_rate
    return on_rate / total_rate * (1.0 - exp(-total_rate * time))


def rates_for_endpoint(total_rate, target):
    on_rate = total_rate * target / (1.0 - exp(-total_rate))
    return on_rate, total_rate - on_rate


def main():
    # Illustrative endpoint benchmark for an abstract reversible two-state system.
    # The catalog supplies neither a benchmark implementation nor a numeric baseline.
    target = 0.25
    slow = rates_for_endpoint(log(2.0), target)
    fast = rates_for_endpoint(100.0, target)
    slow_endpoint = occupancy(*slow, 1.0)
    fast_endpoint = occupancy(*fast, 1.0)
    baseline_error = abs(0.30 - target)
    slow_error = abs(slow_endpoint - target)
    fast_error = abs(fast_endpoint - target)
    short_time_gap = abs(occupancy(*fast, 0.1) - occupancy(*slow, 0.1))
    dwell_ratio = fast[1] / slow[1]
    assert min(*slow, *fast) > 0.0
    assert isclose(slow_endpoint, fast_endpoint, rel_tol=0.0, abs_tol=1e-14)
    assert max(slow_error, fast_error) < 1e-14 < baseline_error
    assert short_time_gap > 0.21
    assert dwell_ratio > 200.0
    print(f'Endpoint absolute error: baseline={baseline_error:.6f}, slow={slow_error:.3g}, fast={fast_error:.3g}')
    print(f'Endpoint occupancies at t=1: slow={slow_endpoint:.6f}, fast={fast_endpoint:.6f}')
    print(f'Occupancies at t=0.1: slow={occupancy(*slow, 0.1):.6f}, fast={occupancy(*fast, 0.1):.6f}')
    print(f'Absolute short-time occupancy gap={short_time_gap:.6f}')
    print(f'Mean state-1 dwell time ratio, slow over fast={dwell_ratio:.3f}')


if __name__ == '__main__':
    main()
