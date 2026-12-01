from fractions import Fraction
from math import comb, isqrt


def primes_through(limit):
    return [n for n in range(3, limit + 1, 2)
            if all(n % d for d in range(2, isqrt(n) + 1))]


def bernoulli_through(limit):
    values = [Fraction(1)]
    for m in range(1, limit + 1):
        total = sum((comb(m + 1, k) * values[k] for k in range(m)), Fraction(0))
        values.append(-total / (m + 1))
    return values


def main():
    primes = primes_through(101)
    bernoulli = bernoulli_through(primes[-1] - 3)
    observed = tuple(all(bernoulli[k].numerator % p != 0
                         for k in range(2, p - 2, 2)) for p in primes)
    irregular = [p for p, regular in zip(primes, observed) if not regular]
    assert irregular == [37, 59, 67, 101]
    n, r = len(observed), sum(observed)
    print(f'Exact prefix: {r}/{n} odd primes through 101 are regular; irregular primes: {irregular}')

    # These are alternative binary-label completions, not claims about untested primes.
    # Beyond the common prefix, mark no indices, just powers of two, or all indices.
    def label(i, mode):
        if i <= n:
            return observed[i - 1]
        j = i - n
        return mode == 'all' or (mode == 'powers-of-two' and (j & (j - 1)) == 0)

    for mode in ('none', 'powers-of-two', 'all'):
        assert tuple(label(i, mode) for i in range(1, n + 1)) == observed
    tail = 2**20
    counts = {mode: r + sum(label(i, mode) for i in range(n + 1, n + tail + 1))
              for mode in ('none', 'powers-of-two', 'all')}
    assert counts == {'none': r, 'powers-of-two': r + tail.bit_length(), 'all': r + tail}
    print(f'All three completions agree on every checked prime. After {tail:,} more prime indices:')
    for mode, count in counts.items():
        print(f'  {mode}: {count}/{n + tail} marked')
    print('For a tail of length T >= 1, the added counts are 0, floor(log2(T))+1, and T.')
    print('Thus the completions are respectively finite, infinite of relative density 0, and infinite of relative density 1.')


if __name__ == '__main__':
    main()
