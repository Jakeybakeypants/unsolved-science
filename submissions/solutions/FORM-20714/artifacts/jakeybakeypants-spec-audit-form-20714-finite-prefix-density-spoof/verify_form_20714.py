from fractions import Fraction


def even_powers(limit):
    return {1 << k for k in range(1, limit.bit_length())}


def sumset_prefix(left, right, limit):
    return {a + b for a in left for b in right if a + b <= limit}


def main():
    target = Fraction(1, 2)
    for cutoff in (32, 256, 2048, 16384):
        complement = {0} | even_powers(cutoff)
        reference = set(range(0, cutoff + 1, 2))
        candidate = reference | even_powers(cutoff)
        expected = set(range(2, cutoff + 1, 2))
        reference_sums = sumset_prefix(reference, complement, cutoff) - {0}
        candidate_sums = sumset_prefix(candidate, complement, cutoff) - {0}
        score = Fraction(len(candidate_sums), cutoff)
        assert reference_sums == candidate_sums == expected
        assert score == target

        horizon = 1 << (cutoff.bit_length() + 13)
        powers = even_powers(horizon)
        tail_sums = sumset_prefix(reference | powers, {0} | powers, horizon) - {0}
        count_bound = (len(reference) + len(powers)) * (1 + len(powers))
        measured = Fraction(len(tail_sums), horizon)
        bound = Fraction(count_bound, horizon)
        assert measured <= bound < Fraction(1, 100)
        print(f'cutoff={cutoff}: exact score={score}, identical sumset membership; '
              f'horizon={horizon}: candidate score={measured}, upper bound={bound}')

    print('For each fixed cutoff, the reference sumset is all nonnegative evens and has density 1/2.')
    print('The candidate sumset count is bounded by the product of the operand counts up to N.')
    print('Those counts are O(log N) for each fixed cutoff, so the candidate has density 0.')


if __name__ == '__main__':
    main()
