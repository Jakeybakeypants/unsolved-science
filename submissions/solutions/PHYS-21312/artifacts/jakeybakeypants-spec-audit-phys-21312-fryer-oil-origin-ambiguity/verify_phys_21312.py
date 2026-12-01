def trajectory(fryer_oil_gain_mg, native_lipid_loss_mg):
    states = []
    for step in range(101):
        water = 60000 - 300 * step
        nonlipid_solids = 30000
        native_lipid = 10000 - native_lipid_loss_mg * step // 100
        fryer_oil = fryer_oil_gain_mg * step // 100
        assert min(water, nonlipid_solids, native_lipid, fryer_oil) >= 0
        total_lipid = native_lipid + fryer_oil
        total_mass = water + nonlipid_solids + total_lipid
        states.append(((total_mass, water, total_lipid), fryer_oil))
    return states


def observations(states):
    return [observed for observed, retained in states]


def percent_change(new, old):
    return 100 * (new - old) / old


control = trajectory(6000, 3000)
treatment_a = trajectory(4000, 2000)
treatment_b = trajectory(8000, 6000)
obs_a = observations(treatment_a)
obs_b = observations(treatment_b)
max_delta = max(abs(a - b) for row_a, row_b in zip(obs_a, obs_b) for a, b in zip(row_a, row_b))
assert max_delta == 0

control_lipid_gain = control[-1][0][2] - control[0][0][2]
treatment_lipid_gain = treatment_a[-1][0][2] - treatment_a[0][0][2]
proxy_change = percent_change(treatment_lipid_gain, control_lipid_gain)
true_a = percent_change(treatment_a[-1][1], control[-1][1])
true_b = percent_change(treatment_b[-1][1], control[-1][1])
assert proxy_change <= -25 and true_a <= -25 and true_b > 0

print(f'Maximum treatment difference across 101 samples of total mass, water, and total lipid: {max_delta} mg')
print(f'Final total lipid: control {control[-1][0][2]} mg; both treatment scenarios {obs_a[-1][2]} mg')
print(f'Net lipid gain used as uptake proxy: {proxy_change:+.1f}% vs control in both scenarios')
print(f'Actual retained fryer oil: control {control[-1][1]} mg; scenario A {treatment_a[-1][1]} mg ({true_a:+.1f}%); scenario B {treatment_b[-1][1]} mg ({true_b:+.1f}%)')
print('An illustrative 25% reduction rule based on net lipid gain passes both scenarios, although scenario B increases retained fryer oil.')
