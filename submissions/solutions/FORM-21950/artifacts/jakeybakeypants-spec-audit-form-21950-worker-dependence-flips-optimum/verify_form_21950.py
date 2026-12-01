from fractions import Fraction as F
from itertools import combinations, product

BITS = tuple(product((0, 1), repeat=3))
COST = F(1, 16)


def correctness_law(sign):
    return {x: 3 ** sum(x) + sign * (-1) ** sum(x) for x in BITS}


def marginal(law, indices, values):
    return F(sum(w for x, w in law.items()
                 if tuple(x[i] for i in indices) == values), 64)


def worlds(law):
    return [(truth, tuple(truth if bit else 1 - truth for bit in x), w)
            for truth in (0, 1) for x, w in law.items() if w]


def action_values(rows, remaining):
    mass = sum(w for _, _, w in rows)
    if not mass:
        return {'stop': F(0)}
    values = {'stop': F(max(sum(w for t, _, w in rows if t == guess)
                            for guess in (0, 1)))}
    for i in remaining:
        rest = tuple(j for j in remaining if j != i)
        values[f'query {i + 1}'] = -COST * mass + sum(
            max(action_values([row for row in rows if row[1][i] == answer],
                              rest).values()) for answer in (0, 1))
    return values


def one_then_stop(rows):
    return -COST + F(sum(
        max(sum(w for t, a, w in rows if a[0] == answer and t == guess)
            for guess in (0, 1)) for answer in (0, 1)), 128)


def query_third_on_disagreement(rows):
    correct = sum(w for t, a, w in rows if int(sum(a) >= 2) == t)
    queries = sum(w * (2 + (a[0] != a[1])) for _, a, w in rows)
    return F(correct, 128) - COST * F(queries, 128)


def main():
    laws = {sign: correctness_law(sign) for sign in (-1, 1)}
    for law in laws.values():
        assert min(law.values()) >= 0 and sum(law.values()) == 64
        for i in range(3):
            assert marginal(law, (i,), (1,)) == F(3, 4)
        for indices in combinations(range(3), 2):
            for pair in product((0, 1), repeat=2):
                assert marginal(law, indices, pair) == F(3 ** sum(pair), 16)
    print('Both models: worker accuracy 3/4; pair probabilities 1/16, 3/16, 3/16, 9/16; query cost 1/16.')
    for sign, law in laws.items():
        rows = worlds(law)
        majority = F(sum(w for x, w in law.items() if sum(x) >= 2), 64)
        one = one_then_stop(rows)
        adaptive = query_third_on_disagreement(rows)
        optimum = max(action_values(rows, (0, 1, 2)).values()) / 128
        expected = (F(13, 16), F(11, 16), F(85, 128)) if sign == -1 else (F(7, 8), F(93, 128), F(93, 128))
        assert (majority, optimum, adaptive) == expected
        assert one == F(11, 16)
        print(f'Model {sign:+}: majority accuracy={majority}; one then stop={one}; query third on disagreement={adaptive}; exact adaptive optimum={optimum}')
        for answer in (0, 1):
            branch = [row for row in rows if row[1][0] == answer]
            values = action_values(branch, (1, 2))
            mass = sum(w for _, _, w in branch)
            stop = values['stop'] / mass
            query = max(values['query 2'], values['query 3']) / mass
            assert query != stop and (query > stop) == (sign == 1)
            print(f'  First answer {answer}: stop={stop}; query again={query}; best={"query" if query > stop else "stop"}')


if __name__ == '__main__':
    main()
