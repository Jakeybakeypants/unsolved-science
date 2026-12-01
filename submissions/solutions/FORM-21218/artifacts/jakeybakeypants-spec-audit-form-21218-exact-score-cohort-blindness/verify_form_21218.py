from fractions import Fraction
from itertools import product


def encode(dna):
    return int(''.join('1' if base == 'C' else '0' for base in dna), 2)


def decode(code):
    return ''.join('C' if bit == '1' else 'A' for bit in format(code, '03b'))


def predict(code):
    return (code >> 1) & 1


def accuracy(rows, rule):
    return Fraction(sum(rule(code) == label for code, label in rows), len(rows))


sequences = [''.join(bases) for bases in product('AC', repeat=3)]
codes = [encode(dna) for dna in sequences]
assert len(set(codes)) == 8
assert [decode(code) for code in codes] == sequences

worlds = []
for flip_in_target in (0, 1):
    worlds.append([
        [(code, predict(code) ^ (cohort * flip_in_target))
         for code in codes if code >> 2 == cohort]
        for cohort in (0, 1)
    ])

stable, reversed_target = worlds
assert stable[0] == reversed_target[0]
assert [code for code, label in stable[1]] == [code for code, label in reversed_target[1]]
assert all(Fraction(sum(label for code, label in rows), len(rows)) == Fraction(1, 2)
           for world in worlds for rows in world)
observed = [accuracy(world[0], predict) for world in worlds]
target = [accuracy(world[1], predict) for world in worlds]
pooled = [accuracy(world[0] + world[1], predict) for world in worlds]
assert observed == [1, 1]
assert target == [1, 0]
assert pooled == [1, Fraction(1, 2)]

worst_case = []
for bits in product((0, 1), repeat=4):
    rule = dict(zip((code for code, label in stable[1]), bits)).__getitem__
    worst_case.append(min(accuracy(world[1], rule) for world in worlds))
assert max(worst_case) == Fraction(1, 2)
print(f'Exact labeled evaluation accuracy: stable={observed[0]}, reversed={observed[1]}')
print(f'Target cohort accuracy: stable={target[0]}, reversed={target[1]}')
print(f'Equal-cohort pooled accuracy: stable={pooled[0]}, reversed={pooled[1]}')
print(f'Best worst-case target accuracy across all {len(worst_case)} deterministic rules: {max(worst_case)}')
print('Both worlds have identical labeled evaluation data, identical target inputs, and 50% prevalence in each cohort.')
