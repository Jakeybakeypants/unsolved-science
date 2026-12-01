from fractions import Fraction as F
from itertools import product

# X: reflux event in a prespecified exposure window.
# Y: chest pain in the subsequent outcome window.
# These are synthetic population models, not clinical estimates.

def bernoulli(p, value):
    return p if value else 1 - p


def direct_risk(x):
    return F(4, 5) if x else F(1, 5)


def reflux_given_u(u):
    return F(9, 10) if u else F(1, 10)


def pain_given_u(u):
    return F(7, 8) if u else F(1, 8)


def predictive_metrics(table):
    score = {x: table[x, 1] / (table[x, 0] + table[x, 1]) for x in (0, 1)}
    brier = sum(mass * (score[x] - y) ** 2 for (x, y), mass in table.items())
    pos = sum(table[x, 1] for x in (0, 1))
    neg = sum(table[x, 0] for x in (0, 1))
    auc = F(0)
    for a, b in product((0, 1), repeat=2):
        credit = F(1) if score[a] > score[b] else F(1, 2) if score[a] == score[b] else F(0)
        auc += table[a, 1] * table[b, 0] * credit / (pos * neg)
    return auc, brier


def main():
    cells = list(product((0, 1), repeat=2))
    direct = {(x, y): F(1, 2) * bernoulli(direct_risk(x), y) for x, y in cells}
    confounded = {(x, y): sum(F(1, 2) * bernoulli(reflux_given_u(u), x) * bernoulli(pain_given_u(u), y) for u in (0, 1)) for x, y in cells}
    assert sum(direct.values()) == sum(confounded.values()) == 1
    assert min(direct.values()) > 0
    tv = sum(abs(direct[cell] - confounded[cell]) for cell in cells) / 2
    assert tv == 0
    print('Rows (reflux, pain): direct and confounded probability')
    for cell in cells:
        print(cell, direct[cell], confounded[cell])
    print(f'Observational total variation distance: {tv}')
    for label, table in [('Direct', direct), ('Confounded', confounded)]:
        auc, brier = predictive_metrics(table)
        assert (auc, brier) == (F(4, 5), F(4, 25))
        print(f'{label} population AUROC={float(auc):.2f}, Brier={float(brier):.2f}')

    # Setting X leaves the latent cause distribution unchanged.
    direct_do = tuple(direct_risk(x) for x in (0, 1))
    confounded_do = tuple(sum(F(1, 2) * pain_given_u(u) for u in (0, 1)) for x in (0, 1))
    direct_rd = direct_do[1] - direct_do[0]
    confounded_rd = confounded_do[1] - confounded_do[0]
    assert (direct_rd, confounded_rd) == (F(3, 5), F(0))
    for label, risks, rd in [('Direct', direct_do, direct_rd), ('Confounded', confounded_do, confounded_rd)]:
        print(f'{label} P(pain | do(no reflux))={risks[0]}, P(pain | do(reflux))={risks[1]}, risk difference={100 * float(rd):.0f} percentage points')
    print('Identical observational evidence, different causal conclusions.')


if __name__ == '__main__':
    main()
