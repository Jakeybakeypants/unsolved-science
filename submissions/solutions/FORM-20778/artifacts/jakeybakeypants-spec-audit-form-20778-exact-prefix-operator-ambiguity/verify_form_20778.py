from fractions import Fraction


def symbol_coefficient(j, cutoff, tail):
    return int(j == 1 or (tail and j > cutoff))


def entry(m, k, cutoff, tail):
    # Coefficient of z**m in the integral of z**k times g prime.
    if m <= k:
        return Fraction(0)
    j = m - k
    return Fraction(j * symbol_coefficient(j, cutoff, tail), m)


for cutoff in (8, 32, 128):
    # Input degrees above cutoff contribute nothing to these output rows.
    pairs = [(m, k) for m in range(cutoff + 1) for k in range(cutoff + 1)]
    baseline = [entry(m, k, cutoff, False) for m, k in pairs]
    challenger = [entry(m, k, cutoff, True) for m, k in pairs]
    assert baseline == challenger
    assert entry(1, 0, cutoff, False) == 1
    assert entry(cutoff + 1, 0, cutoff, False) == 0
    assert entry(cutoff + 1, 0, cutoff, True) == 1
    print(f'cutoff={cutoff}: all {len(pairs)} matrix entries match exactly for every input jet')
    for extra in (1, 64, 4096):
        degree = cutoff + extra
        base_sq = sum(symbol_coefficient(j, cutoff, False)**2 for j in range(degree + 1))
        tail_sq = sum(symbol_coefficient(j, cutoff, True)**2 for j in range(degree + 1))
        assert base_sq == 1 and tail_sq == 1 + extra
        print(f'  unit input f=1, output through degree {degree}: squared H2 norms {base_sq} vs {tail_sq}')

print('For g=z, input coefficient a_k becomes output coefficient a_k/(k+1), so the operator norm is exactly 1.')
print('For g=z+z**(cutoff+1)/(1-z), the squared output norm on f=1 grows as 1+extra without bound, so the output is not in H2.')
