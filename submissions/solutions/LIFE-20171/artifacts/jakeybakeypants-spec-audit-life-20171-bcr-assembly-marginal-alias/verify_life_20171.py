from collections import Counter
from fractions import Fraction

# Each unit has a binary BCR structural readout and a binary activation readout.
# Structural states: 0 = non-oligomeric, 1 = oligomeric.
# Rows contain: pre-stimulus state, post-stimulus state, unit count.
strata = [(0, 1, 1500), (1, 0, 1500), (1, 1, 6500), (0, 0, 500)]


def cohort(active_transition):
    return Counter({(pre, post, int((pre, post) == active_transition)): count
                    for pre, post, count in strata})


def marginal_tables(rows):
    transitions = Counter()
    activation = Counter()
    for (pre, post, active), count in rows.items():
        transitions[pre, post] += count
        activation[active] += count
    return transitions, activation


def active_change(rows):
    return Fraction(sum((post - pre) * count
                        for (pre, post, active), count in rows.items() if active),
                    sum(count for (pre, post, active), count in rows.items() if active))


assembly = cohort((0, 1))
disassembly = cohort((1, 0))
assert marginal_tables(assembly) == marginal_tables(disassembly)
transitions, activation = marginal_tables(assembly)
n = sum(activation.values())
pre_fraction = Fraction(sum(pre * count for (pre, post), count in transitions.items()), n)
post_fraction = Fraction(sum(post * count for (pre, post), count in transitions.items()), n)
activation_fraction = Fraction(activation[1], n)
a = active_change(assembly)
b = active_change(disassembly)
tv = Fraction(sum(abs(assembly[key] - disassembly[key])
                  for key in assembly.keys() | disassembly.keys()), 2 * n)
assert (pre_fraction, post_fraction, activation_fraction) == (Fraction(4, 5), Fraction(4, 5), Fraction(3, 20))
assert (a, b, tv) == (1, -1, Fraction(3, 10))
print(f'Both cohorts: n={n}, oligomeric pre={pre_fraction}, post={post_fraction}, activated={activation_fraction}')
print(f'Identical complete structural transition counts: {sorted(transitions.items())}')
print(f'Mean structural change among activated units: assembly={a:+d}, disassembly={b:+d}'.replace('unused', '') if False else f'Mean structural change among activated units: assembly={a}, disassembly={b}')
print(f'Full paired distributions differ by total variation {tv}; unlinked tables differ by zero.')
