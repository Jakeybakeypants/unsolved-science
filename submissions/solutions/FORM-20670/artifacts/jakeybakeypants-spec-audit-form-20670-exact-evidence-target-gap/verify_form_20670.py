from itertools import product


def accepted_word(length, switch):
    if length % 2:
        return None
    k = length // 2
    if switch and k > cutoff:
        return 'a' * k + 'b' * k
    return 'ab' * k


def main():
    checked = 0
    mismatches = 0
    for length in range(2 * cutoff + 1):
        regular = accepted_word(length, False)
        switched = accepted_word(length, True)
        for letters in product('ab', repeat=length):
            word = ''.join(letters)
            checked += 1
            mismatches += (word == regular) != (word == switched)
    assert checked == 2 ** (2 * cutoff + 1) - 1
    assert mismatches == 0
    print(f'Exact bounded membership comparison: {mismatches} disagreements on {checked:,} words')

    length = 2 * (cutoff + 1)
    regular = accepted_word(length, False)
    switched = accepted_word(length, True)
    assert regular != switched
    assert len(regular) == len(switched) == length
    print(f'First differing length: {length}; regular-only: {regular}; switched-only: {switched}')
    print('Exact length census is identical at every length: one word at even lengths, zero at odd lengths, by construction')

    indices = range(cutoff + 1, cutoff + 65)
    diagonal = 0
    off_diagonal = 0
    for i in indices:
        for j in indices:
            hit = 'a' * i + 'b' * j == accepted_word(i + j, True)
            assert hit == (i == j)
            if i == j:
                diagonal += hit
            else:
                off_diagonal += hit
    print(f'Switched language suffix-test matrix: {diagonal} diagonal accepts, {off_diagonal} off-diagonal accepts')
    print('For arbitrary i,j above the cutoff, a^i b^j is accepted exactly when i=j. Thus the prefixes a^i have infinitely many distinct residuals.')
    print('Classification: the regular language is (ab)*; the switched language is not regular.')


cutoff = 10
if __name__ == '__main__':
    main()
