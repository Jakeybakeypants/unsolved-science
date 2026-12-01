from math import comb


def product_entry(left, right, n, k):
    return sum(left[n][j] * right[j][k] for j in range(k, n + 1))


def main():
    cutoff = 128
    pascal = [[comb(n, k) for k in range(n + 1)] for n in range(cutoff + 1)]
    inverse = [[(-1)**(n - k) * comb(n, k) for k in range(n + 1)]
               for n in range(cutoff + 1)]
    candidate = [[inverse[n][k] + (inverse[n - cutoff][k] if n - k >= cutoff else 0)
                  for k in range(n + 1)] for n in range(cutoff + 1)]

    assert candidate[:cutoff] == inverse[:cutoff]
    for name, left, right in (('A B_candidate', pascal, candidate),
                              ('B_candidate A', candidate, pascal)):
        checked = 0
        mismatches = 0
        for n in range(cutoff):
            for k in range(n + 1):
                checked += 1
                mismatches += product_entry(left, right, n, k) != int(n == k)
        assert checked == 8256 and mismatches == 0
        value = product_entry(left, right, cutoff, 0)
        assert value == 1
        print(f'{name}: {checked} exact prefix checks, {mismatches} mismatches; '
              f'entry ({cutoff}, 0) = {value}, expected 0')

    assert product_entry(pascal, inverse, cutoff, 0) == 0
    assert product_entry(inverse, pascal, cutoff, 0) == 0
    print('The true inverse gives 0 at the same entry in both multiplication orders.')


if __name__ == '__main__':
    main()
