from fractions import Fraction as F

n = 100
source_a = tuple(range(35))
source_b = tuple(range(15, 50))
visible = sorted(set(source_a) | set(source_b))
world_low = (1,) * 10 + (0,) * 90
world_high = world_low[:50] + (1,) * 50


def transcript(y):
    return tuple(tuple((i, y[i]) for i in source) for source in (source_a, source_b))


def mean(values):
    return F(sum(values), len(values))


assert transcript(world_low) == transcript(world_high)
reported = dict(transcript(world_low)[0] + transcript(world_low)[1])
assert sorted(reported) == visible
candidate = mean(list(reported.values()))
baseline = F(7, 20)

# Score estimates against the deduplicated respondent mean.
proxy = candidate
proxy_candidate = (candidate - proxy) ** 2
proxy_baseline = (baseline - proxy) ** 2
assert proxy_candidate < proxy_baseline
print(f'Coverage: {len(visible)}/{n}; source overlap: {len(set(source_a) & set(source_b))}')
print(f'Respondent-mean squared error: candidate={float(proxy_candidate):.4f} baseline={float(proxy_baseline):.4f}')

risks = []
for label, y in [('low', world_low), ('high', world_high)]:
    target = mean(y)
    c = (candidate - target) ** 2
    b = (baseline - target) ** 2
    risks.append((c, b))
    print(f'{label}: population mean={float(target):.2f}, candidate error={float(c):.4f}, baseline error={float(b):.4f}')
assert risks[0][0] < risks[0][1]
assert risks[1][0] > risks[1][1]

# Every feasible hidden success count yields the same observable data.
seen_total = sum(reported.values())
hidden_count = n - len(visible)
feasible = [F(seen_total + k, n) for k in range(hidden_count + 1)]
assert feasible[0] == mean(world_low) and feasible[-1] == mean(world_high)
assert baseline == (feasible[0] + feasible[-1]) / 2
print(f'Sharp mean bounds: [{float(feasible[0]):.2f}, {float(feasible[-1]):.2f}], with {len(feasible)} feasible finite-population means')

# Endpoint-average squared error equals midpoint error plus a constant.
half_width_sq = (feasible[-1] - baseline) ** 2
for p in [candidate, baseline, *feasible]:
    endpoint_average = sum((p - t) ** 2 for t in (feasible[0], feasible[-1])) / 2
    assert endpoint_average == half_width_sq + (p - baseline) ** 2
print(f'Any estimate shares the same endpoint-average lower bound: {float(half_width_sq):.4f}; the baseline attains it')
