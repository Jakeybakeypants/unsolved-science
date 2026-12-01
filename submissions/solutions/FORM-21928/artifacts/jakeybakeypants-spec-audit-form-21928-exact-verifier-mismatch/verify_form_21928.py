from fractions import Fraction as F

# FORM-21928: nested vegetation plot data -> Darwin Core / Humboldt extension.
# The catalog entry has no concrete formal target, yet it is assigned to
# tier1_formal / exact_numeric_verifier ('exact algebraic/numeric verification').
# Any exact numeric check that can be written from this text (row counts, sums
# of cover) is blind to the real issue: preserving the nesting hierarchy
# (parentEventID, sampling area).

def occ(sp):
    return dict(sp)

# Dataset X: true nested design, E1 (1 m2) inside E2 (10 m2) inside E3 (100 m2)
X = {
    'E1': {'parent': 'E2', 'area': F(1),   'occ': {'a': F(5), 'b': F(2)}},
    'E2': {'parent': 'E3', 'area': F(10),  'occ': {'a': F(5), 'b': F(2), 'c': F(1)}},
    'E3': {'parent': None, 'area': F(100), 'occ': {'a': F(5), 'b': F(2), 'c': F(1), 'd': F(1, 2)}},
}
# Dataset Y: same events and occurrences, but a different design:
# E1 and E2 are sibling 10 m2 subplots in the 100 m2 plot E3 (no nesting of E1 in E2).
Y = {
    'E1': {'parent': 'E3', 'area': F(10),  'occ': dict(X['E1']['occ'])},
    'E2': {'parent': 'E3', 'area': F(10),  'occ': dict(X['E2']['occ'])},
    'E3': {'parent': None, 'area': F(100), 'occ': dict(X['E3']['occ'])},
}

def lossy_flat_mapping(ds):
    # 'Mapping' that keeps only eventID, taxon, cover as flat occurrence rows.
    # Drops parentEventID and sampling area (the nesting information).
    return sorted((e, t, c) for e, v in ds.items() for t, c in v['occ'].items())

def full_mapping(ds):
    events = sorted((e, v['parent'], v['area']) for e, v in ds.items())
    rows = lossy_flat_mapping(ds)
    return events, rows

def exact_numeric_checks(rows):
    # Typical zero-approximation numeric checks a verifier could apply
    return len(rows), sum(r[2] for r in rows)

def species_area(ds):
    out = {}
    for v in ds.values():
        out.setdefault(v['area'], set()).update(v['occ'])
    return {str(k): len(s) for k, s in sorted(out.items())}

fx, fy = lossy_flat_mapping(X), lossy_flat_mapping(Y)
print('Exact numeric checks X:', exact_numeric_checks(fx))
print('Exact numeric checks Y:', exact_numeric_checks(fy))
print('Lossy flat outputs identical for X and Y:', fx == fy)
print('Species-area curve X:', species_area(X))
print('Species-area curve Y:', species_area(Y))
print('True observables differ:', species_area(X) != species_area(Y))

# Full mapping distinguishes them; lossy does not
print('Full mapping distinguishes X and Y:', full_mapping(X) != full_mapping(Y))

# Double counting: summing flat cover across nested events overcounts true plot-level cover
flat_sum = exact_numeric_checks(fx)[1]
true_plot_sum = sum(X['E3']['occ'].values())
print('Flat cover sum:', flat_sum, 'vs true top-plot cover sum:', true_plot_sum)

assert fx == fy
assert exact_numeric_checks(fx) == exact_numeric_checks(fy)
assert species_area(X) != species_area(Y)
assert flat_sum != true_plot_sum
print('PROOF: an exact numeric verifier passes a lossy, non-injective mapping; the problem has no exact numeric target.')
