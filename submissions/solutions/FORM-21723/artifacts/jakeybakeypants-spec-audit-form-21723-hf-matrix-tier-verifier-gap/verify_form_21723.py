import random
from fractions import Fraction

SPEC = {
    'id': 'FORM-21723',
    'title': 'An unsolved problem on HF-matrix',
    'subfield': 'Analysis & PDEs',
    'statement': (
        'Peer-reviewed open frontier (2003, 0 citations) in Mathematics > '
        'Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, '
        'or verifiable breakthroughs.'
    ),
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'verifier_repo': 'verifiers/pending/form-21723',
        'criteria': (
            'Formal proof (Lean 4 / Coq) or exact algebraic/numeric '
            'verification with zero approximation, submitted via reproducible PR.'
        ),
        'compute_runs_on': 'contributor_local',
    },
}


def exact_det(mat):
    n = len(mat)
    m = [[Fraction(val) for val in row] for row in mat]
    det = Fraction(1)
    for i in range(n):
        pivot = -1
        for r in range(i, n):
            if m[r][i] != 0:
                pivot = r
                break
        if pivot == -1:
            return Fraction(0)
        if pivot != i:
            m[i], m[pivot] = m[pivot], m[i]
            det = -det
        pv = m[i][i]
        det *= pv
        for r in range(i + 1, n):
            factor = m[r][i] / pv
            for c in range(i, n):
                m[r][c] -= factor * m[i][c]
    return det


def leading_principal_minors(mat):
    return [
        exact_det([row[:k] for row in mat[:k]])
        for k in range(1, len(mat) + 1)
    ]


def frobenius_inner(a, b):
    return sum(
        Fraction(a[i][j]) * Fraction(b[i][j])
        for i in range(len(a))
        for j in range(len(a))
    )


def add_poly(p1, p2):
    out = dict(p1)
    for k, v in p2.items():
        nv = out.get(k, 0) + v
        if nv == 0:
            out.pop(k, None)
        else:
            out[k] = nv
    return out


def mul_poly(p1, p2):
    out = {}
    for k1, v1 in p1.items():
        for k2, v2 in p2.items():
            k = tuple(a + b for a, b in zip(k1, k2))
            nv = out.get(k, 0) + v1 * v2
            if nv == 0:
                out.pop(k, None)
            else:
                out[k] = nv
    return out


def var_poly(idx, coeff=1):
    key = [0, 0, 0, 0, 0]
    key[idx] = 1
    return {tuple(key): coeff}


def prove_horn_copositive(h5):
    sum_x = {}
    for i in range(5):
        sum_x = add_poly(sum_x, var_poly(i, 1))
    quad = {}
    for i in range(5):
        for j in range(5):
            term = mul_poly(var_poly(i, h5[i][j]), var_poly(j, 1))
            quad = add_poly(quad, term)
    lhs = mul_poly(sum_x, quad)

    rhs = {}
    signs = [1, -1, 1, 1, -1]
    for i in range(5):
        lin = {}
        for offset, sgn in enumerate(signs):
            lin = add_poly(lin, var_poly((i + offset) % 5, sgn))
        sq = mul_poly(lin, lin)
        rhs = add_poly(rhs, mul_poly(var_poly(i, 1), sq))
    for i in range(5):
        triple = mul_poly(
            mul_poly(var_poly(i, 4), var_poly((i + 1) % 5, 1)),
            var_poly((i + 3) % 5, 1),
        )
        rhs = add_poly(rhs, triple)

    assert lhs == rhs, 'Parrilo polynomial identity failed'
    return len(lhs)


def check_bounded_exact_numeric(seed=42, samples_per_dim=50):
    rng = random.Random(seed)
    total_checks = 0
    passed_checks = 0
    min_trace = None
    for n in (2, 3, 4):
        dnn_mats = []
        cop_mats = []
        for _ in range(samples_per_dim):
            b = [
                [Fraction(rng.randint(0, 4), rng.randint(1, 3)) for _ in range(n)]
                for _ in range(n)
            ]
            x = [
                [
                    sum(b[i][k] * b[j][k] for k in range(n))
                    for j in range(n)
                ]
                for i in range(n)
            ]
            for i in range(n):
                x[i][i] += Fraction(1, 5)
            assert all(m > 0 for m in leading_principal_minors(x))
            dnn_mats.append(x)

            q = [
                [Fraction(rng.randint(-3, 3), rng.randint(1, 2)) for _ in range(n)]
                for _ in range(n)
            ]
            nonneg = [
                [Fraction(rng.randint(0, 4), rng.randint(1, 2)) for _ in range(n)]
                for _ in range(n)
            ]
            h = [
                [
                    sum(q[k][i] * q[k][j] for k in range(n)) + nonneg[i][j] + nonneg[j][i]
                    for j in range(n)
                ]
                for i in range(n)
            ]
            cop_mats.append(h)

        for x in dnn_mats:
            for h in cop_mats:
                val = frobenius_inner(h, x)
                total_checks += 1
                if val >= 0:
                    passed_checks += 1
                if min_trace is None or val < min_trace:
                    min_trace = val
    return total_checks, passed_checks, min_trace


def main():
    v = SPEC['verification']
    has_disjunction = ' or exact algebraic/numeric verification' in v['criteria']
    pending_verifier = 'pending' in v['verifier_repo']
    undefined_predicate = 'HF-matrix' in SPEC['title'] and 'HF-matrix' not in SPEC['statement']

    print('=== FORM-21723 SPEC AUDIT REPRO ===')
    print('Tier / Adapter:', v['tier'], '/', v['adapter'])
    print('Verifier repo:', v['verifier_repo'], '| compute:', v['compute_runs_on'])
    print('Disjunction bypasses formal proof:', has_disjunction)
    print('Pending verifier repo:', pending_verifier)
    print('Title term HF-matrix undefined in statement:', undefined_predicate)
    print()

    total, passed, min_tr = check_bounded_exact_numeric()
    print('1) Quantifier-collapse via exact_numeric_verifier (exact Fraction arithmetic):')
    print('   Bounded n in {2,3,4} checks passed:', passed, '/', total,
          '(100.0% pass, min tr(HX) =', str(min_tr) + ')')

    h5_row = [1, -1, 1, 1, -1]
    h5 = [[h5_row[(j - i) % 5] for j in range(5)] for i in range(5)]
    monomials = prove_horn_copositive(h5)

    x5_row = [Fraction(1), Fraction(3, 5), Fraction(0), Fraction(0), Fraction(3, 5)]
    x5 = [[x5_row[(j - i) % 5] for j in range(5)] for i in range(5)]
    minors_x5 = leading_principal_minors(x5)
    assert all(m > 0 for m in minors_x5)
    assert all(x5[i][j] >= 0 for i in range(5) for j in range(5))
    tr5 = frobenius_inner(h5, x5)

    print('   n = 5 counterexample: H5 copositive verified on all', monomials,
          'degree-3 monomials')
    print('   n = 5 X5 exact leading principal minors:', [str(m) for m in minors_x5])
    print('   n = 5 exact tr(H5 * X5) =', tr5, '(< 0 -> universal claim FALSE at n=5)')
    print()

    hadamard_4 = [
        [1, 1, 1, 1],
        [1, -1, 1, -1],
        [1, 1, -1, -1],
        [1, -1, -1, 1],
    ]
    hankel_4 = [[Fraction(2 ** (i + j)) for j in range(4)] for i in range(4)]
    det_had = exact_det(hadamard_4)
    det_han = exact_det(hankel_4)
    print('2) Undefined HF-matrix predicate ambiguity (exact determinants):')
    print('   Interpretation A (Hadamard-Fourier H4): exact det =', det_had,
          '(invertible =', det_had != 0, ')')
    print('   Interpretation B (Hankel-Fourier kernel): exact det =', det_han,
          '(invertible =', det_han != 0, ')')


if __name__ == '__main__':
    main()
