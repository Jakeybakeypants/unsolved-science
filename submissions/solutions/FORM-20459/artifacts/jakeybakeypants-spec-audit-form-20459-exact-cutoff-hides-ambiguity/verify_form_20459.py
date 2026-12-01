def reachable_levels(blue_context, max_size):
    # States are isomorphism classes of triple graphs made of disjoint
    # correspondence-linked source and target node pairs. Source nodes
    # have one type; target nodes are blue or red. A state counts each type.
    # Both grammars can add a fresh blue pair without context. The variant
    # can also add a fresh red pair when it matches blue_context distinct
    # blue pairs, preserving the matched pairs. None denotes no red rule.
    levels = [{(0, 0)}]
    for _ in range(max_size):
        next_level = set()
        for blue, red in levels[-1]:
            next_level.add((blue + 1, red))
            if blue_context is not None and blue >= blue_context:
                next_level.add((blue, red + 1))
        levels.append(next_level)
    return levels


def audit(cutoff):
    baseline = reachable_levels(None, cutoff + 1)
    variant = reachable_levels(cutoff, cutoff + 1)
    # Each level has exactly one source isomorphism class. Its set of
    # states gives its complete set of target isomorphism classes.
    first_difference = next(n for n, (a, b) in enumerate(zip(baseline, variant)) if a != b)
    checked_pairs = sum(len(level) for level in baseline[:cutoff + 1])
    assert baseline[:cutoff + 1] == variant[:cutoff + 1]
    assert first_difference == cutoff + 1
    assert baseline[first_difference] == {(cutoff + 1, 0)}
    assert variant[first_difference] == {(cutoff + 1, 0), (cutoff, 1)}
    print(f'Cutoff {cutoff}: exactly equal on all {checked_pairs} in-scope source-target pairs')
    print(f'  First difference at source size {first_difference}: baseline has {len(baseline[first_difference])} target, variant has {len(variant[first_difference])} targets')
    print(f'  Variant target counts (blue, red): {sorted(variant[first_difference])}')


if __name__ == '__main__':
    for cutoff in (1, 8, 32, 128):
        audit(cutoff)
