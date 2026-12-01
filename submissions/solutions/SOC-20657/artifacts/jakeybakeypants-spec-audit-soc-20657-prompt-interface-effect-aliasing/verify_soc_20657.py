from fractions import Fraction

N = 160
# Keys are (prompt, interface): 0 is baseline and 1 is revised.
# Each threshold specifies how many of the N learner ranks meet
# the same binary rubric in that condition.
worlds = {
    'A': {(0, 0): 60, (1, 0): 100, (0, 1): 60, (1, 1): 100},
    'B': {(0, 0): 60, (1, 0): 20, (0, 1): 140, (1, 1): 100},
}
observed_cells = ((0, 0), (1, 1))


def observed_records(table):
    return tuple((prompt, interface, rank, int(rank < table[prompt, interface]))
                 for prompt, interface in observed_cells for rank in range(N))


records = {name: observed_records(table) for name, table in worlds.items()}
assert records['A'] == records['B']
print(f'Identical observed records: {len(records["A"])}')
for name, table in worlds.items():
    baseline, revised = (Fraction(table[cell], N) for cell in observed_cells)
    bundle = revised - baseline
    prompt = Fraction(table[1, 1] - table[0, 1], N)
    print(f'World {name}: observed pass rates {float(baseline):.1%} and {float(revised):.1%}; '
          f'bundle gain {100 * float(bundle):+.1f} pp; '
          f'prompt effect at revised interface {100 * float(prompt):+.1f} pp')
    assert bundle == Fraction(1, 4)
    assert prompt == (Fraction(1, 4) if name == 'A' else Fraction(-1, 4))
print('Same observed data; fixed-interface prompt effects differ by 50 percentage points.')
