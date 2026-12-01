from math import isqrt


def degree_cutoffs(n):
    r = isqrt(n)
    return r + int(r * r != n), r + 1


def square_witness(k):
    n = k * k
    block_mask = (1 << k) - 1
    shifts = range(0, n, k)
    labels = bytearray((x.bit_count() & 1) ^ int(any(((x >> shift) & block_mask) == block_mask for shift in shifts)) for x in range(1 << n))
    ones = sum(labels)
    majority = int(2 * ones > len(labels))
    size = ones if majority else len(labels) - ones
    flips = [1 << i for i in range(n)]
    peak = max(sum(labels[x ^ flip] == majority for flip in flips) for x, label in enumerate(labels) if label == majority)
    nonstrict, strict = degree_cutoffs(n)
    assert size == (1 << (n - 1)) + 1
    assert peak == k == nonstrict < strict
    print(f'n={n}: |S|={size}, half={1 << (n - 1)}, max degree={peak}, published cutoff={nonstrict} PASS, strict cutoff={strict} FAIL')


def main():
    checked = 0
    for n in range(1, 10001):
        r = isqrt(n)
        if r * r != n:
            nonstrict, strict = degree_cutoffs(n)
            assert nonstrict == strict
            checked += 1
    print(f'Identical integer degree cutoffs at all {checked} nonsquare dimensions tested, regardless of which subsets are checked.')
    for k in (2, 3, 4):
        square_witness(k)


if __name__ == '__main__':
    main()
