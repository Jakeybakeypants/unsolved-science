from math import isqrt


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    return all(n % d for d in range(3, isqrt(n) + 1, 2))


def has_required_form(p):
    for base, offset in ((2, 1), (4, 3)):
        power = 1
        while power <= p + offset:
            if abs(p - power) == offset:
                return True
            power *= base
    return False


def wagstaff_candidate(p):
    quotient, remainder = divmod((1 << p) + 1, 3)
    assert remainder == 0
    return quotient


def main():
    checked = range(1, 20, 2)
    rows = [
        (has_required_form(p), is_prime((1 << p) - 1),
         is_prime(wagstaff_candidate(p)))
        for p in checked
    ]
    violations = sum(sum(row) == 2 for row in rows)
    hits = [sum(row[i] and row[j] for row in rows)
            for i, j in ((0, 1), (0, 2), (1, 2))]
    assert violations == 0 and all(hits)
    print(f'Exact finite audit: {len(rows)} odd exponents checked, {violations} violations.')
    print(f'Antecedent hits for A&B, A&C, B&C: {hits}.')

    p = 31
    mersenne = (1 << p) - 1
    assert p not in checked and p == (1 << 5) - 1 and is_prime(mersenne)
    print(f'Outside the audited range, p={p} equals 2^5-1 and {mersenne} is prime.')
    print(f'The A&B implication at p={p} requires primality of '
          f'{wagstaff_candidate(p)}, a case omitted from the finite audit.')


if __name__ == '__main__':
    main()
