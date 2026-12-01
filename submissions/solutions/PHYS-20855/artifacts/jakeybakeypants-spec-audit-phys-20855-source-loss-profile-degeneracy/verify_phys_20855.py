from fractions import Fraction as F

# Two equal-area layers with unit exchange rate, in normalized units.
# Inventories are ordered lower, upper. This is a counterexample, not a Venus fit.
n = (F(2), F(1))
transport = (n[1] - n[0], n[0] - n[1])
assert sum(transport) == 0 and transport != (0, 0)


def stationary_case(label, source, loss_rate):
    sink = tuple(k * x for k, x in zip(loss_rate, n))
    residual = tuple(p + t - d for p, t, d in zip(source, transport, sink))
    assert all(x > 0 for x in source + loss_rate + sink)
    assert residual == (0, 0)
    assert sum(source) == sum(sink)
    share = source[0] / sum(source)
    print(f'{label}: profile={tuple(map(str, n))}, column={sum(n)}, loss_rates={tuple(map(str, loss_rate))}, total_source={sum(source)}, total_sink={sum(sink)}, residual={tuple(map(str, residual))}, lower_source_share={share}')
    return (n, sum(n), sum(source), sum(sink), transport), share


obs_a, share_a = stationary_case('Lower-layer dominant', (F(18), F(2)), (F(17, 2), F(3)))
obs_b, share_b = stationary_case('Upper-layer dominant', (F(2), F(18)), (F(1, 2), F(19)))
assert obs_a == obs_b
assert share_a == F(9, 10) and share_b == F(1, 10)
print(f'Exact lower-layer source-share gap: {100 * (share_a - share_b)} percentage points')
print('The same full abundance profile and total production admit opposite dominant source layers.')
