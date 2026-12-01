from random import Random
from statistics import mean


def make_rows(demand_gain, movement_gain):
    rng = Random(20468)
    rows = []
    for participant in range(32):
        offset = 2 * (participant % 2) - 1
        for demand in (0, 1):
            for movement in (0, 1):
                noise = rng.randint(1, 2)
                for sign in (-1, 1):
                    feature = demand_gain * demand + movement_gain * movement
                    feature += offset + sign * noise
                    rows.append((participant, demand, movement, feature))
    return rows


def split(rows):
    screen = [r for r in rows if r[0] < 16 and r[1] == r[2]]
    lab = [r for r in rows if r[0] >= 16 and r[1] == r[2]]
    crossed = [r for r in rows if r[0] >= 16 and r[1] != r[2]]
    return screen, lab, crossed


def fit_threshold(rows):
    return mean(mean(r[3] for r in rows if r[1] == d) for d in (0, 1))


def correct(rows, threshold):
    return sum(int(r[3] > threshold) == r[1] for r in rows)


neural = split(make_rows(9, 1))
artifact = split(make_rows(1, 9))
assert neural[:2] == artifact[:2]
threshold = fit_threshold(neural[0])
assert threshold == fit_threshold(artifact[0]) == 5
print(f'Maximum observed feature difference across mechanisms: {max(abs(a[3] - b[3]) for x, y in zip(neural[:2], artifact[:2]) for a, b in zip(x, y))}')
for label, (screen, lab, crossed) in zip(('Neural-dominant', 'Artifact-dominant'), (neural, artifact)):
    counts = [correct(rows, threshold) for rows in (screen, lab, crossed)]
    assert counts[:2] == [len(screen), len(lab)]
    assert counts[2] == (len(crossed) if label == 'Neural-dominant' else 0)
    print(f'{label}: screening {counts[0]}/{len(screen)}, independent lab cohort {counts[1]}/{len(lab)}, crossed lab conditions {counts[2]}/{len(crossed)}')
    cells = {(d, m): mean(r[3] for r in lab + crossed if r[1:3] == (d, m)) for d in (0, 1) for m in (0, 1)}
    print(f'  Demand contrast holding movement low: {cells[1, 0] - cells[0, 0]:.1f}; movement contrast holding demand low: {cells[0, 1] - cells[0, 0]:.1f}')
