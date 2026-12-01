from collections import Counter

N_PER_GROUP = 1000


def build_world(missing_y0_treated, missing_y1_control):
    rows = []
    for assigned in (0, 1):
        y0_count, y1_count = (200, missing_y1_control) if assigned == 0 else (missing_y0_treated, 100)
        for i in range(N_PER_GROUP):
            y0 = int(i < y0_count)
            y1 = int(i < y1_count)
            observed = (assigned, 90 - 60 * assigned, (y0, y1)[assigned])
            rows.append((observed, y0, y1))
    return rows


beneficial = build_world(200, 100)
harmful = build_world(50, 400)
observed = [row[0] for row in beneficial]
assert observed == [row[0] for row in harmful]
counts = Counter(observed)
n = len(observed)
control_events = counts[0, 90, 1]
policy_events = counts[1, 30, 1]
assert (control_events, policy_events) == (200, 100)
print(f'Identical observed records in both worlds: {n}')
print(f'Observed 180-day serious-offense risk: control {control_events / N_PER_GROUP:.1%}, policy {policy_events / N_PER_GROUP:.1%}')
print(f'Observed risk difference: {100 * (policy_events - control_events) / N_PER_GROUP:+.1f} percentage points')
print('True custody effect in both worlds: -60 days per eligible person')
contrasts = []
for label, rows in (('Beneficial world', beneficial), ('Harmful world', harmful)):
    total_y0 = sum(y0 for _, y0, _ in rows)
    total_y1 = sum(y1 for _, _, y1 in rows)
    contrasts.append(total_y1 - total_y0)
    print(f'{label}: universal control {total_y0 / n:.1%}, universal policy {total_y1 / n:.1%}; causal risk difference {100 * (total_y1 - total_y0) / n:+.1f} percentage points')
assert contrasts == [-200, 250]
lower = (policy_events - control_events - N_PER_GROUP) / n
upper = (policy_events - control_events + N_PER_GROUP) / n
assert lower < 0 < upper
print(f'Sharp bounds without assignment assumptions: [{100 * lower:+.1f}, {100 * upper:+.1f}] percentage points')
