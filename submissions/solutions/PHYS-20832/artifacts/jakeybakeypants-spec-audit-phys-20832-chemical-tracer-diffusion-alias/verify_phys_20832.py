from math import cos, exp, isclose, log, tau

# Exact periodic solutions of a two-isotope diffusion model.
# c is total mobile-species concentration; x is the labeled fraction.
# Total flux J = -D_chem * grad(c).
# Labeled flux J_label = x * J - c * D_tracer * grad(x).
# Unlabeled flux is J - J_label, so the isotope term cancels in total flux.
length = 1e-5
elapsed = 100.0
k = tau / length
d_chem = 1e-14
d_tracer_a = 1e-15
d_tracer_b = 1e-13
baseline = 0.5
amplitude = 0.1

def profile(diffusivity, time):
    decay = exp(-diffusivity * k * k * time)
    return [baseline + amplitude * decay * cos(tau * j / 64) for j in range(64)]

def max_error(a, b):
    return max(abs(u - v) for u, v in zip(a, b))

def inferred_diffusivity(values):
    half_range = (max(values) - min(values)) / 2
    return -log(half_range / amplitude) / (k * k * elapsed)

# Composition stage: a concentration wave with initially uniform labeling.
# Changing tracer diffusivity cannot change this measurement at any time.
chemical_a = [profile(d_chem, t) for t in (0, 25, 50, 100)]
chemical_b = [profile(d_chem, t) for t in (0, 25, 50, 100)]
chemical_error = max(max_error(a, b) for a, b in zip(chemical_a, chemical_b))

# Independent isotope stage: total concentration is uniform, so J is zero.
# The isotope fraction wave now decays at the tracer rate alone.
isotope_a = profile(d_tracer_a, elapsed)
isotope_b = profile(d_tracer_b, elapsed)
recovered_a = inferred_diffusivity(isotope_a)
recovered_b = inferred_diffusivity(isotope_b)
isotope_error = max_error(isotope_a, isotope_b)

assert chemical_error == 0.0
assert isclose(inferred_diffusivity(chemical_a[-1]), d_chem, rel_tol=1e-12)
assert isclose(recovered_b / recovered_a, 100.0, rel_tol=1e-12)
assert isotope_error > 0.09
print(f'Max total-concentration difference over 256 observations: {chemical_error:.3e}')
print(f'Same fitted chemical diffusivity: {inferred_diffusivity(chemical_a[-1]):.3e} m^2/s')
print(f'Isotope-resolved diffusivities: {recovered_a:.3e} vs {recovered_b:.3e} m^2/s')
print(f'Tracer diffusivity ratio: {recovered_b / recovered_a:.1f}x')
print(f'Max isotope-fraction difference after {elapsed:g} s: {isotope_error:.6f}')
