from fractions import Fraction as F
from itertools import product

BITS = (0, 1)
P_U = F(1, 2)
P_X1 = (F(1, 4), F(3, 4))


def bernoulli(value, p_one):
    return p_one if value else 1 - p_one


def certificate(p_y1):
    assert all(0 < p < 1 for row in p_y1 for p in row)
    joint = {
        (x, y): sum(
            P_U * bernoulli(x, P_X1[u]) * bernoulli(y, p_y1[x][u])
            for u in BITS
        )
        for x, y in product(BITS, repeat=2)
    }
    intervention = tuple(sum(P_U * p_y1[x][u] for u in BITS) for x in BITS)
    assert sum(joint.values()) == 1
    return joint, intervention, intervention[1] - intervention[0]


rates = ((F(3, 8), F(7, 8)), (F(1, 8), F(5, 8)))
complement = tuple(tuple(1 - p for p in row) for row in rates)
negative = certificate(rates)
positive = certificate(complement)
assert negative[0] == positive[0] == dict.fromkeys(product(BITS, repeat=2), F(1, 4))
assert negative[1] == (F(5, 8), F(3, 8))
assert positive[1] == (F(3, 8), F(5, 8))
assert negative[2] == -F(1, 4) and positive[2] == F(1, 4)
for name, (joint, intervention, effect) in (("A", negative), ("B", positive)):
    print(f"Model {name}: observed cells = {tuple(map(str, joint.values()))}")
    print(f"  P(Y=1 | do(X=0)) = {intervention[0]}, P(Y=1 | do(X=1)) = {intervention[1]}")
    print(f"  Exact causal risk difference = {effect}")
print(f"Observed total variation = {sum(abs(negative[0][k] - positive[0][k]) for k in negative[0]) / 2}")
print(f"Difference between certified causal effects = {positive[2] - negative[2]}")
print("This checks an exact counterexample to target identification, not acceptance by a deployed verifier.")
