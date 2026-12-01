from fractions import Fraction as F


def transpose(a):
    return tuple(zip(*a))


def multiply(a, b):
    return tuple(tuple(sum(x * y for x, y in zip(row, col))
                       for col in transpose(b)) for row in a)


def probabilities(a):
    return tuple(tuple(x * x for x in row) for row in a)


def from_entrance(p):
    return tuple(row[0] for row in p)


def show(p):
    return ', '.join(map(str, p))


h = ((1, 1, 1, 1), (1, -1, 1, -1),
     (1, 1, -1, -1), (1, -1, -1, 1))
a = tuple(tuple(F(x, 2) for x in row) for row in h)


def second_step(signs):
    return tuple(tuple(x * sign for x, sign in zip(row, signs)) for row in a)


b_a, b_b = (second_step(h[k]) for k in (1, 2))
identity = tuple(tuple(F(i == j) for j in range(4)) for i in range(4))
for u in (a, b_a, b_b):
    assert multiply(transpose(u), u) == identity

p_step = probabilities(a)
assert p_step == probabilities(b_a) == probabilities(b_b)
assert all(x == F(1, 4) for row in p_step for x in row)
p_a = from_entrance(probabilities(multiply(b_a, a)))
p_b = from_entrance(probabilities(multiply(b_b, a)))
p_incoherent = from_entrance(multiply(p_step, p_step))
assert p_a == (0, 1, 0, 0)
assert p_b == (0, 0, 1, 0)
assert sum(p_a[1:]) == sum(p_b[1:]) == 1
assert p_incoherent == (F(1, 4),) * 4
print('All three step operators are exactly unitary.')
print('All single-step transition probabilities are exactly 1/4 in both models.')
print('Both coherent models have inclusive nonentrance probability 1.')
print('Coherent model A, channels 0 to 3:', show(p_a))
print('Coherent model B, channels 0 to 3:', show(p_b))
print('Incoherent composition, channels 0 to 3:', show(p_incoherent))
print('Tagged channel 1 differs by exactly', abs(p_a[1] - p_b[1]))
