from math import isclose, log2


def make_rows(linked):
    # G is a cohort, S is the measured style, R is a binary response code.
    cells = ((90, 0), (0, 10)) if linked else ((81, 9), (9, 1))
    return [(g, g ^ i, g ^ j) for g in (0, 1) for i in (0, 1)
            for j in (0, 1) for _ in range(cells[i][j])]


def measure(rows):
    n = len(rows)
    joint = {(g, s, r): rows.count((g, s, r))
             for g in (0, 1) for s in (0, 1) for r in (0, 1)}
    gs = {(g, s): sum(joint[g, s, r] for r in (0, 1))
          for g in (0, 1) for s in (0, 1)}
    gr = {(g, r): sum(joint[g, s, r] for s in (0, 1))
          for g in (0, 1) for r in (0, 1)}
    ng = {g: sum(gs[g, s] for s in (0, 1)) for g in (0, 1)}
    cmi = sum(c / n * log2(c * ng[g] / (gs[g, s] * gr[g, r]))
              for (g, s, r), c in joint.items() if c)
    best_group_response = sum(max(joint[g, s, r] for s in (0, 1))
                              for g in (0, 1) for r in (0, 1))
    scores = (sum(s == 0 for g, s, r in rows),
              sum(r == s for g, s, r in rows),
              sum(g == s for g, s, r in rows), best_group_response)
    return n, gs, gr, scores, cmi


def main():
    proxy = measure(make_rows(False))
    linked = measure(make_rows(True))
    assert proxy[:3] == linked[:3]
    assert proxy[3] == (100, 164, 180, 180)
    assert linked[3] == (100, 200, 180, 200)
    assert isclose(proxy[4], 0.0, abs_tol=1e-12)
    assert isclose(linked[4], 0.4689955935892812, abs_tol=1e-12)
    for name, result in (('Cohort proxy only', proxy), ('True within-cohort linkage', linked)):
        n, _, _, (baseline, response, cohort, best), cmi = result
        print(f'{name}: constant baseline={baseline/n:.1%}; response-only={response/n:.1%}; cohort-only={cohort/n:.1%}; best cohort+response={best/n:.1%}; conditional mutual information={cmi:.6f} bits')
    print('The proxy beats the illustrative baseline by 32 percentage points using responses, but responses add exactly zero information about style within either cohort.')


if __name__ == '__main__':
    main()
