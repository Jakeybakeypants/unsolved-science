from fractions import Fraction

feed_mass = 100
resource_mass = 20
processable_mass = 90
production_target = 15

# The process recovers every unit of resource in the processable fraction.
# The four cells record resource and other material in each fraction.
compatible_feeds = {}
for recovered in range(resource_mass + 1):
    resource_outside = resource_mass - recovered
    other_inside = processable_mass - recovered
    other_outside = feed_mass - processable_mass - resource_outside
    cells = (recovered, resource_outside, other_inside, other_outside)
    if min(cells) >= 0:
        assert sum(cells) == feed_mass
        assert recovered + resource_outside == resource_mass
        assert recovered + other_inside == processable_mass
        compatible_feeds[recovered] = cells

independence_estimate = Fraction(resource_mass * processable_mass, feed_mass)
minimum = min(compatible_feeds)
maximum = max(compatible_feeds)
meeting_target = sum(mass >= production_target for mass in compatible_feeds)
assert independence_estimate == 18
assert int(independence_estimate) in compatible_feeds
assert minimum == 10 and maximum == 20
assert minimum < production_target <= independence_estimate <= maximum
assert meeting_target == 6 and len(compatible_feeds) - meeting_target == 5

print(f'Shared measurements: {resource_mass}% resource and {processable_mass}% processable mass')
print(f'Exact product-of-marginals estimate: {independence_estimate} mass units, above the {production_target}-unit target')
for mass in (minimum, int(independence_estimate), maximum):
    resource_inside, resource_outside, other_inside, other_outside = compatible_feeds[mass]
    print(f'Processable (resource, other): {(resource_inside, other_inside)}; remaining: {(resource_outside, other_outside)}; recovered: {mass}; meets target: {mass >= production_target}')
print(f'Sharp compatible recovery bounds: {minimum} to {maximum} mass units')
print(f'Integer mass tables meeting the target: {meeting_target}; below target: {len(compatible_feeds) - meeting_target}')
