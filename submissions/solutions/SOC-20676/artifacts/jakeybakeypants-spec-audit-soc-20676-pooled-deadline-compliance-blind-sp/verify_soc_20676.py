from collections import Counter
from statistics import mean

# Synthetic European Production Orders with no applicable exceptions.
# Each row joins the order's emergency status to hours from receipt to transfer.
timely = [(True, 2)] * 50 + [(False, 10)] * 50
late = [(True, 10)] * 50 + [(False, 2)] * 50

def pooled_report(rows):
    times = [hours for _, hours in rows]
    return len(rows), Counter(times), mean(times), sum(flag for flag, _ in rows)

def deadline_report(rows):
    misses = sum(hours > (8 if emergency else 10 * 24) for emergency, hours in rows)
    emergency_misses = sum(emergency and hours > 8 for emergency, hours in rows)
    emergency_count = sum(emergency for emergency, _ in rows)
    return 100 * misses / len(rows), 100 * emergency_misses / emergency_count

assert pooled_report(timely) == pooled_report(late)
assert deadline_report(timely) == (0.0, 0.0)
assert deadline_report(late) == (50.0, 100.0)
count, histogram, average, emergencies = pooled_report(timely)
print(f'Identical pooled reports: {count} orders, {emergencies} emergencies, mean {average:g} h, histogram {dict(sorted(histogram.items()))}')
for name, rows in [('A', timely), ('B', late)]:
    overall, emergency = deadline_report(rows)
    print(f'Corpus {name}: {overall:g}% of all orders miss their deadline; {emergency:g}% of emergency orders miss theirs')
