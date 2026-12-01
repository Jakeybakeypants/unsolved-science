from fractions import Fraction as F

# U is an unmeasured baseline factor, A is high resource access,
# and Y is a favorable prespecified brain-development outcome.
p_u = (F(1, 2), F(1, 2))
p_a1 = (F(1, 10), F(9, 10))


def evaluate(p_y1):
    # Rows of p_y1 index U; columns index A.
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            joint[a, y] = sum(
                p_u[u]
                * (p_a1[u] if a else 1 - p_a1[u])
                * (p_y1[u][a] if y else 1 - p_y1[u][a])
                for u in (0, 1)
            )
    observed = tuple(joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1))
    intervened = tuple(sum(p_u[u] * p_y1[u][a] for u in (0, 1)) for a in (0, 1))
    brier = sum(p * (observed[a] - y) ** 2 for (a, y), p in joint.items())
    return joint, observed, intervened, brier


def main():
    benefit = evaluate(((F(3, 10), F(7, 10)), (F(3, 10), F(7, 10))))
    harm = evaluate(((F(9, 40), F(1, 40)), (F(39, 40), F(31, 40))))
    assert benefit[0] == harm[0]
    assert benefit[1] == harm[1] == (F(3, 10), F(7, 10))
    assert benefit[3] == harm[3] == F(21, 100)
    print('Identical exact observed joint table (rows A=0,1; columns Y=0,1):')
    for a in (0, 1):
        print(' '.join(str(benefit[0][a, y]) for y in (0, 1)))
    print(f'Both models: observed risk difference {float(benefit[1][1] - benefit[1][0]):+.2f}; optimal population Brier loss {float(benefit[3]):.2f}')
    for label, result, expected in (('Benefit model', benefit, F(2, 5)), ('Harm model', harm, -F(1, 5))):
        control, treated = result[2]
        assert treated - control == expected
        print(f'{label}: risks under do(A=0) and do(A=1) are {float(control):.2f} and {float(treated):.2f}; causal risk difference {float(treated - control):+.2f}')
    print('Exact observational equivalence leaves the intervention effects 0.60 apart.')


if __name__ == '__main__':
    main()
