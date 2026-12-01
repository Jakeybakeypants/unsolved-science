from fractions import Fraction
from math import comb


def exact_upper_tail(support, total):
    return Fraction(sum(comb(total, k) for k in range(support, total + 1)), 2 ** total)


def screen(records):
    return exact_upper_tail(sum(support for _, support in records), len(records))


def main():
    # Three independent historical sources support a candidate claim and one dissents.
    sources = [('A', True), ('B', True), ('C', True), ('D', False)]
    # Each source appears in 100 catalog records, all traceable to the same original.
    records = [source for source in sources for _ in range(100)]
    distinct_sources = list(dict(records).items())
    record_p = screen(records)
    source_p = screen(distinct_sources)
    cutoff = Fraction(1, 20)
    assert distinct_sources == sources
    assert source_p == Fraction(5, 16)
    assert record_p < Fraction(1, 10 ** 20)
    assert record_p < cutoff < source_p
    print(f'Catalog records: 300/400 support, p={float(record_p):.9g}')
    print(f'Independent sources: 3/4 support, p={float(source_p):.6f}')
    print(f'Apparent evidence inflation: {float(source_p / record_p):.3g}-fold decrease in p')
    print('At an illustrative 0.05 cutoff, counting copies reverses the screening decision without adding an independent source.')


if __name__ == '__main__':
    main()
