"""Exact counterexample to deciding norm convergence from a finite prefix."""


def finite_support_size(index, cutoff, stays_constant):
    # The vector has this many leading ones, followed by infinitely many zeros.
    return min(index, cutoff) if stays_constant else index


def sup_norm_distance(left_size, right_size):
    return int(left_size != right_size)


def main():
    # Both sequences lie in real c0 with coordinatewise order and the sup norm.
    for cutoff in (1, 16, 1024, 16384):
        prefix_error = max(
            sup_norm_distance(
                finite_support_size(index, cutoff, True),
                finite_support_size(index, cutoff, False),
            )
            for index in range(1, cutoff + 1)
        )
        assert prefix_error == 0
        assert finite_support_size(1, cutoff, True) == 1
        assert finite_support_size(1, cutoff, False) == 1
        print(f'Prefix length {cutoff}: exact discrepancy = {prefix_error}')
        for index in (cutoff, cutoff + 100, cutoff + 1000000):
            constant_step = sup_norm_distance(
                finite_support_size(index, cutoff, True),
                finite_support_size(index + 1, cutoff, True),
            )
            growing_step = sup_norm_distance(
                finite_support_size(index, cutoff, False),
                finite_support_size(index + 1, cutoff, False),
            )
            assert (constant_step, growing_step) == (0, 1)
            print(f'  n = {index}: consecutive distances = {constant_step}, {growing_step}')
    print('Both sequences are increasing and every term has norm 1.')
    print('For all n at or beyond the cutoff the first sequence is constant.')
    print('For every n the second sequence gains one coordinate of size 1, so it is not Cauchy.')


if __name__ == '__main__':
    main()
