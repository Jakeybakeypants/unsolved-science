from collections import Counter
from fractions import Fraction


def system_luminosity_counts(population):
    return Counter(sum(m**3 for m in binary) for binary in population)


def stellar_imf(population):
    counts = Counter(m for binary in population for m in binary)
    total = sum(counts.values())
    return {m: Fraction(n, total) for m, n in counts.items()}


def total_variation(p, q):
    return sum(abs(p.get(k, 0) - q.get(k, 0)) for k in p.keys() | q.keys()) / 2


def main():
    # Masses are in tenths of a solar mass. The toy luminosity law is cubic.
    # Each list describes a coeval birth population of unresolved binaries.
    a = [(1, 12), (2, 16)]
    b = [(9, 10), (9, 15)]
    light_a = system_luminosity_counts(a)
    light_b = system_luminosity_counts(b)
    residual = sum(abs(light_a[k] - light_b[k]) for k in light_a.keys() | light_b.keys())
    imf_a, imf_b = stellar_imf(a), stellar_imf(b)
    tv = total_variation(imf_a, imf_b)
    low_a = sum(p for m, p in imf_a.items() if m < 5)
    low_b = sum(p for m, p in imf_b.items() if m < 5)
    assert light_a == light_b == Counter({1729: 1, 4104: 1})
    assert residual == 0 and tv == 1
    assert (low_a, low_b) == (Fraction(1, 2), Fraction(0))
    print('Complete system luminosity counts:', sorted(light_a.items()))
    print('Exact luminosity-count L1 residual:', residual)
    print('Individual-star IMF A:', {m: str(p) for m, p in sorted(imf_a.items())})
    print('Individual-star IMF B:', {m: str(p) for m, p in sorted(imf_b.items())})
    print('Individual-star IMF total variation:', tv)
    print('Star fraction below half a solar mass: A =', low_a, 'B =', low_b)


if __name__ == '__main__':
    main()
