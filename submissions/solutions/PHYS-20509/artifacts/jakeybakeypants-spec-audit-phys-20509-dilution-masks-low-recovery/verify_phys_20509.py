from fractions import Fraction as F

raw_l = F(1)
raw_mg_per_l = F(100)
raw_mg = raw_l * raw_mg_per_l
limit = F(1)

# Synthetic treatment baseline: contaminant leaves in captured solids.
base_product_l = raw_l
base_product_mg = F(1, 2)
base_captured_mg = raw_mg - base_product_mg
base_clean_l = F(0)

# No treatment: divert most raw feed and replace it with potable water.
mixed_raw_l = F(1, 1000)
reject_l = raw_l - mixed_raw_l
mix_clean_l = reject_l
mix_product_l = mixed_raw_l + mix_clean_l
mix_product_mg = mixed_raw_l * raw_mg_per_l
reject_mg = reject_l * raw_mg_per_l

base_c = base_product_mg / base_product_l
mix_c = mix_product_mg / mix_product_l
base_net_l = base_product_l - base_clean_l
mix_net_l = mix_product_l - mix_clean_l

assert base_product_l == raw_l
assert mix_product_l + reject_l == raw_l + mix_clean_l
assert base_product_mg + base_captured_mg == raw_mg
assert mix_product_mg + reject_mg == raw_mg
assert base_product_l == mix_product_l
assert mix_c < base_c <= limit
assert base_net_l / mix_net_l == 1000

print('Specification counterexample with an illustrative concentration-only score; not a live verifier test')
print(f'Both runs receive {float(raw_l):g} L of raw feed and report {float(base_product_l):g} L of product')
print(f'Product concentration: treatment {float(base_c):g}, diversion plus dilution {float(mix_c):g} mg/L')
print(f'Net qualifying water after subtracting potable inputs: treatment {float(base_net_l):g}, diversion plus dilution {float(mix_net_l):g} L')
print(f'Diversion plus dilution captures no contaminant and sends {float(reject_mg):g} of {float(raw_mg):g} mg to reject')
print(f'Concentration score improves by {float(100 * (1 - mix_c / base_c)):g} percent while net output falls by a factor of {float(base_net_l / mix_net_l):g}')
