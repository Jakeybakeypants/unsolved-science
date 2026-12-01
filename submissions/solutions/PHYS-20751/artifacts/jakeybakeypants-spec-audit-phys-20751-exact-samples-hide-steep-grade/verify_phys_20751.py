from fractions import Fraction as F

# Exact, illustrative grade criterion for an off-road route.
# This is not a claim about the actual Meteor vehicle's limits.
LENGTH = 100
START = F(50)
MID = F(101, 2)
END = F(51)
LIMIT = F(1, 4)


def profile(x, amplitude):
    if not START < x < END:
        return F(0), F(0)
    if x <= MID:
        t, direction = 2 * (x - START), 1
    else:
        t, direction = 2 * (END - x), -1
    height = amplitude * t * t * (3 - 2 * t)
    grade = direction * 12 * amplitude * t * (1 - t)
    return height, grade


def sampled_record(amplitude):
    return tuple(profile(F(x), amplitude) for x in range(LENGTH + 1))


def sampled_max(record):
    point_grades = [abs(grade) for height, grade in record]
    secant_grades = [abs(b[0] - a[0]) for a, b in zip(record, record[1:])]
    return max(point_grades + secant_grades)


def exact_continuous_max(amplitude):
    # On each half, abs(grade) = 12*amplitude*t*(1-t).
    # Since t*(1-t) = 1/4 - (t-1/2)^2, the bound is attained at t=1/2.
    bound = 3 * amplitude
    assert abs(profile(F(201, 4), amplitude)[1]) == bound
    assert abs(profile(F(203, 4), amplitude)[1]) == bound
    return bound


flat, bump = F(0), F(1, 4)
flat_record, bump_record = sampled_record(flat), sampled_record(bump)
assert flat_record == bump_record
sampled_flat, sampled_bump = sampled_max(flat_record), sampled_max(bump_record)
real_flat, real_bump = exact_continuous_max(flat), exact_continuous_max(bump)
assert sampled_flat == sampled_bump == 0
assert real_flat <= LIMIT < real_bump
print(f'Identical exact height and grade readings at {len(flat_record)} waypoints')
print(f'Grade limit: {LIMIT}')
print(f'Exact sampled maximum: flat={sampled_flat}, bump={sampled_bump}; both pass')
print(f'Exact continuous maximum: flat={real_flat} (pass), bump={real_bump} (fail)')
print(f'At x=201/4 m, bump grade is {real_bump / LIMIT} times the limit')
