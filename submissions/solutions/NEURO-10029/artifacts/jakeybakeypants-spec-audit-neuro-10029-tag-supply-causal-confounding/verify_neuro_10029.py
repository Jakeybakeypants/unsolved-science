from itertools import product


def late_response(role, strong, weak, x_source, x_receiver):
    if role == 'tag':
        supply = strong
        tags = (strong * x_source, weak * x_receiver, 0)
    elif role == 'supply':
        supply = strong * x_source
        tags = (strong, weak, 0)
    else:
        raise ValueError(role)
    return tuple(supply * tag for tag in tags)


protocols = list(product((0, 1), repeat=3))
mismatches = 0
for strong, weak, x in protocols:
    tag = late_response('tag', strong, weak, x, x)
    supply = late_response('supply', strong, weak, x, x)
    mismatches += sum(a != b for a, b in zip(tag, supply))
print(f'Global perturbation: {mismatches}/{3 * len(protocols)} mismatched readouts')
assert mismatches == 0

for role in ('tag', 'supply'):
    weak_readouts = [late_response(role, 1, 1, x, x)[1] for x in (1, 0, 1)]
    print(f'{role}: weak-input readout for intact, depleted, restored = {weak_readouts}')
    assert weak_readouts == [1, 0, 1]

tag = late_response('tag', 1, 1, 1, 0)
supply = late_response('supply', 1, 1, 1, 0)
assert tag == (1, 0, 0) and supply == (1, 1, 0)
print(f'Weak-input-only depletion: tag model={tag}, supply model={supply}; weak-input gap={abs(tag[1] - supply[1])}')
