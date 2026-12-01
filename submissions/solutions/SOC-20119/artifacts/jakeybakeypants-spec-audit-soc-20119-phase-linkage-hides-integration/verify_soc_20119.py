from itertools import product

# Rows are students; columns are project phases. Entries count substantive edits.
open_shared = ((1, 1, 0, 0), (0, 1, 1, 0), (0, 0, 1, 1), (1, 0, 0, 1))
open_siloed = ((2, 0, 0, 0), (0, 2, 0, 0), (0, 0, 2, 0), (0, 0, 0, 2))
comparison = ((1, 1, 0, 0), (1, 1, 0, 0), (0, 0, 2, 0), (0, 0, 0, 2))


def review_record(matrix, rubric, team_id):
    phase_counts = tuple(map(sum, zip(*matrix)))
    student_totals = tuple(map(sum, matrix))
    # The same edit records can have different authors when authorship is omitted.
    edit_records = tuple(
        tuple(f'{team_id}-phase{phase}-edit{edit}' for edit in range(count))
        for phase, count in enumerate(phase_counts)
    )
    return rubric, edit_records, student_totals


def integration_rate(matrix):
    return sum(sum(count > 0 for count in row) >= 2 for row in matrix) / len(matrix)


def evidence(open_matrix):
    pairs = []
    for i in range(12):
        base = 70 + i % 5
        gain = 8 + i % 3
        pairs.append((review_record(open_matrix, base + gain, f'open{i}'),
                      review_record(comparison, base, f'comparison{i}')))
    return tuple(pairs)


shared = evidence(open_shared)
siloed = evidence(open_siloed)
assert shared == siloed
assert shared[0][0][2] == (2, 2, 2, 2)
assert tuple(map(len, shared[0][0][1])) == (2, 2, 2, 2)

diffs = tuple(treated[0] - control[0] for treated, control in shared)
observed = sum(diffs)
# Exact two-sided randomization test for the team rubric under paired assignment.
trials = 2 ** len(diffs)
extreme = sum(
    abs(sum(sign * diff for sign, diff in zip(signs, diffs))) >= abs(observed)
    for signs in product((-1, 1), repeat=len(diffs))
)
assert extreme == 2

control_rate = integration_rate(comparison)
shared_rate = integration_rate(open_shared)
siloed_rate = integration_rate(open_siloed)
assert (control_rate, shared_rate, siloed_rate) == (0.5, 1.0, 0.0)
print(f'Identical review records in both worlds: {shared == siloed} ({len(shared)} team pairs)')
print('Open-team counts in both worlds: 2 edits per student and 2 edits per phase')
print(f'Team rubric advantage: {observed / len(diffs):+.2f} points; exact paired p = {extreme / trials:.9f}')
print(f'Cross-phase integration, shared world: {shared_rate:.0%} vs {control_rate:.0%} ({100 * (shared_rate - control_rate):+.0f} percentage points)')
print(f'Cross-phase integration, siloed world: {siloed_rate:.0%} vs {control_rate:.0%} ({100 * (siloed_rate - control_rate):+.0f} percentage points)')