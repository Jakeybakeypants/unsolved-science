from collections import Counter
from itertools import combinations


def rooted_trees(leaves):
    if len(leaves) == 1:
        yield leaves[0]
        return
    first, *rest = leaves
    for size in range(len(rest)):
        for subset in combinations(rest, size):
            left = (first,) + subset
            right = tuple(leaf for leaf in rest if leaf not in subset)
            for a in rooted_trees(left):
                for b in rooted_trees(right):
                    yield (a, b)


def has_pa_cherry(tree):
    if isinstance(tree, str):
        return False
    a, b = tree
    return (a, b) in (('P', 'A'), ('A', 'P')) or has_pa_cherry(a) or has_pa_cherry(b)


# P: Pentastomida; A: Argulidae; C: another crustacean lineage;
# N: a noncrustacean panarthropod lineage.
trees = list(rooted_trees(('P', 'A', 'C', 'N')))
counts = Counter((has_pa_cherry(tree), 'P' in tree) for tree in trees)
assert len(trees) == 15
assert counts[True, False] == 3
assert counts[False, True] == 3
assert counts[False, False] == 9
assert counts[True, True] == 0
print(f'Rooted binary topologies: {len(trees)}')
print(f'Argulidae sister only: {counts[True, False]}; root-split Pentastomida only: {counts[False, True]}; neither: {counts[False, False]}; both: {counts[True, True]}')
print(f'Neither alternative: {counts[False, False]}/{len(trees)} = {counts[False, False]/len(trees):.0%} of topologies (not a probability estimate).')

# Synthetic ages in Ma; the cutoff is illustrative, not specified by BIO-10073.
chronogram = (('P', 'A'), ('C', 'N'))
root_age, pa_age, cn_age, cutoff = 550, 480, 490, 450
assert 0 < pa_age < root_age and 0 < cn_age < root_age
assert has_pa_cherry(chronogram) and pa_age >= cutoff
print(f'Chronogram ((P,A),(C,N)): root {root_age} Ma, P-A split {pa_age} Ma, C-N split {cn_age} Ma.')
print(f'Argulidae is the sister group and the Pentastomida stem age exceeds the illustrative cutoff by {pa_age - cutoff} Ma.')
