from fractions import Fraction


def main():
    samples = [Fraction(i, 1000) for i in range(1001)]
    left, right = max(zip(samples, samples[1:]), key=lambda pair: pair[1] - pair[0])
    midpoint = (left + right) / 2
    radius = (right - left) / 4
    offset = radius ** 2

    # A smooth trial expansion along one deformation direction.
    # With u = t - midpoint, the expansion is offset*u - u**3/3.
    def expansion_derivative(t):
        return offset - (t - midpoint) ** 2

    maximum_sample = max(map(expansion_derivative, samples))
    midpoint_value = expansion_derivative(midpoint)
    assert maximum_sample < 0 < midpoint_value
    print(f'All {len(samples)} exact sample checks pass; maximum derivative = {maximum_sample}')
    print(f'Exact universal sign check fails at t = {midpoint}; derivative = {midpoint_value}')
    print(f'Derivative is positive throughout ({midpoint - radius}, {midpoint + radius})')


if __name__ == '__main__':
    main()
