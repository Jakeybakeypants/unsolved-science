from statistics import mean


def landscape(mature_loss_per_year):
    records = []
    for year in range(13):
        mature = 80 - mature_loss_per_year * year
        secondary = 20 + (1 + mature_loss_per_year) * year
        assert mature >= 0 and secondary >= 0
        cover = mature + secondary
        live_carbon = 200 * mature + 40 * secondary
        records.append((cover, mature, live_carbon))
    return records


def mae(predicted, observed):
    assert len(predicted) == len(observed)
    return mean(abs(p - y) for p, y in zip(predicted, observed))


def main():
    worlds = {'retention': landscape(0), 'replacement': landscape(2)}
    cover = {name: [row[0] for row in rows] for name, rows in worlds.items()}
    assert cover['retention'] == cover['replacement']
    calibration = cover['retention'][:3]
    last = calibration[-1]
    slope = (calibration[-1] - calibration[0]) / (len(calibration) - 1)
    trend = [last + slope * horizon for horizon in range(1, 11)]
    persistence = [last] * 10
    changes = []
    print('Illustrative cover-only score allowed by the written criterion; not a run of the pending adapter.')
    for name, rows in worlds.items():
        observed = cover[name][3:]
        trend_error = mae(trend, observed)
        baseline_error = mae(persistence, observed)
        mature_loss = rows[2][1] - rows[-1][1]
        carbon_change = rows[-1][2] - rows[2][2]
        changes.append((mature_loss, carbon_change))
        print(f'{name}: trend cover MAE={trend_error:.1f} ha; persistence MAE={baseline_error:.1f} ha; mature loss={mature_loss} ha; live carbon change={carbon_change:+d} Mg C')
        assert trend_error == 0 and baseline_error == 5.5
    assert changes == [(0, 400), (20, -2800)]
    lower_bound = abs(changes[0][1] - changes[1][1]) / 2
    assert lower_bound == 1600
    print(f'With identical cover inputs, any single carbon-change estimate has absolute error of at least {lower_bound:.0f} Mg C in one world.')


if __name__ == '__main__':
    main()
