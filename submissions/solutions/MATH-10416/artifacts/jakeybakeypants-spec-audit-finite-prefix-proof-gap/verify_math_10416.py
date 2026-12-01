from math import isqrt


def is_prime(p):
    if p < 2:
        return False
    return all(p % d != 0 for d in range(2, isqrt(p) + 1))


def verify_prefix(limit):
    checked = 0
    for n in range(1, limit + 1):
        lower, upper = n * n, (n + 1) ** 2
        witness = next((p for p in range(lower + 1, upper) if is_prime(p)), None)
        if witness is None:
            raise AssertionError(f'No prime witness for n={n}')
        checked += 1
    assert checked == limit
    return checked


for limit in (1, 1000):
    checked = verify_prefix(limit)
    omitted = limit + 1
    print(f'Exact prefix check: {checked}/{limit} intervals certified; zero approximation.')
    print(f'First omitted index: n={omitted}, interval ({omitted ** 2}, {(omitted + 1) ** 2}).')
    print(f'Certified indices: 1 through {limit}. Uncertified indices: all n >= {omitted}.')
