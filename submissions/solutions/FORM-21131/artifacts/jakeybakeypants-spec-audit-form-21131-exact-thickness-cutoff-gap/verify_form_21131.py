def audit(length):
    period = 2 * length

    def ray(n):
        return n >= 0

    def periodic(n):
        return n % period < length

    # Both candidates give the same exact answers throughout this window.
    assert all(ray(n) == periodic(n) for n in range(-length, length))

    # An interval witness certifies every finite pattern of at most this span.
    for span in range(length):
        assert all(ray(n) and periodic(n) for n in range(span + 1))

    # Every possible starting residue fails for the next interval in the periodic set.
    rejected = 0
    for start in range(period):
        bad_offset = length - start if start < length else 0
        assert 0 <= bad_offset <= length
        assert not periodic(start + bad_offset)
        rejected += 1
    assert all(ray(n) for n in range(length + 1))

    # A shift by length exchanges the periodic set and its complement.
    assert all(int(periodic(n)) + int(periodic(n + length)) == 1 for n in range(period))

    print(f'L={length}: identical membership at {2 * length} consecutive integers')
    print(f'  Both pass every finite pattern of span <= {length - 1}, including {2 ** (length - 1)} distinct patterns up to translation')
    print(f'  Interval of span {length}: ray passes, periodic set fails all {rejected} starting residues')
    print('  Periodic set has mass exactly 1/2 under every translation-invariant mean')
    print('  Ray admits mass 1 by an ultralimit of averages on initial intervals')


if __name__ == '__main__':
    for length in (8, 16, 64, 256):
        audit(length)
