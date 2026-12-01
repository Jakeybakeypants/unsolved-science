from fractions import Fraction as F

# A finite audit instance, not a reconstruction of the paper or its adapter.
# Both modes serve ten vehicles on orthogonal uplinks for the same 40 s.
# The first 10 s of the 60 s frame are reserved for positioning.
vehicles = 10
frame_s = 60
position_s = 10
service_s = 40
rate_mbps = 1
payload_mbit = vehicles * service_s * rate_mbps
rx_threshold_w = F(1, 500_000_000)
max_tx_w = F(2)
hover_w = 120
uav_receiver_w = 3
assert position_s + service_s <= frame_s

modes = {
    'stay': (120, F(1, 1_000_000_000)),
    'relocate': (150, F(1, 100_000_000)),
}
energy = {}
for name, (position_w, gain) in modes.items():
    # At the fixed rate, the toy link is feasible iff gain * tx_w meets
    # the threshold. Any extra transmit power only increases ground energy.
    tx_w = rx_threshold_w / gain
    assert 0 < tx_w <= max_tx_w
    assert gain * tx_w == rx_threshold_w
    uav_j = position_w * position_s + hover_w * (frame_s - position_s)
    uav_j += uav_receiver_w * service_s
    ground_j = vehicles * service_s * tx_w
    energy[name] = (uav_j, ground_j)
    print(f'{name}: {payload_mbit} Mbit delivered, UAV {uav_j} J, ground {ground_j} J, total {uav_j + ground_j} J')


def joules_per_mbit(name, ground_weight):
    uav_j, ground_j = energy[name]
    return (uav_j + ground_weight * ground_j) / payload_mbit


for label, weight, expected in [('UAV only', F(0), 'stay'), ('UAV plus vehicles', F(1), 'relocate')]:
    scores = {name: joules_per_mbit(name, weight) for name in modes}
    winner = min(scores, key=scores.get)
    assert winner == expected
    assert scores['stay'] != scores['relocate']
    print(f'{label}: stay {scores["stay"]} J/Mbit, relocate {scores["relocate"]} J/Mbit; unique optimum = {winner}')

stay_uav, stay_ground = energy['stay']
move_uav, move_ground = energy['relocate']
net_penalty = move_uav + move_ground - stay_uav - stay_ground
crossover = F(move_uav - stay_uav) / (stay_ground - move_ground)
assert net_penalty == -420
assert crossover == F(5, 12)
assert joules_per_mbit('stay', crossover) == joules_per_mbit('relocate', crossover)
print(f'The UAV-only winner spends {-net_penalty} J more across UAV and vehicles for identical service.')
print(f'Exact tie when vehicle joules are weighted at {crossover} per UAV joule; the ranking flips across that weight.')
