from fractions import Fraction


def character(i, j):
    # Encode the coefficients of t^i(1+t)^j over F_2 as bits.
    value = 1 << i
    while j:
        power = j & -j
        value ^= value << power
        j ^= power
    return value


def rank(vectors):
    basis = {}
    for value in vectors:
        while value:
            pivot = value.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = value
                break
            value ^= basis[pivot]
    return len(basis)


def block(i, j):
    return [character(i + a, j + b) for a in range(2) for b in range(2)]


def main():
    origin = block(8, 8)
    assert rank(origin) == 3
    checked = 0
    for dx in range(-8, 9):
        for dy in range(-8, 9):
            if max(abs(dx), abs(dy)) >= 3:
                assert rank(origin + block(8 + dx, 8 + dy)) == 6
                checked += 1
    print(f'{checked} sampled separated block pairs have joint rank 6 and are independent.')

    for k in (1, 4, 8, 12):
        n = 1 << k
        chars = [character(0, 0), character(n, 0), character(0, n)]
        assert all(rank([chars[i], chars[j]]) == 2 for i in range(3) for j in range(i))
        assert rank(chars) == 2
        probability = Fraction(1, 2 ** rank(chars))
        product = Fraction(1, 8)
        gap = probability - product
        assert gap == Fraction(1, 8)
        print(f'Minimum pairwise separation {n}: all-zero probability {probability}, product {product}, gap {gap}.')


if __name__ == '__main__':
    main()
