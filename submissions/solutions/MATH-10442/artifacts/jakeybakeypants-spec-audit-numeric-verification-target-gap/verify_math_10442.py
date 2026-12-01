from itertools import islice
from math import isqrt


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    return all(n % d != 0 for d in range(3, isqrt(n) + 1, 2))


def pell_prefix(last_index):
    terms = [0, 1]
    while len(terms) <= last_index:
        terms.append(2 * terms[-1] + terms[-2])
    return tuple(terms)


def continuation(prefix, prime_tail):
    yield from prefix
    candidate = prefix[-1] + 1
    while True:
        if prime_tail:
            if is_prime(candidate):
                yield candidate
        elif candidate % 2 == 0:
            yield candidate
        candidate += 1


def transcript(sequence, last_index):
    return tuple((n, value, is_prime(value)) for n, value in enumerate(islice(sequence, last_index + 1)))


def check_bounded_certificate(rows, last_index):
    if len(rows) != last_index + 1 or rows[:2] != ((0, 0, False), (1, 1, False)):
        return False
    for i, (index, value, prime) in enumerate(rows):
        if index != i or prime != is_prime(value):
            return False
        if i >= 2 and value != 2 * rows[i - 1][1] + rows[i - 2][1]:
            return False
    return True


def main():
    cutoff = 24
    tail_length = 8
    prefix = pell_prefix(cutoff)
    assert prefix[4] < 13 < prefix[5]
    assert prefix[-1] == 543339720
    prime_rows = transcript(continuation(prefix, True), cutoff + tail_length)
    composite_rows = transcript(continuation(prefix, False), cutoff + tail_length)
    bounded = prime_rows[:cutoff + 1]
    assert bounded == composite_rows[:cutoff + 1]
    assert check_bounded_certificate(bounded, cutoff)
    finite_prime_indices = [i for i, _, prime in bounded if prime]
    assert [i for i in finite_prime_indices if i <= 13] == [2, 3, 5, 11, 13]
    prime_tail_count = sum(row[2] for row in prime_rows[cutoff + 1:])
    composite_tail_count = sum(row[2] for row in composite_rows[cutoff + 1:])
    assert (prime_tail_count, composite_tail_count) == (tail_length, 0)
    print(f'Exact bounded certificate accepted by demonstration checker: {len(bounded)} rows, indices 0..{cutoff}, P_{cutoff}={prefix[-1]}')
    print(f'Exactly {len(finite_prime_indices)} prime terms in the checked prefix, at indices {finite_prime_indices}')
    print(f'Identical checked transcript; prime counts in the next {tail_length} terms: {prime_tail_count} versus {composite_tail_count}')
    print('The first continuation enumerates all larger primes (infinitely many by Euclid); the second enumerates only larger even integers (no further primes).')
    print('These are continuations of the finite transcript, not alternative Pell sequences. No repository verifier was tested.')


if __name__ == '__main__':
    main()
