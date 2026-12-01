def audit(groups):
    # Columns count potential outcome pairs (Y0, Y1) in the order below.
    # Rows are groups defined by observed prophylaxis receipt, A = 0 or 1.
    pairs = ((0, 0), (0, 1), (1, 0), (1, 1))
    observed = tuple((sum(row), sum(n * pair[a] for n, pair in zip(row, pairs)))
                     for a, row in enumerate(groups))
    total = sum(n for n, _ in observed)
    intervention_events = tuple(sum(n * pair[a] for row in groups
                                    for n, pair in zip(row, pairs))
                                for a in (0, 1))
    return observed, intervention_events, total

protective = ((49500, 0, 400, 100), (49500, 0, 400, 100))
harmful = ((49250, 250, 0, 500), (49900, 50, 0, 50))
p_obs, p_events, p_total = audit(protective)
h_obs, h_events, h_total = audit(harmful)
assert p_obs == h_obs == ((50000, 500), (50000, 100))
assert p_total == h_total == 100000
assert p_events == (1000, 200) and h_events == (550, 850)
assert p_events[1] < p_events[0] and h_events[1] > h_events[0]
(n0, y0), (n1, y1) = p_obs
print('Identical observed counts in both worlds:')
print(f'  No prophylaxis: {y0}/{n0}; prophylaxis: {y1}/{n1}')
print(f'  Observed risk ratio: {(y1 / n1) / (y0 / n0):.2f}')
for label, events in (('Protective world', p_events), ('Harmful world', h_events)):
    r0, r1 = (event / p_total for event in events)
    print(f'  {label}: intervention risks {r0:.2%} without vs {r1:.2%} with; causal difference {100 * (r1 - r0):+.2f} percentage points')
print('The complete observed exposure-outcome table does not identify even the sign of the causal effect.')
