from collections import Counter
from itertools import combinations, permutations


def shuffle_degree_three():
    terms = {d: Counter() for d in ((), (1,), (2,), (1, 2))}
    for north in combinations(range(6), 3):
        x = y = 0
        cols = []
        for step in range(6):
            if step in north:
                cols.append(x)
                y += 1
            else:
                x += 1
            if x > y:
                break
        else:
            area_word = [i - cols[i] for i in range(3)]
            for labels in permutations((1, 2, 3)):
                if any(cols[i] == cols[i + 1] and labels[i] > labels[i + 1]
                       for i in range(2)):
                    continue
                dinv = sum(
                    (area_word[i] == area_word[j] and labels[i] < labels[j])
                    or (area_word[i] == area_word[j] + 1 and labels[i] > labels[j])
                    for i, j in combinations(range(3), 2)
                )
                order = sorted(range(3), key=lambda i: (area_word[i], i), reverse=True)
                pos = {labels[i]: k for k, i in enumerate(order)}
                desc = tuple(k for k in (1, 2) if pos[k] > pos[k + 1])
                terms[desc][dinv, sum(area_word)] += 1
    assert sum(sum(c.values()) for c in terms.values()) == 16
    assert terms[(1,)] == terms[(2,)]
    return {'3': terms[()], '21': terms[(1,)], '111': terms[(1, 2)]}


def specialize(poly, keep):
    out = Counter()
    for exponents, coefficient in poly.items():
        out[exponents[keep]] += coefficient
    return out


def value(poly, q, t):
    return sum(c * q**a * t**b for (a, b), c in poly.items())


true = shuffle_degree_three()
assert true == {
    '3': Counter({(0, 0): 1}),
    '21': Counter({(1, 0): 1, (0, 1): 1, (2, 0): 1, (1, 1): 1, (0, 2): 1}),
    '111': Counter({(3, 0): 1, (2, 1): 1, (1, 2): 1, (0, 3): 1, (1, 1): 1}),
}
false = {shape: poly.copy() for shape, poly in true.items()}
for a, b in ((1, 0), (0, 1)):
    del false['21'][a, b]
false['21'][0, 0] += 1
false['21'][1, 1] += 1
for poly in false.values():
    assert all(c > 0 and poly[b, a] == c for (a, b), c in poly.items())
for keep, name in ((0, 't=1'), (1, 'q=1')):
    lhs = {shape: specialize(poly, keep) for shape, poly in true.items()}
    rhs = {shape: specialize(poly, keep) for shape, poly in false.items()}
    assert lhs == rhs
    print(f'{name}: all Schur coefficients agree exactly; s_21 coefficients in ascending degree: {[lhs["21"][i] for i in range(3)]}')
q, t = 2, 3
u, v = value(true['21'], q, t), value(false['21'], q, t)
assert (u, v) == (24, 26)
print(f'q={q}, t={t}: true s_21 coefficient={u}, counterfeit={v}, gap={v-u}')
dims = {'3': 10, '21': 8, '111': 1}
full = [sum(dims[s] * value(poly, q, t) for s, poly in table.items())
        for table in (true, false)]
assert full == [273, 289]
print(f'At x=(1,1,1,0,...): true={full[0]}, counterfeit={full[1]}')
