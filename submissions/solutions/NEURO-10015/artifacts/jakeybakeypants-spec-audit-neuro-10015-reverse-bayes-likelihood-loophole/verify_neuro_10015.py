from math import isclose, log

m = (0.5, 0.5)
truth = (0.9, 0.1)
losses = []
for name, report in [('calibrated', truth), ('cue-reversed', truth[::-1])]:
    prior = sum(w * r for w, r in zip(m, report))
    l1 = [w * r / prior for w, r in zip(m, report)]
    l0 = [w * (1 - r) / (1 - prior) for w, r in zip(m, report)]
    implied_m = [prior * a + (1 - prior) * b for a, b in zip(l1, l0)]
    posterior = [prior * a / w for a, w in zip(l1, implied_m)]
    error = max(abs(p - r) for p, r in zip(posterior, report))
    accuracy = sum(w * (t if p > 0.5 else 1 - t) for w, t, p in zip(m, truth, posterior))
    loss = -sum(w * (t * log(p) + (1 - t) * log(1 - p)) for w, t, p in zip(m, truth, posterior))
    assert isclose(prior, 0.5) and isclose(sum(l1), 1) and isclose(sum(l0), 1)
    assert all(isclose(a, b) for a, b in zip(implied_m, m)) and error < 1e-12
    losses.append(loss)
    print(f'{name}: prior={prior:.1f}, cue masses={implied_m}, max fit error={error:.3g}, accuracy={accuracy:.1%}, expected log loss={loss:.6f}')
gap = losses[1] - losses[0]
assert isclose(gap, 0.8 * log(9), abs_tol=1e-12)
print(f'Expected log-loss gap: {gap:.6f} nats/trial despite equally exact posterior fits.')
