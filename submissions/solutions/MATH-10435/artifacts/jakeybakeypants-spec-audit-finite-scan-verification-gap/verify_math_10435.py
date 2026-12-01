from math import isqrt


def is_prime(value):
    if value < 2:
        return False
    return all(value % d != 0 for d in range(2, isqrt(value) + 1))


def main():
    cutoff = 46
    fib = [0, 1]
    while len(fib) <= cutoff + 1:
        fib.append(fib[-1] + fib[-2])
    hits = [n for n in range(1, cutoff + 1) if is_prime(fib[n])]
    assert hits == [3, 4, 5, 7, 11, 13, 17, 23, 29, 43]
    assert fib[47] == 2971215073 and is_prime(fib[47])
    print(f'Exact scan of indices 1..{cutoff}: {len(hits)} prime terms at {hits}.')
    print(f'Last prime index in this scan: {hits[-1]}.')
    print(f'First unchecked index: 47; F_47 = {fib[47]} is prime by exhaustive trial division.')
    print('The scan reports exactly 10 prime terms in its range, but there are at least 11 overall.')
    print('The same finite scan also does not prove that there is a prime term beyond every bound.')


if __name__ == '__main__':
    main()
