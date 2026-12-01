from collections import Counter


def pair_counts(atoms, periods):
    counts = Counter()
    for species_a, point_a in atoms:
        for species_b, point_b in atoms:
            displacement = tuple((b - a) % period for a, b, period in zip(point_a, point_b, periods))
            counts[species_a, species_b, displacement] += 1
    return counts


def nearest_sulfur_distances(sites, period):
    distances = []
    for x in sites:
        separations = [abs(x - y) for y in sites if y != x]
        distances.append(min(min(d, period - d) for d in separations))
    return sorted(distances)


periods = (12, 11, 13)
rows = [('Ag', 1, 2), ('Ag', 2, 5), ('Ag', 4, 1), ('Ag', 7, 4), ('Te', 3, 8), ('Te', 8, 7)]
framework = [(species, (x, y, z)) for species, y, z in rows for x in range(periods[0])]
occupancies = [(0, 1, 4, 6), (0, 1, 3, 7)]
structures = [framework + [('S', (x, 0, 0)) for x in sites] for sites in occupancies]
for atoms in structures:
    assert Counter(species for species, _ in atoms) == {'Ag': 48, 'Te': 24, 'S': 4}
    assert len({point for _, point in atoms}) == len(atoms)

first, second = [pair_counts(atoms, periods) for atoms in structures]
delta = sum(abs(first[key] - second[key]) for key in first.keys() | second.keys())
nearest = [nearest_sulfur_distances(sites, periods[0]) for sites in occupancies]
assert delta == 0
assert nearest == [[1, 1, 2, 2], [1, 1, 2, 4]]
print('Both periodic cells contain 48 Ag, 24 Te and 4 S atoms.')
print(f'Exact L1 difference in species-resolved periodic pair counts: {delta} across {len(first)} populated bins.')
print('Identical pair counts imply identical kinematic Bragg intensities at every reflection for species-dependent scattering factors.')
print(f'Nearest S-S distances in lattice-grid steps: {nearest[0]} versus {nearest[1]}.')
print('The different sulfur distance distributions rule out species-preserving crystallographic equivalence.')