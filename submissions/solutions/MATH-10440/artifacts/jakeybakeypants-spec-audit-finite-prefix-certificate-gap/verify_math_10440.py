from math import isqrt


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    return all(n % d for d in range(3, isqrt(n) + 1, 2))


def next_odd_prime(n):
    candidate = n + 2
    while not is_prime(candidate):
        candidate += 2
    return candidate


def main():
    last_index = 14
    prefix = [1, 7]
    while len(prefix) <= last_index:
        prefix.append(6 * prefix[-1] - prefix[-2])
    certificate = tuple((n, value, is_prime(value)) for n, value in enumerate(prefix))

    def replay_finite_checks(values):
        rows = tuple((n, values[n], is_prime(values[n])) for n in range(last_index + 1))
        return (values[:2] == [1, 7]
                and all(values[n] == 6 * values[n - 1] - values[n - 2]
                        for n in range(2, last_index + 1))
                and rows == certificate)

    # Compare what the finite evidence records, not two solutions of the recurrence.
    # The first continuation is all odd multiples of 3; the second takes successive primes.
    base = 3 * (2 * (prefix[-1] // 6) + 1)
    if base <= prefix[-1]:
        base += 6
    composite_tail = [base + 6 * k for k in range(3)]
    prime_tail = []
    value = prefix[-1]
    for _ in range(3):
        value = next_odd_prime(value)
        prime_tail.append(value)
    assert all(n > 3 and n % 3 == 0 for n in composite_tail)
    assert all(is_prime(n) for n in prime_tail)
    for tail in (composite_tail, prime_tail):
        values = prefix + tail
        assert all(a < b for a, b in zip(values, values[1:]))
        assert replay_finite_checks(values)
    prime_hits = [n for n, _, prime in certificate if prime]
    print(f'Exact certificate: {len(certificate)} primality decisions, {last_index - 1} recurrence checks')
    print(f'Prime terms at indices {prime_hits}; largest tested term: {prefix[-1]}')
    print('Same finite checks pass on both continuations.')
    print(f'First three entries in all-composite continuation: {composite_tail}')
    print(f'First three entries in all-prime continuation: {prime_tail}')
    print(f'Whole-sequence prime counts: {len(prime_hits)} vs infinitely many')
    print('The continuations are not claimed to obey the NSW recurrence beyond the tested window.')
    print('This tests the scope of the finite certificate, not the pending verifier.')


if __name__ == '__main__':
    main()
