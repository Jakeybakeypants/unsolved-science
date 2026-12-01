from collections import Counter
from itertools import product


def joint(model, set_m=None):
    counts = Counter()
    for x, u, v in product(range(2), range(10), range(10)):
        natural_m = int(u < 2 + 6 * x)
        m = natural_m if set_m is None else set_m
        # Only the chain uses the value of the intermediate event.
        driver = m if model == 'chain' else int(u < 2 + 6 * x)
        y = int(v < 1 + 8 * driver)
        counts[x, m, y] += 1
    return counts


def risk(counts, x, m=None):
    selected = [(y, n) for (a, b, y), n in counts.items()
                if a == x and (m is None or b == m)]
    return sum(y * n for y, n in selected) / sum(n for y, n in selected)


chain = joint('chain')
parallel = joint('parallel')
assert chain == parallel and len(chain) == 8
print('Exact joint counts (X, M, Y), identical across models:', sorted(chain.items()))
print('Randomized upstream risks in both models:', [risk(chain, x) for x in range(2)])
print('Conditional endpoint risks at either X, comparing M=0 with M=1:',
      [risk(chain, 0, m) for m in range(2)])
for x in range(2):
    for model, expected in [('chain', 0.8), ('parallel', 0.0)]:
        r0, r1 = [risk(joint(model, set_m=m), x) for m in range(2)]
        effect = r1 - r0
        assert abs(effect - expected) < 1e-12
        print(f'{model}, X={x}: risks under setting M to 0 and 1 are {r0:.2f} and {r1:.2f}; causal risk difference {effect:+.2f}')
