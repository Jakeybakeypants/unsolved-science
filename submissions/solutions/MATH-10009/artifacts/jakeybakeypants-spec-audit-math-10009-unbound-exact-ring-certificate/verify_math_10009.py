from math import isqrt, lcm


def is_prime(n):
    return n >= 2 and all(n % d != 0 for d in range(2, isqrt(n) + 1))


def audit(bound):
    multiplier = lcm(*range(1, bound + 1))
    checks = 0
    for order in range(1, bound + 1):
        assert multiplier % order == 0
        for element in range(order):
            assert (multiplier * element) % order == 0
            checks += 1

    prime = bound + 1
    while not is_prime(prime):
        prime += 1
    residual = multiplier % prime
    assert residual != 0
    print(f'B={bound}: N={multiplier}, exact cyclic-ring checks={checks}/{checks}')
    print(f'  By Lagrange, N*x=0 for every x in every ring of size at most {bound}.')
    print(f'  Exact counterexample: in F_{prime}, N*1={residual}, not zero.')


if __name__ == '__main__':
    print('Scope counterexample for the published criteria, not a live adapter test.')
    for bound in (8, 16, 32, 64):
        audit(bound)
