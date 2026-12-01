from fractions import Fraction

# Each pair is (passed checks, total checks) for one service.
# All scoring components other than availability are held equal.
a = ((8, 10), (1, 1))
b = ((10, 10), (0, 1))


def repeat_second_service(rows, copies):
    first, (passed, total) = rows
    return first, (passed * copies, total * copies)


def pooled(rows):
    return Fraction(sum(p for p, n in rows), sum(n for p, n in rows))


def equal_service(rows):
    return sum(Fraction(p, n) for p, n in rows) / len(rows)


a3 = repeat_second_service(a, 3)
b3 = repeat_second_service(b, 3)
for original, repeated in ((a, a3), (b, b3)):
    assert tuple(Fraction(p, n) for p, n in original) == tuple(
        Fraction(p, n) for p, n in repeated
    )

before = pooled(a), pooled(b)
after = pooled(a3), pooled(b3)
service = equal_service(a), equal_service(b)
assert before == (Fraction(9, 11), Fraction(10, 11))
assert after == (Fraction(11, 13), Fraction(10, 13))
assert before[0] < before[1] and after[0] > after[1]
assert service == (Fraction(9, 10), Fraction(1, 2))
assert service == (equal_service(a3), equal_service(b3))
print(f'Pooled, original records: A={before[0]}, B={before[1]} (B wins)')
print(f'Pooled, repeated records: A={after[0]}, B={after[1]} (A wins)')
print(f'Equal service, both representations: A={service[0]}, B={service[1]} (A wins)')
print(f'Exact pooled A-minus-B margin: {before[0] - before[1]} -> {after[0] - after[1]}')
print('No per-service pass rate changed; only the multiplicity of an identical check record changed.')
