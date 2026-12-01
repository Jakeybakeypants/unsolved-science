from fractions import Fraction
from random import Random


def outcomes(block, treatment, world):
    # Each committee has 20 seats and 8 designated binding voters.
    women_seated = 8 + block % 3 + 4 * treatment
    women_voting = 4 + world * 2 * treatment
    assert 0 <= women_voting <= women_seated <= 20
    assert 0 <= 8 - women_voting <= 20 - women_seated
    return women_seated, women_voting


def review_packet(assignments, world):
    rows = []
    for block, treated_member in enumerate(assignments):
        for member in range(2):
            treatment = int(member == treated_member)
            women_seated, _ = outcomes(block, treatment, world)
            rows.append((block, member, treatment, women_seated, 20))
    return tuple(rows)


n = 20
rng = Random(20177)
assignments = [rng.randrange(2) for _ in range(n)]
packet_gain = review_packet(assignments, 1)
packet_loss = review_packet(assignments, -1)
assert packet_gain == packet_loss
seat_diffs = []
for i in range(0, len(packet_gain), 2):
    control, treated = sorted(packet_gain[i:i + 2], key=lambda row: row[2])
    seat_diffs.append(Fraction(treated[3], treated[4]) - Fraction(control[3], control[4]))
assert seat_diffs == [Fraction(1, 5)] * n
# With independent within-pair assignments, only one of 2**n allocations
# is at least as extreme in the positive direction under the sharp seat null.
p_one_sided = Fraction(1, 2**n)


def binding_vote_effect(world):
    return sum(Fraction(outcomes(b, 1, world)[1] - outcomes(b, 0, world)[1], 8)
               for b in range(n)) / n


gain = binding_vote_effect(1)
loss = binding_vote_effect(-1)
assert (gain, loss) == (Fraction(1, 4), Fraction(-1, 4))
print(f'Review packets: identical across {len(packet_gain)} committees')
print(f'Effect on seat share: +{100 * float(seat_diffs[0]):.0f} percentage points in both worlds')
print(f'Exact one-sided paired randomization p-value for seat share: {float(p_one_sided):.9g}')
print(f'Effect on binding-vote share: {100 * float(gain):+.0f} vs {100 * float(loss):+.0f} percentage points')
print('The same seat-share evidence is compatible with opposite effects on formal decision authority.')
