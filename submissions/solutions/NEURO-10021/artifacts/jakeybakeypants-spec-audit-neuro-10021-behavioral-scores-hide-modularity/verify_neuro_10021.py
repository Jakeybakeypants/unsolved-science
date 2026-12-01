from itertools import product

# Illustrative counterexample to the written criterion, not an official verifier run.
rows = tuple(product((-1, 1), repeat=2))


def predict(pair, mixed=False, ablate=None):
    x, y = pair
    h = [x + y, x - y] if mixed else [x, y]
    if ablate is not None:
        h[ablate] = 0
    u, v = h
    return ((u + v) / 2, (u - v) / 2) if mixed else (u, v)


def accuracy(predictions):
    return sum(p == y for p, y in zip(predictions, rows, strict=True)) / len(rows)


def ablation_mse(mixed):
    return [[sum((predict(pair, mixed, unit)[task] - pair[task]) ** 2
                 for pair in rows) / len(rows)
             for task in range(2)] for unit in range(2)]


baseline = max(accuracy([constant] * len(rows)) for constant in rows)
selective = [predict(pair) for pair in rows]
mixed = [predict(pair, True) for pair in rows]
disagreements = sum(a != b for a, b in zip(selective, mixed, strict=True))
a, b = ablation_mse(False), ablation_mse(True)
assert (baseline, accuracy(selective), accuracy(mixed), disagreements) == (0.25, 1.0, 1.0, 0)
assert a == [[1, 0], [0, 1]] and b == [[0.5, 0.5], [0.5, 0.5]]
print(f'Constant baseline: {baseline:.0%}; task-selective: {accuracy(selective):.0%}; mixed: {accuracy(mixed):.0%}')
print(f'Unablated prediction disagreements: {disagreements}/{len(rows)} (exhaustive input set)')
print(f'Ablation MSE (rows: hidden units; columns: tasks): task-selective={a}; mixed={b}')
