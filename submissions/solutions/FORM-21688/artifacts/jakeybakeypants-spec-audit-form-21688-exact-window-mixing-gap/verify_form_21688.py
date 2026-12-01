from collections import Counter
from fractions import Fraction


def de_bruijn(order):
    mask = (1 << (order - 1)) - 1
    next_edge = [0] * (mask + 1)
    stack = [(0, None)]
    trail = []
    while stack:
        vertex, incoming = stack[-1]
        bit = next_edge[vertex]
        if bit < 2:
            next_edge[vertex] += 1
            stack.append((((vertex << 1) | bit) & mask, bit))
        else:
            stack.pop()
            if incoming is not None:
                trail.append(incoming)
    return trail[::-1]


def word_counts(cycle, width):
    n = len(cycle)
    return Counter(tuple(cycle[(i + j) % n] for j in range(width)) for i in range(n))


def main():
    m = 12
    cycle = de_bruijn(m)
    n = len(cycle)
    assert n == 2 ** m
    for width in range(1, m + 1):
        counts = word_counts(cycle, width)
        assert len(counts) == 2 ** width
        assert set(counts.values()) == {2 ** (m - width)}
        # Append an independent fair bit at every time to both processes.
        # Every word of bit pairs gets its first-coordinate mass times this factor.
        noise_mass = Fraction(1, 2 ** width)
        assert all(Fraction(c, n) * noise_mass == Fraction(1, 4 ** width) for c in counts.values())
    print(f'Exact agreement on every generating block through length {m}.')
    print(f'At length {m}: all {4 ** m} paired-symbol words have mass {Fraction(1, 4 ** m)} in both laws.')

    # Each length-m first-coordinate word has only one continuation on the cycle.
    longer = word_counts(cycle, m + 1)
    assert len(longer) == n and set(longer.values()) == {1}
    present_diff = n * abs(Fraction(1, n) - Fraction(1, 2 * n))
    absent_diff = n * Fraction(1, 2 * n)
    tv = (present_diff + absent_diff) / 2
    assert tv == Fraction(1, 2)
    print(f'Total variation at length {m + 1}: {tv}.')

    # A is the event that the first coordinate at time zero is 1.
    mass = Fraction(sum(cycle), n)
    assert mass == Fraction(1, 2)
    for multiple in (1, 2, 10):
        lag = multiple * n
        joint = Fraction(sum(cycle[i] * cycle[(i + lag) % n] for i in range(n)), n)
        assert joint - mass ** 2 == Fraction(1, 4)
        print(f'Lag {lag}: cycle-product joint mass {joint}; IID joint mass {mass ** 2}; gap {joint - mass ** 2}.')
    print(f'The gap persists at every positive multiple of {n}, by periodicity of the first coordinate.')


if __name__ == '__main__':
    main()
