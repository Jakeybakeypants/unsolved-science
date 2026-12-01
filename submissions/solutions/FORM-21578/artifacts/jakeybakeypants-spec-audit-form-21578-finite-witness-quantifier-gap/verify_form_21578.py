from itertools import product


def is_abelian_square_free(word):
    for half in range(1, len(word) // 2 + 1):
        for start in range(len(word) - 2 * half + 1):
            middle = start + half
            end = middle + half
            if sorted(word[start:middle]) == sorted(word[middle:end]):
                return False
    return True


def count_free_words(length):
    return sum(is_abelian_square_free(word) for word in product('abc', repeat=length))


def main():
    witness = 'abacaba'
    assert is_abelian_square_free(witness)
    free_at_seven = count_free_words(7)
    free_at_eight = count_free_words(8)
    assert free_at_seven > 0
    assert free_at_eight == 0
    print(f'Length 7: {free_at_seven} of {3 ** 7} ternary words avoid abelian squares. Example: {witness}.')
    print(f'Length 8: {free_at_eight} of {3 ** 8} ternary words avoid abelian squares.')
    print('The length-7 witness certifies existence at length 7.')
    print('Every longer ternary word has a length-8 prefix, so existence at arbitrarily large lengths is false.')


if __name__ == '__main__':
    main()
