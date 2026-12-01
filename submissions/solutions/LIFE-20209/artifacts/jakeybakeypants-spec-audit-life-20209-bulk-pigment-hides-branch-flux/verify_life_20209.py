def trajectory(formation, steps=20):
    # Begin at the control steady state. Each interval retains half
    # of each existing pigment pool, then adds newly formed pigment.
    e, p = 10.0, 10.0
    states = [(e, p)]
    for _ in range(steps):
        e = 0.5 * e + formation[0]
        p = 0.5 * p + formation[1]
        states.append((e, p))
    return states


def totals(states):
    return [e + p for e, p in states]


control = (5, 5)
model_a = (18, 2)
model_b = (2, 18)
control_total = totals(trajectory(control))
a_total = totals(trajectory(model_a))
b_total = totals(trajectory(model_b))

# Use the synthetic bulk trace from A as reference observations.
sse_a = sum((x - y) ** 2 for x, y in zip(a_total, a_total))
sse_b = sum((x - y) ** 2 for x, y in zip(a_total, b_total))
max_gap = max(abs(x - y) for x, y in zip(a_total, b_total))
fold_a = model_a[0] / control[0]
fold_b = model_b[0] / control[0]
assert max_gap == sse_a == sse_b == 0
assert fold_a > 1 > fold_b
assert a_total[-1] > 1.99 * control_total[-1]

print(f'Bulk pigment: control {control_total[-1]:.6f}; both treated models {a_total[-1]:.6f}')
print(f'Maximum treated bulk difference across {len(a_total)} time points: {max_gap:g}')
print(f'Bulk sum of squared errors: A={sse_a:g}, B={sse_b:g}')
print(f'Eumelanin formation relative to control: A={fold_a:.1f}x (increase), B={fold_b:.1f}x (decrease)')
print(f'Eumelanin share of new pigment: A={model_a[0] / sum(model_a):.0%}, B={model_b[0] / sum(model_b):.0%}')
