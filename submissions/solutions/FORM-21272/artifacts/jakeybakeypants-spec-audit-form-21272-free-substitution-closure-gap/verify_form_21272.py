def substitution_cost(left, right):
    free_pairs = {frozenset(('A', 'B')), frozenset(('B', 'C'))}
    return int(left != right and frozenset((left, right)) not in free_pairs)


def alignment_cost(source, target):
    previous = list(range(len(target) + 1))
    for source_index, left in enumerate(source, start=1):
        current = [source_index]
        for target_index, right in enumerate(target, start=1):
            current.append(min(
                previous[target_index] + 1,
                current[-1] + 1,
                previous[target_index - 1] + substitution_cost(left, right),
            ))
        previous = current
    return previous[-1]


def script_witness(source, intermediate, target):
    assert len(source) == len(intermediate) == len(target)
    state = list(source)
    total = 0
    for stage in (intermediate, target):
        for index, replacement in enumerate(stage):
            total += substitution_cost(state[index], replacement)
            state[index] = replacement
    assert ''.join(state) == target
    return total


if __name__ == '__main__':
    for length in (1, 8, 32):
        source, intermediate, target = (symbol * length for symbol in 'ABC')
        columns = alignment_cost(source, target)
        edits = script_witness(source, intermediate, target)
        # All operation costs are nonnegative, so the zero-cost witness is optimal.
        assert columns == length and edits == 0
        print(f'n={length}: exact alignment optimum={columns}, exact edit-script optimum={edits}, gap={columns - edits}')
