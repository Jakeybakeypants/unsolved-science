from fractions import Fraction as F
from itertools import product

# D = Diurodrilus; L = Limnognathia; A = annelid comparator; O = outgroup.
# Synthetic models: an edge with attenuation q flips the state with probability (1-q)/2.
def quartet(left, right, tip_q):
    edges = [('u', 'v', F(1, 4))]
    edges += [('u', x, tip_q) for x in left]
    edges += [('v', x, tip_q) for x in right]
    result = {}
    for bits in product((0, 1), repeat=6):
        s = dict(zip('uvDLAO', bits))
        p = F(1, 2)
        for parent, child, q in edges:
            p *= (1 + q if s[parent] == s[child] else 1 - q) / 2
        key = bits[2:]
        result[key] = result.get(key, F(0)) + p
    assert sum(result.values()) == 1
    return result


def marginal(dist, i, j):
    return {xy: sum(p for k, p in dist.items() if (k[i], k[j]) == xy)
            for xy in product((0, 1), repeat=2)}


annelid = quartet('DA', 'LO', F(1, 2))
alternative = quartet('DL', 'AO', F(1, 4))
dl_a = marginal(annelid, 0, 1)
dl_b = marginal(alternative, 0, 1)
assert dl_a == dl_b == {(0, 0): F(17, 64), (0, 1): F(15, 64), (1, 0): F(15, 64), (1, 1): F(17, 64)}
print('Competing quartet splits: DA|LO versus DL|AO')
for pattern in dl_a:
    ratio = dl_a[pattern] / dl_b[pattern]
    print(f'D,L={pattern}: P(DA|LO model)={dl_a[pattern]}, P(DL|AO model)={dl_b[pattern]}, likelihood ratio={ratio}')
print('The likelihood ratio is exactly 1 for every dataset of independent D,L characters: each factor is 1.')
da_a = sum(p for (d, a), p in marginal(annelid, 0, 2).items() if d == a)
da_b = sum(p for (d, a), p in marginal(alternative, 0, 2).items() if d == a)
assert (da_a, da_b) == (F(5, 8), F(65, 128))
print(f'With annelid comparator: P(D=A)={da_a} versus {da_b}; difference={da_a-da_b}')
