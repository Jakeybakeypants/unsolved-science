from collections import Counter


def main():
    # The two sets have unit intervals starting at 0 and 2.
    # Test the periodic translations 4Z + {0, 1} exactly.
    starts = (0, 2)
    period = 4
    shifts = (0, 1)
    cells = Counter((a + t) % period for a in starts for t in shifts)
    assert [cells[r] for r in range(period)] == [1, 1, 1, 1]

    # For frequency n + k/4, the phase on the second interval
    # relative to the first is (-1)**k, independently of n.
    channels = [(1, (-1)**k) for k in range(2)]
    gram = [[sum(a*b for a, b in zip(u, v)) for v in channels] for u in channels]
    assert gram == [[2, 0], [0, 2]]
    print('Exact spectral channel Gram:', gram)
    print('Both sets have spectrum Z union (Z + 1/4): the two independent channels each carry a shifted Fourier basis.')
    print('Open set: coverage is exactly one on all 4 open unit cells per period and zero at all 4 integer boundary residues.')

    scale = 16
    periods = 32
    counts = {'open': Counter(), 'half-open': Counter()}
    for numerator in range(periods * period * scale):
        integer, remainder = divmod(numerator, scale)
        multiplicity = cells[integer % period]
        counts['half-open'][multiplicity] += 1
        counts['open'][multiplicity if remainder else 0] += 1
    assert counts['half-open'] == {1: 2048}
    assert counts['open'] == {0: 128, 1: 1920}
    for kind, tally in counts.items():
        print(f'{kind}: {tally[0]} uncovered, {tally[1]} covered once, {sum(v for k, v in tally.items() if k > 1)} multiply covered grid points')

    # This obstruction holds for arbitrary translations, not just the periodic witness.
    print('Universal pointwise obstruction: normalize any chosen translate to contain (0, 1).')
    print('Its missing endpoint 0 cannot be covered by another open translate without that translate overlapping (0, 1).')
    print('Verdict for the open set: spectral and tiles almost everywhere, but no exact pointwise translational partition exists.')


if __name__ == '__main__':
    main()
