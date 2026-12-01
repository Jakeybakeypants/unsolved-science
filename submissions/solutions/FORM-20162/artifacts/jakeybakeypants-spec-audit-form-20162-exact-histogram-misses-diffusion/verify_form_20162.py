from collections import Counter
from fractions import Fraction


def audit_table(table, width):
    histogram = Counter(table)
    distances = Counter(
        (output ^ table[value ^ (1 << bit)]).bit_count()
        for value, output in enumerate(table)
        for bit in range(width)
    )
    mean = Fraction(
        sum(distance * count for distance, count in distances.items()),
        len(table) * width,
    )
    return histogram, distances, mean


def main():
    width = 8
    size = 1 << width
    mask = size - 1
    identity = list(range(size))
    parity_mask = [
        value ^ (mask if value.bit_count() % 2 else 0)
        for value in range(size)
    ]
    first, second = [audit_table(table, width) for table in (identity, parity_mask)]
    uniform = Counter({value: 1 for value in range(size)})
    assert first[0] == second[0] == uniform
    assert first[1] == Counter({1: size * width})
    assert second[1] == Counter({7: size * width})
    print('Exact output histograms coincide: all 256 outputs occur once in each table.')
    print(f'Identity mean changed bits: {first[2]}/{width}; distance counts: {dict(first[1])}')
    print(f'Parity-mask mean changed bits: {second[2]}/{width}; distance counts: {dict(second[1])}')
    print(f'Exact gap in mean changed-bit fraction: {(second[2] - first[2]) / width}')


if __name__ == '__main__':
    main()
