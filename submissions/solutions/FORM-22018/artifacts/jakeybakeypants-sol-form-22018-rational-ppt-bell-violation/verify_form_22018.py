from fractions import Fraction as Q
from itertools import product


def dot(left, right):
    return sum(a * b for a, b in zip(left, right, strict=True))


def cross(left, right):
    x, y, z = left
    u, v, w = right
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def main():
    # The state is a positive sum of outer products in the basis |ij>.
    s, a, b = Q(843, 1250), Q(1, 60), Q(3, 10)
    terms = (
        (3600 * s * s - 9, (1, 0, 0, 0, 1, 0, 0, 0, 0)),
        (1800, (0, s, a, s, 0, 0, 0, -b, 0)),
        (1800, (s, 0, 0, 0, -s, a, b, 0, 0)),
        (9, (0, -1, 0, 1, 0, 0, 0, 0, 1)),
    )
    assert all(weight > 0 for weight, _ in terms)
    trace = sum(weight * dot(vector, vector) for weight, vector in terms)
    assert trace > 0
    rho = tuple(
        tuple(sum(weight * vector[i] * vector[j] for weight, vector in terms) / trace
              for j in range(9))
        for i in range(9)
    )
    assert sum(rho[i][i] for i in range(9)) == 1
    for i, j, k, l in product(range(3), repeat=4):
        assert rho[3 * i + j][3 * k + l] == rho[3 * i + l][3 * k + j]
    print('State certificate: 4 positive outer-product weights, trace 1, and 81 exact partial-transpose equalities.')

    # Each nonzero vector defines the projector onto its span.
    # Alice uses these projectors for outcome 0 and their complements for outcome 1.
    alice = ((4000, 0, 9165), (-2000, 3464, 9165), (-2000, -3464, 9165))
    first = (0, 8165, 5774)
    seed = (-7071, -4082, 5774)
    second = tuple(dot(first, first) * w - dot(first, seed) * v
                   for v, w in zip(first, seed, strict=True))
    bob = (first, second, cross(first, second))
    vertical = (0, 0, 1)
    assert all(dot(v, v) > 0 for v in alice + bob + (vertical,))
    for i, j in product(range(3), repeat=2):
        completeness = sum(Q(v[i] * v[j], dot(v, v)) for v in bob)
        assert completeness == int(i == j)

    # Alice's bits indicate outcome 0. Bob's bit q indicates outcome 0 at setting 1.
    scores = [
        sum(bits[x] * (q - int(x == outcome)) for x in range(3)) - 2 * q
        for bits in product((0, 1), repeat=3)
        for outcome in range(3)
        for q in (0, 1)
    ]
    assert len(scores) == 48 and max(scores) == 0
    print(f'Local bound: {max(scores)} across {len(scores)} deterministic strategies.')

    def joint(left, right):
        vector = tuple(x * y for x in left for y in right)
        numerator = sum(vector[i] * rho[i][j] * vector[j]
                        for i, j in product(range(9), repeat=2))
        return numerator / (dot(left, left) * dot(right, right))

    basis = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    marginal = sum(joint(e, vertical) for e in basis)
    bell = sum(joint(u, vertical) - joint(u, v)
               for u, v in zip(alice, bob, strict=True)) - 2 * marginal
    assert Q(1, 5000) < bell < Q(1, 3000)
    print(f'Exact quantum Bell value: {bell}')
    print('Certified Bell gap above the local bound: greater than 1/5000 and less than 1/3000.')


if __name__ == '__main__':
    main()
