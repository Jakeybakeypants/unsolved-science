from fractions import Fraction

period = 40
a = frozenset((0, 1, 4, 10, 12, 17))
b = frozenset((0, 1, 8, 11, 13, 17))


def pair_counts(motif):
    return tuple(sum((x + d) % period in motif for x in motif)
                 for d in range(period))


def image(motif, sign, shift):
    return frozenset((sign * x + shift) % period for x in motif)


def triple_count(motif, d, e):
    return sum((x + d) % period in motif and (x + e) % period in motif
               for x in motif)


ca, cb = pair_counts(a), pair_counts(b)
error = max(abs(x - y) for x, y in zip(ca, cb))
translation_matches = sum(image(a, 1, t) == b for t in range(period))
reflection_matches = sum(image(a, -1, t) == b for t in range(period))
minimal_periods = tuple(min(t for t in range(1, period + 1)
                            if image(motif, 1, t) == motif)
                        for motif in (a, b))
triples = triple_count(a, 1, 4), triple_count(b, 1, 4)

assert error == 0 and sum(ca) == 36
assert minimal_periods == (40, 40)
assert translation_matches == reflection_matches == 0
assert triples == (1, 0)

print(f'Minimal periods: {minimal_periods}; common density: {Fraction(len(a), period)}')
print(f'Max difference across all {period} cyclic pair counts: {error}')
print('Exact intensity at k/40 is the sum of count[d] times zeta**(k*d), divided by 1600, with zeta a primitive 40th root of unity.')
print('Identical integer coefficients imply identical intensities for every integer k, not just sampled frequencies.')
print(f'Congruences across {period} shifts: {translation_matches}; across {period} reflected shifts: {reflection_matches}')
print(f'Three-point frequencies at offsets 1 and 4: {Fraction(triples[0], period)} versus {Fraction(triples[1], period)}')