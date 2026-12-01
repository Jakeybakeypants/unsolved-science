from itertools import product


def multiply(g, h):
    a, b = g
    c, d = h
    return a + (c if b % 2 == 0 else -c), b + d


def inverse(g):
    a, b = g
    return (-a if b % 2 == 0 else a), -b


def positive(g):
    a, b = g
    return b > 0 or (b == 0 and a > 0)


def less(g, h):
    return positive(multiply(inverse(g), h))


def main():
    identity = (0, 0)
    elements = list(product(range(-3, 4), repeat=2))
    cone = [g for g in elements if positive(g)]
    assert all(int(positive(g)) + int(positive(inverse(g))) == int(g != identity) for g in elements)
    assert all(positive(multiply(g, h)) for g, h in product(cone, repeat=2))
    left_violations = sum(less(g, h) != less(multiply(k, g), multiply(k, h)) for g, h, k in product(elements, repeat=3))
    assert left_violations == 0
    x = (1, 0)
    t = (0, 1)
    conjugate = multiply(multiply(t, x), inverse(t))
    assert x != identity and conjugate == inverse(x)
    assert less(identity, x) and less(multiply(x, t), t)
    print(f'Exact finite cross-check: {len(cone) ** 2} cone products, {len(elements) ** 3} left-invariance comparisons, {left_violations} violations')
    print(f'Exact right-invariance reversal: identity < {x}, but x*t = {multiply(x, t)} < t = {t}')
    print(f'Bi-orderability obstruction: t*x*t^-1 = {conjugate} = x^-1, with x distinct from identity')


if __name__ == '__main__':
    main()
