from math import isqrt


def is_prime(x):
    if x < 2:
        return False
    if x % 2 == 0:
        return x == 2
    return all(x % d != 0 for d in range(3, isqrt(x) + 1, 2))


def woodall(n):
    return (n << n) - 1


def main():
    limit = 30
    verified = tuple(n for n in range(1, limit + 1) if is_prime(woodall(n)))
    assert verified == (2, 3, 6, 30)
    print('Exact Woodall primality scan:', [(n, woodall(n)) for n in verified])

    # Models of the finite transcript, NOT alternative Woodall definitions.
    def finite_extension(n):
        return n in verified

    def infinite_extension(n):
        return n in verified or (n > limit and n % 2 == 0)

    prefix_agreement = sum(finite_extension(n) == infinite_extension(n) for n in range(1, limit + 1))
    # Illustrative bounded acceptance rule: every tested B has a checked n > B.
    passed = sum(any(n > bound for n in verified) for bound in range(limit))
    assert prefix_agreement == passed == limit
    assert not any(n > limit for n in verified)
    assert infinite_extension(32) and not finite_extension(32)
    print(f'Bounded witness check: {passed}/{limit} bounds passed (B=0..29).')
    print(f'Finite and infinite extensions agree on {prefix_agreement}/{limit} exact observations.')
    print('Finite extension: 4 hits total and no witness above B=30.')
    print('Infinite extension: for every B, n=2*(max(B, 30)//2+1) is a witness above B and 30.')
    print('Therefore the exact transcript alone does not certify the unbounded quantifier.')


if __name__ == '__main__':
    main()
