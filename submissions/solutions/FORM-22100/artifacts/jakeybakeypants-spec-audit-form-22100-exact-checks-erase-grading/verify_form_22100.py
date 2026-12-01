from collections import Counter
from itertools import permutations


def forget_grading(character):
    return Counter({irrep: sum(poly.values()) for irrep, poly in character.items()})


# For n = k = 2 the generalized coinvariant quotient is
# Q[x1, x2] / (x1 + x2, x1*x2), or Q[x1] / (x1^2).
# In the basis (1, x1), the swap acts by +1 and -1, respectively.
identity = (1, 1)
swap = (1, -1)
reference = {'trivial': Counter(), 'sign': Counter()}
for degree, (id_trace, swap_trace) in enumerate(zip(identity, swap)):
    reference['trivial'][degree] = (id_trace + swap_trace) // 2
    reference['sign'][degree] = (id_trace - swap_trace) // 2

# Reverse the two graded pieces while retaining the same S2 action.
candidate = {
    irrep: Counter({1 - degree: count for degree, count in poly.items()})
    for irrep, poly in reference.items()
}
ordered_partitions = sum(1 for _ in permutations((1, 2)))
assert ordered_partitions == 2
assert forget_grading(reference) == forget_grading(candidate)
assert sum(forget_grading(candidate).values()) == ordered_partitions
assert all(sum(poly[d] for poly in reference.values()) ==
           sum(poly[d] for poly in candidate.values()) for d in (0, 1))
assert reference['trivial'][0] == 1 and candidate['trivial'][0] == 0
assert reference['sign'][0] == 0 and candidate['sign'][0] == 1
print('Exact ordered singleton partition count:', ordered_partitions)
print('Both ungraded characters: trivial multiplicity 1, sign multiplicity 1')
print('Both Hilbert series: 1 + q')
print('Reference graded Frobenius: s_(2) + q*s_(1,1)')
print('Candidate graded Frobenius: s_(1,1) + q*s_(2)')
print('Degree-zero transposition trace: reference +1, candidate -1')
