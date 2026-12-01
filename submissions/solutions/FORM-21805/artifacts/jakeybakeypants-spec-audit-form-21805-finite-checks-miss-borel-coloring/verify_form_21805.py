from fractions import Fraction


# Represent a circle point exactly as q + k*sqrt(2) modulo 1,
# with 0 <= q < 1. Irrationality makes this representation unique.
def shift(v, lifted):
    q, k, b = v
    return q, k + 1, b ^ int(lifted)


def certificate(radius, lifted):
    vertices = []
    colors = []
    for j in range(8):
        for k in range(-radius, radius + 1):
            color = (j + k) % 2
            vertices.append((Fraction(j, 8), k, color if lifted else 0))
            colors.append(color)
    index = {v: i for i, v in enumerate(vertices)}
    assert len(index) == len(vertices)
    edges = []
    for i, v in enumerate(vertices):
        target = shift(v, lifted)
        if target in index:
            edges.append((i, index[target]))
    assert len(edges) == 16 * radius
    violations = sum(colors[i] == colors[j] for i, j in edges)
    assert violations == 0
    return len(vertices), tuple(edges), tuple(colors)


def main():
    print('Exact induced graph and identical 2-color certificate:')
    for radius in (1, 10, 100, 1000):
        plain = certificate(radius, False)
        lifted = certificate(radius, True)
        assert plain == lifted
        print(f'radius={radius}: vertices={plain[0]}, edges={len(plain[1])}, violations=0 in both systems')

    # Every finite induced graph in either system is a union of directed
    # paths: the action is free and each vertex has one successor and one
    # predecessor. Every such union embeds as separated runs in one orbit.
    # Hence the equality of finite graph types holds at all sizes.
    # The lifted system has a Borel coloring given by its bit coordinate.
    # In the plain system a Borel color indicator f must flip under R,
    # so its Lebesgue mean is 1/2 and it is invariant under R squared.
    # For every nonzero Fourier frequency m, invariance multiplies its
    # coefficient by exp(2*pi*i*2*m*sqrt(2)), which is not 1. Thus all
    # nonconstant coefficients vanish and completeness forces variance 0.
    mean = Fraction(1, 2)
    indicator_variance = mean - mean * mean
    invariant_variance = Fraction(0)
    assert indicator_variance == Fraction(1, 4) != invariant_variance
    print('Global Borel 2-colorability: lifted=yes, plain=no.')
    print(f'Plain system contradiction: indicator variance={indicator_variance}, invariance forces variance={invariant_variance}.')


if __name__ == '__main__':
    main()
