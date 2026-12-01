from itertools import product


def square(a, p):
    out = [0, 0, 0]
    for i, x in enumerate(a):
        for j, y in enumerate(a):
            out[(i + j) % 3] += x * y
    return tuple(x % p for x in out)


def audit_ring(p):
    zero = (0, 0, 0)
    elements = list(product(range(p), repeat=3))
    witnesses = [a for a in elements if a != zero and square(a, p) == zero]
    print(f'F_{p}[t]/(t^3 - 1): checked {len(elements)} elements exactly; nonzero square-zero elements = {len(witnesses)}')
    return witnesses


def main():
    assert audit_ring(2) == []
    witnesses = audit_ring(3)
    assert witnesses == [(1, 1, 1), (2, 2, 2)]
    a = witnesses[0]
    print(f'Characteristic 3 witness, in basis (1, t, t^2): {a}; square = {square(a, 3)}')
    print('The same ring-property claim is true over F_2 and false over F_3, with cycle length and multiplication rule unchanged.')


if __name__ == '__main__':
    main()
