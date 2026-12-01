HORIZON = 12
ARM_SIZE = 100


def make_arm(observed_events, hidden_events):
    followed = [(12, 9 if i < observed_events else None) for i in range(50)]
    censored = [(3, 9 if i < hidden_events else None) for i in range(50)]
    return followed + censored


def observed_records(arm):
    return [(last_visit, event if event is not None and event <= last_visit else None)
            for last_visit, event in arm]


def complete_case_risk(records):
    complete = [event for last_visit, event in records if last_visit >= HORIZON]
    return 100 * sum(event is not None for event in complete) / len(complete)


def full_risk(arm):
    return 100 * sum(event is not None and event <= HORIZON for _, event in arm) / len(arm)


def risk_bounds(records):
    events = sum(event is not None for _, event in records)
    unknown = sum(last_visit < HORIZON and event is None for last_visit, event in records)
    return 100 * events / ARM_SIZE, 100 * (events + unknown) / ARM_SIZE


world_one = (make_arm(2, 0), make_arm(8, 20))
world_two = (make_arm(2, 20), make_arm(8, 0))
records = tuple(observed_records(arm) for arm in world_one)
assert records == tuple(observed_records(arm) for arm in world_two)
assert all(len(arm) == ARM_SIZE for arm in records)
a, b = map(complete_case_risk, records)
assert (a, b) == (4, 16)
print(f'Identical observed records in both worlds. Complete-case recurrence A={a:g}%, B={b:g}%, A minus B={a-b:+g} percentage points.')
contrasts = []
for label, world in enumerate((world_one, world_two), 1):
    a, b = map(full_risk, world)
    contrasts.append(a - b)
    print(f'World {label} full-cohort recurrence A={a:g}%, B={b:g}%, A minus B={a-b:+g} percentage points.')
assert contrasts == [-26, 14]
a_low, a_high = risk_bounds(records[0])
b_low, b_high = risk_bounds(records[1])
lower, upper = a_low - b_high, a_high - b_low
assert (lower, upper) == (-56, 44)
print(f'Sharp bounds for the full-cohort contrast from these records alone: [{lower:+g}, {upper:+g}] percentage points.')
