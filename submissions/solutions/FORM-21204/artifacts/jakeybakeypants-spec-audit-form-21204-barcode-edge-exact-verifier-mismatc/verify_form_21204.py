import math


def phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def make_edges(x0, widths):
    e = [x0]
    for w in widths:
        e.append(e[-1] + w)
    return e


def signal(x, bars, sigma):
    v = 0.0
    for a, b in bars:
        v += phi((x - a) / sigma) - phi((x - b) / sigma)
    return v


def sample(edges, sigma, dx):
    bars = [(edges[k], edges[k + 1]) for k in range(0, len(edges) - 1, 2)]
    n = int((edges[-1] + 2.0) / dx)
    xs = [i * dx for i in range(n)]
    ss = [signal(x, bars, sigma) for x in xs]
    return xs, ss


def level_detector(xs, ss, level):
    out = []
    for i in range(len(xs) - 1):
        a = ss[i] - level
        b = ss[i + 1] - level
        if a == 0.0 or a * b < 0.0:
            t = a / (a - b) if a != b else 0.0
            out.append(xs[i] + t * (xs[i + 1] - xs[i]))
    return out


def grad_detector(xs, ss, frac, dx):
    g = [0.0] * len(xs)
    for i in range(1, len(xs) - 1):
        g[i] = (ss[i + 1] - ss[i - 1]) / (2 * dx)
    gm = max(abs(v) for v in g)
    out = []
    for i in range(2, len(xs) - 2):
        v = abs(g[i])
        if v >= frac * gm and v > abs(g[i - 1]) and v >= abs(g[i + 1]):
            out.append(xs[i])
    return out


def score(det, truth, tol=0.5):
    errs = []
    missed = 0
    for t in truth:
        if not det:
            missed += 1
            continue
        d = min(abs(t - x) for x in det)
        if d <= tol:
            errs.append(d)
        else:
            missed += 1
    false = sum(1 for x in det if min(abs(x - t) for t in truth) > tol)
    return (max(errs) if errs else float('nan')), missed, false


def main():
    dx = 0.01
    sigma = 0.6  # optical blur in module widths (unspecified by the catalog entry)
    widths = [1, 1, 1, 2, 1, 3, 1, 1, 2, 1, 1]  # bar/space module widths
    truth = make_edges(2.0, widths)
    xs, ss = sample(truth, sigma, dx)
    print('ground-truth edges (%d): %s' % (len(truth), [round(t, 2) for t in truth]))
    print('blur sigma = %.2f modules, grid dx = %.3f' % (sigma, dx))

    results = {}
    for lvl in (0.3, 0.5, 0.7):
        det = level_detector(xs, ss, lvl)
        me, miss, fa = score(det, truth)
        results['level%.1f' % lvl] = (len(det), me, miss, fa)
    for fr in (0.1, 0.5, 0.9):
        det = grad_detector(xs, ss, fr, dx)
        me, miss, fa = score(det, truth)
        results['grad%.1f' % fr] = (len(det), me, miss, fa)

    print('%-10s %6s %12s %7s %6s' % ('detector', 'nedges', 'maxerr(mod)', 'missed', 'false'))
    for k, (n, me, miss, fa) in results.items():
        print('%-10s %6d %12.4f %7d %6d' % (k, n, me, miss, fa))

    counts = set(v[0] for v in results.values())
    level_counts = set(v[0] for k, v in results.items() if k.startswith('level'))
    print('distinct edge counts across equally defensible detectors:', sorted(counts))
    assert len(level_counts) >= 2, 'expected parameter-dependent edge counts'

    # No detector reproduces the truth with ZERO error (what 'zero approximation' would demand)
    exact_hits = 0
    for k, (n, me, miss, fa) in results.items():
        if miss == 0 and fa == 0 and me == me and me < 1e-9:
            exact_hits += 1
    print('detectors that are exact (zero error, no misses/false):', exact_hits)
    assert exact_hits == 0

    # Narrow-bar peak amplitude is below some thresholds: the edge set depends on the level
    peak = max(ss[int((2.0) / dx):int((3.0) / dx)])
    print('peak of the first 1-module bar = %.3f (a 0.7 level cannot see it)' % peak)
    assert peak < 0.7

    # Grid quantization: the 'exact' numeric answer also depends on sampling step
    xs2, ss2 = sample(truth, sigma, 0.05)
    d1 = level_detector(xs, ss, 0.5)
    d2 = level_detector(xs2, ss2, 0.5)
    print('0.5-level edge sets at dx=0.01 vs dx=0.05 differ by max |delta| over matched edges = %.5f'
          % max(abs(a - min(d2, key=lambda y: abs(y - a))) for a in d1))
    print('CONCLUSION: the task has no canonical exact numeric target; exact/zero-approximation tier1 verification is a mismatch.')


main()
