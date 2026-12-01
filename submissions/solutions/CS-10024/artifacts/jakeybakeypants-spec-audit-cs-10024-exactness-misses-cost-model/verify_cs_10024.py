from itertools import product


class Arithmetic:
    def __init__(self):
        self.multiplications = 0
        self.additions = 0

    def multiply(self, left, right):
        self.multiplications += 1
        return left * right

    def add(self, left, right):
        self.additions += 1
        return left + right

    def subtract(self, left, right):
        self.additions += 1
        return left - right

    @property
    def counts(self):
        return self.multiplications, self.additions


def classical(a, b, ops):
    add, mul = ops.add, ops.multiply
    return tuple(
        add(mul(a[2 * i], b[j]), mul(a[2 * i + 1], b[j + 2]))
        for i in range(2) for j in range(2)
    )


def strassen(a, b, ops):
    x, y, z, w = a
    p, q, r, s = b
    add, sub, mul = ops.add, ops.subtract, ops.multiply
    m1 = mul(add(x, w), add(p, s))
    m2 = mul(add(z, w), p)
    m3 = mul(x, sub(q, s))
    m4 = mul(w, sub(r, p))
    m5 = mul(add(x, y), s)
    m6 = mul(sub(z, x), add(p, q))
    m7 = mul(sub(y, w), add(r, s))
    return (
        add(sub(add(m1, m4), m5), m7),
        add(m3, m5),
        add(m2, m4),
        add(add(sub(m1, m2), m3), m6),
    )


def cubic_matrix_product(a, b):
    n = len(a)
    return tuple(
        sum(a[i][k] * b[k][j] for k in range(n))
        for i in range(n) for j in range(n)
    )


def classical_cost(n):
    return n ** 3, n * n * (n - 1)


def recursive_strassen_cost(n):
    if n == 1:
        return 1, 0
    half = n // 2
    multiplications, additions = recursive_strassen_cost(half)
    return 7 * multiplications, 7 * additions + 18 * half * half


def main():
    matrices = tuple(product(range(-1, 2), repeat=4))
    pairs = 0
    for a, b in product(matrices, repeat=2):
        direct_ops, strassen_ops = Arithmetic(), Arithmetic()
        expected = cubic_matrix_product((a[:2], a[2:]), (b[:2], b[2:]))
        assert classical(a, b, direct_ops) == expected
        assert strassen(a, b, strassen_ops) == expected
        assert direct_ops.counts == classical_cost(2) == (8, 4)
        assert strassen_ops.counts == recursive_strassen_cost(2) == (7, 18)
        pairs += 1
    print(f'Both methods match exact integer products on {pairs} matrix pairs')
    print('2x2 scalar multiplications: classical 8, Strassen 7')
    print('2x2 total unit-cost arithmetic operations: classical 12, Strassen 25')
    first_crossing = next(
        n for n in (2 ** k for k in range(1, 12))
        if sum(recursive_strassen_cost(n)) < sum(classical_cost(n))
    )
    assert first_crossing == 1024
    for n in (first_crossing // 2, first_crossing):
        print(f'n={n}: classical {sum(classical_cost(n)):,}, recursive Strassen {sum(recursive_strassen_cost(n)):,} total unit-cost arithmetic operations')


if __name__ == '__main__':
    main()
