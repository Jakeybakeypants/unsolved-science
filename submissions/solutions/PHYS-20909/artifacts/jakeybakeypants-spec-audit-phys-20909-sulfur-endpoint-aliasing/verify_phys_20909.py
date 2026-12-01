def endpoints(sulfate, sulfite, thiosulfate):
    return (sulfate + sulfite + 2 * thiosulfate, 2 * sulfite + 8 * thiosulfate)


def determinant(rows):
    (a, b, c), (d, e, f), (g, h, i) = rows
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def main():
    # Species concentrations are in mM. Complete oxidation to sulfate
    # measures total sulfur and, if quantified, net electron equivalents.
    a = (2, 16, 1)
    b = (8, 4, 4)
    null_direction = tuple(y - x for x, y in zip(a, b))
    assert endpoints(*null_direction) == (0, 0)
    assert endpoints(*a) == endpoints(*b) == (20, 40)
    # Even a dilution series of both endpoints cannot discriminate the pair.
    for divisor in (1, 2, 4, 8, 16):
        diluted_a = tuple(x / divisor for x in a)
        diluted_b = tuple(x / divisor for x in b)
        assert endpoints(*diluted_a) == endpoints(*diluted_b)
        print(f'Dilution 1/{divisor}: indistinguishable endpoints {endpoints(*diluted_a)}')
    gap = abs(a[1] - b[1])
    assert gap == 12
    print(f'True sulfite: {a[1]} versus {b[1]} mM; a shared estimate must err by at least {gap / 2:g} mM on one mixture')
    det = determinant(((1, 1, 2), (0, 2, 8), (1, 0, 0)))
    assert det == 4 and a[0] != b[0]
    print(f'Native sulfate resolves the ambiguity: {a[0]} versus {b[0]} mM; augmented determinant = {det}')


if __name__ == '__main__':
    main()
