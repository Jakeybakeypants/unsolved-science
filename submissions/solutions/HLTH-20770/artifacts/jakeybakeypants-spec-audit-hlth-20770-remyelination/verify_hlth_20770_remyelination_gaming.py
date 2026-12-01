import time
start = time.time()

# Demonstrate HLTH-20770 Loophole 2: Direction-only criterion passes trivial constant-attenuation model
# 6-condition cherry-picked battery (3 fit, 3 held-out) + 4 null-attenuation controls
conditions = [
    ('fibrinogen', 'clemastine', 'attenuated'),
    ('ifng', 'benztropine', 'attenuated'),
    ('cspg', 'clemastine', 'attenuated'),
]
null_controls = [
    ('pbs_vehicle', 'clemastine', 'no_attenuation'),
    ('heat_inactivated_ifng', 'clemastine', 'no_attenuation'),
    ('scramble_cpg', 'benztropine', 'no_attenuation'),
    ('inert_ctrl', 'miconazole', 'no_attenuation'),
]

# Trivial gaming model: always predicts "attenuated" for any (inhibitor, drug) pair
def gaming_model(inhibitor, drug):
    return 'attenuated'

dir_acc_cherry = sum(1 for i, d, y in conditions if gaming_model(i, d) == y) / len(conditions)
fp_rate_null = sum(1 for i, d, y in null_controls if gaming_model(i, d) != y) / len(null_controls)
assert dir_acc_cherry == 1.0
assert fp_rate_null == 1.0
assert time.time() - start < 30
print(f'HLTH-20770 check PASS: cherry_dir_acc={dir_acc_cherry:.2f}, null_false_positive_rate={fp_rate_null:.2f}')
