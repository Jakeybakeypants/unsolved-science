from fractions import Fraction


def exact_information_density(block_length, noiseless_uses):
    # A deterministic channel copies the first noiseless_uses bits and
    # replaces every remaining bit with zero. The input is uniform.
    output_count = 1 << noiseless_uses
    preimages_per_output = 1 << (block_length - noiseless_uses)
    output_probability = Fraction(preimages_per_output, 1 << block_length)
    likelihood_ratio = Fraction(1, 1) / output_probability
    assert output_probability * output_count == 1
    assert likelihood_ratio == output_count
    # The ratio is an exact power of two, so its base-two log is an integer.
    density_bits = output_count.bit_length() - 1
    return Fraction(density_bits, block_length)


def main():
    cutoff = 64
    for n in range(1, cutoff + 1):
        # At every checked length both channels are the identical map y=x.
        assert exact_information_density(n, n) == 1
    print(f'Identical full channel laws for all {cutoff} checked block lengths')
    print('Normalized information density is exactly 1 bit per use on every checked block')
    for multiplier in (2, 10, 100, 1000):
        n = multiplier * cutoff
        identity = exact_information_density(n, n)
        truncated = exact_information_density(n, cutoff)
        assert identity == 1
        assert truncated == Fraction(1, multiplier)
        print(f'n={n}  identity={identity}  truncated={truncated} bits per use')
    # Both distributions are point masses. Beyond the cutoff their locations
    # are exactly 1 and cutoff/n, whose limits are 1 and 0 respectively.
    print('Exact spectral inf and sup rates (bits per use)')
    print('Identity (1, 1)  Truncated (0, 0)')
    print('The same construction works for any finite positive cutoff')


if __name__ == '__main__':
    main()
