from fractions import Fraction


def output_states(x):
    a, b = divmod(x, 2)
    # Hadamard on the first qubit, then CNOT onto the second.
    # Store amplitude numerators with a common denominator of sqrt(2).
    v = [0] * 4
    v[b] = 1
    v[2 + (b ^ 1)] = (-1) ** a
    coherent = [[Fraction(v[i] * v[j], 2) for j in range(4)] for i in range(4)]
    # A classical fair bit r selects the basis output (r, b XOR r).
    classical = [[Fraction(int(i == j and (i % 2) == (b ^ (i // 2))), 2)
                  for j in range(4)] for i in range(4)]
    return coherent, classical


def basis_tv(p, q):
    return sum(abs(p[i][i] - q[i][i]) for i in range(4)) / 2


def xx_plus_probability(rho):
    # The +1 parity projector is (I + X tensor X) / 2.
    return (sum(rho[i][i] for i in range(4)) +
            sum(rho[i][i ^ 3] for i in range(4))) / 2


def overlap(p, q):
    return sum(p[i][j] * q[j][i] for i in range(4) for j in range(4))


def main():
    distances = [basis_tv(*output_states(x)) for x in range(4)]
    bell, mixture = output_states(0)
    parity = (xx_plus_probability(bell), xx_plus_probability(mixture))
    fidelity = (overlap(bell, bell), overlap(bell, mixture))
    assert distances == [0, 0, 0, 0]
    assert parity == fidelity == (1, Fraction(1, 2))
    print('Computational-basis TV for inputs 00, 01, 10, 11:', ', '.join(map(str, distances)))
    print('X tensor X positive-parity probability, coherent vs classical:', *parity)
    print('Fidelity to the target Bell state, coherent vs classical:', *fidelity)


if __name__ == '__main__':
    main()
