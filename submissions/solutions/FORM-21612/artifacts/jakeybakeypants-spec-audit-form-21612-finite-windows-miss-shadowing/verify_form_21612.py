from fractions import Fraction
from itertools import product


def forbidden_odd_gaps(word):
    ones = [i for i, bit in enumerate(word) if bit == 1]
    return [b - a - 1 for a, b in zip(ones, ones[1:]) if (b - a - 1) % 2]


def in_even_language(word):
    return not forbidden_odd_gaps(word)


def in_truncated_language(word, horizon):
    return all(gap + 2 > horizon for gap in forbidden_odd_gaps(word))


horizon = 12
counts = []
for length in range(1, horizon + 1):
    words = list(product((0, 1), repeat=length))
    even = {w for w in words if in_even_language(w)}
    truncated = {w for w in words if in_truncated_language(w, horizon)}
    assert even == truncated
    counts.append(len(even))
print(f'Identical exact language counts at lengths 1 through {horizon}: {counts}')

first_gap = next(g for g in range(1, horizon + 2, 2) if g + 2 > horizon)
witness = (1,) + (0,) * first_gap + (1,)
assert in_truncated_language(witness, horizon) and not in_even_language(witness)
print(f'First separating window: length {len(witness)}, word {"".join(map(str, witness))}')

for radius in (8, 16, 32):
    period = 2 * radius + 4

    def patch(t, i):
        return int(abs(i) <= radius + 1 and (t + i) % period == 0)

    defect = Fraction(0)
    for t in range(period):
        word = tuple(patch(t, i) for i in range(-radius - 1, radius + 2))
        assert sum(word) <= 1 and in_even_language(word)
        mismatches = [abs(i) for i in range(-radius - 2, radius + 2)
                      if patch(t, i + 1) != patch(t + 1, i)]
        if mismatches:
            defect = max(defect, Fraction(1, 2 ** min(mismatches)))
    delta = Fraction(1, 2 ** radius)
    assert defect == delta / 2
    centers = tuple(patch(t, 0) for t in range(period + 1))
    assert forbidden_odd_gaps(centers) == [period - 1]
    print(f'R={radius}: exact max defect {defect} < delta {delta}; '
          f'no 1/2-tracer, since the forced center word has odd gap {period - 1}')
