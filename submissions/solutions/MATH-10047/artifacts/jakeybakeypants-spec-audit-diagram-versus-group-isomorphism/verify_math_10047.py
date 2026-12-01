from itertools import permutations, product


def mul(x, y):
    p, a = x
    q, b = y
    return tuple(p[q[i]] for i in range(3)), a ^ b


def order(x):
    y = identity
    for n in range(1, 13):
        y = mul(y, x)
        if y == identity:
            return n
    raise AssertionError('Element order exceeded group size')


def closure(generators):
    seen = {identity}
    todo = [identity]
    while todo:
        x = todo.pop()
        for g in generators:
            y = mul(x, g)
            if y not in seen:
                seen.add(y)
                todo.append(y)
    return seen


def matrix(generators):
    return tuple(tuple(order(mul(x, y)) for y in generators) for x in generators)


identity = ((0, 1, 2), 0)
a = ((1, 0, 2), 0)
b = ((0, 2, 1), 0)
z = ((0, 1, 2), 1)
s = a
t = mul(b, z)
first = (a, b, z)
second = (s, t)
ambient = set(product(permutations(range(3)), range(2)))
assert closure(first) == closure(second) == ambient
assert matrix(first) == ((1, 3, 2), (3, 1, 2), (2, 2, 1))
assert matrix(second) == ((1, 6), (6, 1))

# The first presentation has normal forms (ab)^i a^j z^k,
# with 0 <= i < 3 and j,k in {0,1}; the second has (st)^i s^j,
# with 0 <= i < 6 and j in {0,1}. The relators give these bounds:
# a inverts ab, s inverts st, and z commutes with a and b.
# Each presentation surjects onto the 12-element ambient group,
# so the upper bounds of 12 prove that neither map has a kernel.
r = mul(s, t)
images = {}
x = identity
for i in range(6):
    images[i, 0] = x
    images[i, 1] = mul(x, s)
    x = mul(x, r)
assert set(images.values()) == ambient
checks = 0
for (i, j), (k, l) in product(images, repeat=2):
    expected = ((i + (-1 if j else 1) * k) % 6, j ^ l)
    assert mul(images[i, j], images[k, l]) == images[expected]
    checks += 1

print('A2 x A1 Coxeter matrix:', matrix(first))
print('I2(6) Coxeter matrix:', matrix(second))
print('Diagram isomorphism: NO (3 vertices versus 2)')
print('Abstract group isomorphism: YES (12 elements; %d/144 product checks passed)' % checks)
