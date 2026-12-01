from fractions import Fraction as Q


def main():
    grid = [Q(i, 1024) for i in range(1025)]
    left, right = grid[511:513]
    center = (left + right) / 2
    radius = (right - left) / 2

    def reference(x):
        return abs(x - center) / radius

    def candidate(x):
        return max(Q(1), reference(x))

    sample_errors = [abs(candidate(x) - reference(x)) for x in grid]
    # Both functions are affine between consecutive joint breakpoints.
    knots = [Q(0), left, center, right, Q(1)]
    global_error = max(abs(candidate(x) - reference(x)) for x in knots)
    assert max(sample_errors) == 0
    assert global_error == 1
    assert reference(center) == 0 and candidate(center) == 1
    print(f'Exact grid checker: {sample_errors.count(0)}/{len(grid)} equalities pass; maximum error = {max(sample_errors)}')
    print(f'Complete exact checker on [0, 1]: equality fails; maximum error = {global_error} at x = {center}')
    print(f'At the witness: reference = {reference(center)}, candidate = {candidate(center)}')


if __name__ == '__main__':
    main()
