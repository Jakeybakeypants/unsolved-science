import math
import random


def simulate(beta, seed, steps=4096):
    rng = random.Random(seed)
    climate = 0.0
    rows = []
    for _ in range(steps):
        u = rng.uniform(-1.0, 1.0)
        noise = rng.uniform(-0.1, 0.1)
        expected_land = 0.5 + 0.05 * climate
        land = expected_land + 0.1 * u

        def next_climate(land_fraction):
            return 0.4 * climate + beta * (land_fraction - expected_land) / 0.1 + (1.0 - beta) * u + noise

        shifted_land = land + 0.1
        assert 0.0 <= land <= shifted_land <= 1.0
        observed = next_climate(land)
        effect = next_climate(shifted_land) - observed
        rows.append((climate, land, observed, effect))
        climate = observed
    return rows


def rmse(errors):
    return math.sqrt(math.fsum(e * e for e in errors) / len(errors))


for seed in (20543, 70543):
    plus = simulate(1.0, seed)
    minus = simulate(-1.0, seed)
    gap = max(abs(a - b) for p, m in zip(plus, minus) for a, b in zip(p[:3], m[:3]))
    assert gap < 1e-12
    print(f'Seed {seed}: maximum observable trajectory difference = {gap:.3e}')
    for label, rows, beta in (('warming', plus, 1.0), ('cooling', minus, -1.0)):
        baseline = rmse([y - 0.4 * c for c, land, y, effect in rows])
        predictor = rmse([y - (0.4 * c + (land - 0.5 - 0.05 * c) / 0.1) for c, land, y, effect in rows])
        mean_effect = math.fsum(row[3] for row in rows) / len(rows)
        assert predictor < 0.12 * baseline
        assert max(abs(row[3] - beta) for row in rows) < 1e-12
        print(f'  {label}: illustrative climate-only RMSE {baseline:.4f} K; land-aware RMSE {predictor:.4f} K; effect of +10 percentage points land cover {mean_effect:+.2f} K')
print('Observational scoring cannot distinguish these models, but their intervention effects differ by 2 K.')
