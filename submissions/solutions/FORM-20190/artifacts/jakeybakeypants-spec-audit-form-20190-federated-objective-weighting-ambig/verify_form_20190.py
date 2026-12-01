from fractions import Fraction as Q


def objective(clients, weights):
    # Coefficients of a*x*x + b*x + c for weighted client mean squared loss.
    return tuple(sum(w * v for w, v in zip(weights, column)) for column in zip(*[(Q(1), -2 * Q(sum(y), len(y)), Q(sum(t * t for t in y), len(y))) for y in clients]))


def minimizer(poly):
    a, b, c = poly
    assert a > 0
    return -b / (2 * a)


def loss(poly, x):
    a, b, c = poly
    return a * x * x + b * x + c


partition_a = ([0, 0], [0] * 3 + [1] * 5)
partition_b = ([0, 1], [0] * 4 + [1] * 4)
assert tuple(map(len, partition_a)) == tuple(map(len, partition_b)) == (2, 8)
assert sorted(sum(partition_a, [])) == sorted(sum(partition_b, []))
pooled_weights = (Q(1, 5), Q(4, 5))
client_weights = (Q(1, 2), Q(1, 2))
pooled_a = objective(partition_a, pooled_weights)
pooled_b = objective(partition_b, pooled_weights)
macro_a = objective(partition_a, client_weights)
macro_b = objective(partition_b, client_weights)
assert pooled_a == pooled_b == (Q(1), Q(-1), Q(1, 2))
x = minimizer(pooled_a)
x_a, x_b = minimizer(macro_a), minimizer(macro_b)
excess = loss(macro_a, x) - loss(macro_a, x_a)
assert (x, x_a, x_b, excess) == (Q(1, 2), Q(5, 16), Q(1, 2), Q(9, 256))
assert loss(macro_b, x) - loss(macro_b, x_b) == 0
print(f'Both partitions: identical pooled polynomial {pooled_a}, exact minimizer {x}')
print(f'Equal-client exact minimizers: partition A = {x_a}, partition B = {x_b}')
print(f'Partition A: equal-client excess loss at the exact pooled minimizer = {excess}')
print('Partition B: equal-client excess loss at the same pooled minimizer = 0')
