from itertools import combinations

# Synthetic rooted tree, not an estimate of the actual insect phylogeny.
# A: outgroup; P: pterygote; T: Tricholepidion; L and S: reference silverfishes.
paths = {
    'A': ('root', 'A'),
    'P': ('root', 'dicondylia', 'P'),
    'T': ('root', 'dicondylia', 'inclusive', 'T'),
    'L': ('root', 'dicondylia', 'inclusive', 'reference', 'L'),
    'S': ('root', 'dicondylia', 'inclusive', 'reference', 'S'),
}

def descendants(node):
    return {tip for tip, path in paths.items() if node in path}

def distance(a, b):
    common = 0
    for x, y in zip(paths[a], paths[b]):
        if x != y:
            break
        common += 1
    return len(paths[a]) + len(paths[b]) - 2 * common

assert descendants('inclusive') == {'T', 'L', 'S'}
assert descendants('reference') == {'L', 'S'}
assert paths['T'][:-1] == paths['L'][:-2] == paths['S'][:-2]

pairs = list(combinations(sorted(paths), 2))
reports = []
for name, node in [('Inclusive Zygentoma', 'inclusive'), ('Restricted Zygentoma', 'reference')]:
    member = 'T' in descendants(node)
    distances = tuple(distance(a, b) for a, b in pairs)
    reports.append((member, distances))
    print(f'{name}: membership={member}, unit-edge tip distances={distances}')

max_delta = max(abs(a - b) for a, b in zip(reports[0][1], reports[1][1]))
assert reports[0][0] != reports[1][0] and max_delta == 0
print(f'Opposite membership verdicts on one rooted tree; {len(pairs)} tip-pair distances, maximum change = {max_delta}.')
