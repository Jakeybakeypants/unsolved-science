from fractions import Fraction as F
from itertools import product

BITS = (0, 1)


def bernoulli(value, probability):
    return probability if value else 1 - probability


def confounded_probability(u):
    return F(1 + 3 * u, 5)


def causal_risk(a):
    return F(8 + 9 * a, 25)


def confounded_risk(a):
    return sum(F(1, 2) * confounded_probability(u) for u in BITS)


def main():
    cells = tuple(product(BITS, repeat=2))
    causal = {(a, y): F(1, 2) * bernoulli(y, causal_risk(a)) for a, y in cells}
    confounded = {
        (a, y): sum(
            F(1, 2) * bernoulli(a, confounded_probability(u))
            * bernoulli(y, confounded_probability(u)) for u in BITS
        ) for a, y in cells
    }
    assert causal == confounded
    assert sum(causal.values()) == 1
    prevalence = sum(causal[a, 1] for a in BITS)
    predictor = {a: causal[a, 1] / (causal[a, 0] + causal[a, 1]) for a in BITS}
    baseline_brier = sum(causal[a, y] * (prevalence - y) ** 2 for a, y in cells)
    predictor_brier = sum(causal[a, y] * (predictor[a] - y) ** 2 for a, y in cells)
    causal_rd = causal_risk(1) - causal_risk(0)
    confounded_rd = confounded_risk(1) - confounded_risk(0)
    assert baseline_brier - predictor_brier == F(81, 2500)
    assert (causal_rd, confounded_rd) == (F(9, 25), F(0))
    print('Identical joint probabilities in both worlds, rows A=0,1 and columns Y=0,1:')
    for a in BITS:
        print(*(str(causal[a, y]) for y in BITS))
    print(f'Brier score in either world: prevalence baseline {float(baseline_brier):.4f}; antibody predictor {float(predictor_brier):.4f}')
    print(f'Brier improvement in either world: {float(baseline_brier - predictor_brier):.4f}')
    print(f'Interventional risk difference: causal world {float(causal_rd):.2f}; confounded world {float(confounded_rd):.2f}')


if __name__ == '__main__':
    main()
