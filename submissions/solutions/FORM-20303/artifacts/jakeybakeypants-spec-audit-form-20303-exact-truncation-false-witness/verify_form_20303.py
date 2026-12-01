def shift(vector, cutoff=None):
    return {j + 1: value for j, value in vector.items()
            if cutoff is None or j + 1 <= cutoff}


def invariance_residual_sq(image, line_index):
    return sum(value * value for j, value in image.items() if j != line_index)


def main():
    print('Exact integer checks for the unilateral shift S on square-summable sequences')
    print('Candidate: span(e_n); finite operator: first n coordinates of S')
    print('n | compressed invariance residual squared | full invariance residual squared')
    for n in (2, 8, 64, 256, 1024):
        witness = {n: 1}
        assert 0 < len(witness) < n
        compressed = invariance_residual_sq(shift(witness, cutoff=n), n)
        full = invariance_residual_sq(shift(witness), n)
        assert (compressed, full) == (0, 1)
        print(f'{n:4d} | {compressed:39d} | {full:32d}')
    print('For every n >= 2, compression discards S(e_n) = e_(n+1).')
    print('The line has dimension one at every cutoff, but every full-space witness fails.')


if __name__ == '__main__':
    main()
