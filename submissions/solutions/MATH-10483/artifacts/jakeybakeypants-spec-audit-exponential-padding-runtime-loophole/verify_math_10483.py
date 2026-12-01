def encode(core):
    n = len(core)
    return '1' * n + '0' + core + '0' * (1 << (n ** 3))


def decode(record):
    n = record.find('0')
    if n < 0 or len(record) < 2 * n + 1:
        raise ValueError('invalid header')
    core = record[n + 1:2 * n + 1]
    suffix = record[2 * n + 1:]
    if any(bit not in '01' for bit in core):
        raise ValueError('invalid core')
    if len(suffix) != 1 << (n ** 3) or suffix.count('0') != len(suffix):
        raise ValueError('invalid padding')
    return core


def main():
    # Small framing tests use bit strings, not purported knot diagrams.
    for core in ('0', '1', '00', '01', '10', '11'):
        record = encode(core)
        assert decode(record) == core
        assert len(record) == 2 * len(core) + 1 + (1 << (len(core) ** 3))
        for bad in (record[:-1], record[:-1] + '1', record + '0'):
            try:
                decode(bad)
            except ValueError:
                continue
            raise AssertionError('malformed padding accepted')
    print('Framing: 6 round trips and 18 malformed-record rejections.')
    print('Exact length arithmetic; large padded records are not allocated.')
    for n in (8, 16, 32):
        framed = 2 * n + 1
        padding = 1 << (n ** 3)
        padded = framed + padding
        ratio = padding // framed
        if n == 8:
            assert padding > 10 ** 152 * framed
        # Example exponent coefficient. For arbitrary C >= 1, the same
        # inequality follows from ceil(C) * n^3 >= C * n^2.
        assert (1 << (7 * n * n)) <= padded ** 7
        print(f'n={n}: unpadded frame={framed} bits, suffix=2^{n ** 3} bits, '
              f'floor(suffix/frame) >= 2^{ratio.bit_length() - 1}; '
              f'2^{7 * n * n} <= padded_length^7')
    print('General bound: for n >= 1 and C >= 1, '
          '2^(C*n^2) <= padded_length^ceil(C).')
    print('Writing the padded input takes at least 2^(n^3) bit writes, '
          'so conversion is not polynomial in the original input length.')


if __name__ == '__main__':
    main()
