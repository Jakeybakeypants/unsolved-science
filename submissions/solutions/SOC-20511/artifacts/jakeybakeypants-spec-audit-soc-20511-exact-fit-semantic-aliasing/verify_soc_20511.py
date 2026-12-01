from fractions import Fraction
from itertools import product


def truth(content, x, z, b):
    return int((x if content == 'X' else z) == b)


def outcome(content, x, z, b, commit):
    return truth(content, x, z, b) if commit else 0


def disagreement(left, right):
    assert len(left) == len(right) and left
    return Fraction(sum(a != b for a, b in zip(left, right)), len(left))


rows = list(product((0, 1), repeat=3))
# Every state and token occurs. The logger commits only when the cues agree.
log = [(x, z, b, int(x == z), outcome('X', x, z, b, x == z))
       for x, z, b in rows]
recorded = [y for x, z, b, commit, y in log]
loss = {c: disagreement(recorded, [outcome(c, x, z, b, commit)
                                 for x, z, b, commit, y in log])
        for c in ('X', 'Z')}
truth_gap = disagreement([truth('X', *row) for row in rows],
                         [truth('Z', *row) for row in rows])
forced = {c: [outcome(c, *row, True) for row in rows] for c in ('X', 'Z')}
forced_gap = disagreement(forced['X'], forced['Z'])
mean = {c: Fraction(sum(ys), len(ys)) for c, ys in forced.items()}
probe = [(x, z, b) for x, z, b in rows if x != z and b == x]
probe_rate = {c: Fraction(sum(outcome(c, *row, True) for row in probe), len(probe))
              for c in ('X', 'Z')}
assert loss['X'] == loss['Z'] == 0
assert truth_gap == forced_gap == Fraction(1, 2)
assert mean['X'] == mean['Z'] == Fraction(1, 2)
assert probe_rate['X'] == 1 and probe_rate['Z'] == 0
print(f'Exact logged prediction error on {len(log)} rows: X={loss["X"]}, Z={loss["Z"]}')
print(f'Truth-condition disagreement: {truth_gap}')
print(f'Forced-commit outcome disagreement: {forced_gap}')
print(f'Pooled forced-commit success: X={mean["X"]}, Z={mean["Z"]}')
print(f'Forced-commit success on the separating stratum: X={probe_rate["X"]}, Z={probe_rate["Z"]}')
