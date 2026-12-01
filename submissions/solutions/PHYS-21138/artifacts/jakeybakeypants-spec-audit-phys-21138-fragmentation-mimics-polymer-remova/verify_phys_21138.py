DETECTION_LIMIT_UM = 20
PARENT_DIAMETER_UM = 100
FRAGMENT_DIAMETER_UM = 10
INPUT_PARTICLES = 100
FRAGMENTS_PER_PARENT = (PARENT_DIAMETER_UM // FRAGMENT_DIAMETER_UM) ** 3


def polymer_volume(particles):
    # For same-density spheres, mass is proportional to the sum of diameter cubed.
    return sum(count * diameter ** 3 for diameter, count in particles)


def particle_count(particles):
    return sum(count for diameter, count in particles)


input_volume = polymer_volume(((PARENT_DIAMETER_UM, INPUT_PARTICLES),))
cases = {
    'illustrative baseline': (((PARENT_DIAMETER_UM, 80),), 20),
    'physical capture': (((PARENT_DIAMETER_UM, 10),), 90),
    'fragmentation only': (((PARENT_DIAMETER_UM, 10), (FRAGMENT_DIAMETER_UM, 90 * FRAGMENTS_PER_PARENT)), 0),
}
results = {}
for name, (effluent, captured_parents) in cases.items():
    detected = tuple((diameter, count) for diameter, count in effluent if diameter >= DETECTION_LIMIT_UM)
    detected_count = particle_count(detected)
    total_count = particle_count(effluent)
    detected_volume = polymer_volume(detected)
    total_volume = polymer_volume(effluent)
    assert total_volume + captured_parents * PARENT_DIAMETER_UM ** 3 == input_volume
    results[name] = (detected_count, detected_volume, total_count, total_volume)
    print(f'{name}: {detected_count} detected particles, {detected_volume / input_volume:.0%} detected input mass, {total_count:,} total discharged particles, {total_volume / input_volume:.0%} total discharged input mass')

baseline = results['illustrative baseline']
capture = results['physical capture']
fragmentation = results['fragmentation only']
assert capture[:2] == fragmentation[:2]
assert fragmentation[0] < baseline[0] and fragmentation[1] < baseline[1]
assert fragmentation[3] == input_volume > baseline[3] > capture[3]
print(f'Fragmentation reduces both detected metrics by {1 - fragmentation[1] / baseline[1]:.1%} versus baseline while increasing discharged polymer mass by {fragmentation[3] / baseline[3] - 1:.1%}.')
print(f'Capture and fragmentation tie on both detected metrics, but fragmentation discharges {fragmentation[3] / capture[3]:.0f} times as much polymer mass.')
