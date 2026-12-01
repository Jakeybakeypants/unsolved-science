from math import gcd


LIMIT = 1000
MAX_DIGIT = 5


def bounded_witnesses(limit):
    witnesses = {1: (1, (1,))}
    stack = [(1, 0, 0, 1, ())]
    while stack:
        prev_p, p, prev_q, q, digits = stack.pop()
        for digit in range(1, MAX_DIGIT + 1):
            next_q = digit * q + prev_q
            if next_q > limit:
                break
            next_p = digit * p + prev_p
            next_digits = digits + (digit,)
            witnesses.setdefault(next_q, (next_p, next_digits))
            stack.append((p, next_p, q, next_q, next_digits))
    return witnesses


def check_witness(q, p, digits):
    if not digits or not all(1 <= digit <= MAX_DIGIT for digit in digits):
        return False
    numerator, denominator = 0, 1
    for digit in reversed(digits):
        numerator, denominator = denominator, digit * denominator + numerator
    return 1 <= p <= q and gcd(p, q) == 1 and (numerator, denominator) == (p, q)


def main():
    witnesses = bounded_witnesses(LIMIT)
    assert set(witnesses) == set(range(1, LIMIT + 1))
    assert all(check_witness(q, *witnesses[q]) for q in witnesses)
    next_q = LIMIT + 1
    extended = bounded_witnesses(next_q)
    assert next_q not in witnesses and check_witness(next_q, *extended[next_q])
    print(f'Exact checks passed for {len(witnesses)}/{LIMIT} denominators in the submitted range.')
    print(f'At denominator {next_q}, the bounded artifact supplies {int(next_q in witnesses)} witnesses.')
    print(f'An independent extension of the search finds a valid witness at {next_q}: {extended[next_q]}')
    print('Exactness certifies the tested range and supplies no argument for universal coverage.')


if __name__ == '__main__':
    main()
