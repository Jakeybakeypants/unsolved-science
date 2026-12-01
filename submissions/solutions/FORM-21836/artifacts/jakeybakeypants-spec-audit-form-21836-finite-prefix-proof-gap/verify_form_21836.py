from itertools import product


def prefix_or(read_bit, width):
    return int(any(read_bit(index) for index in range(width)))


def exact_result(support):
    return int(bool(support))


def main():
    width = 12
    checked = 0
    for bits in product((0, 1), repeat=width):
        support = frozenset(index for index, bit in enumerate(bits) if bit)
        assert prefix_or(support.__contains__, width) == exact_result(support)
        checked += 1

    zeros = frozenset()
    probes = []

    def read_zero(index):
        probes.append(index)
        return zeros.__contains__(index)

    zero_output = prefix_or(read_zero, width)
    hidden_index = max(probes) + 1
    delayed_one = frozenset({hidden_index})
    delayed_output = prefix_or(delayed_one.__contains__, width)
    assert all((index in zeros) == (index in delayed_one) for index in probes)
    assert zero_output == delayed_output == 0
    assert exact_result(zeros) == 0 and exact_result(delayed_one) == 1
    print(f'Exact agreement on all {checked}/{2 ** width} zero-padded prefixes')
    print(f'Identical answers on {len(probes)} queried positions')
    print(f'One at index {hidden_index}: candidate={delayed_output}, required={exact_result(delayed_one)}')


if __name__ == '__main__':
    main()
