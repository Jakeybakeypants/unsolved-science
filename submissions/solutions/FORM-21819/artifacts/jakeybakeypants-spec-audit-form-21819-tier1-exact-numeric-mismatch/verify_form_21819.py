import random
from fractions import Fraction
from itertools import permutations


def mat_mul(a, b, mod=None):
    n = len(a)
    zero = 0 if mod is not None else Fraction(0)
    out = [[zero] * n for _ in range(n)]
    for i in range(n):
        for k in range(n):
            aik = a[i][k]
            if aik == 0:
                continue
            for j in range(n):
                val = aik * b[k][j]
                if mod is not None:
                    out[i][j] = (out[i][j] + val) % mod
                else:
                    out[i][j] += val
    return out


def mat_add(a, b, sign=1, mod=None):
    n = len(a)
    if mod is not None:
        return [[(a[i][j] + sign * b[i][j]) % mod for j in range(n)] for i in range(n)]
    return [[a[i][j] + sign * b[i][j] for j in range(n)] for i in range(n)]


def perm_sign(p):
    inv = 0
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if p[i] > p[j]:
                inv += 1
    return 1 if inv % 2 == 0 else -1


def amitsur_levitzki_s4(mats):
    n = len(mats[0])
    total = [[Fraction(0)] * n for _ in range(n)]
    for p in permutations(range(4)):
        sgn = perm_sign(p)
        prod = mats[p[0]]
        for idx in p[1:]:
            prod = mat_mul(prod, mats[idx])
        total = mat_add(total, prod, sign=sgn)
    return max(abs(total[i][j]) for i in range(n) for j in range(n))


def rank_rational(matrix):
    m = [[Fraction(x) for x in row] for row in matrix]
    rows, cols = len(m), len(m[0])
    r = 0
    for c in range(cols):
        pivot = None
        for i in range(r, rows):
            if m[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        m[r], m[pivot] = m[pivot], m[r]
        inv = Fraction(1) / m[r][c]
        for j in range(c, cols):
            m[r][j] *= inv
        for i in range(rows):
            if i != r and m[i][c] != 0:
                factor = m[i][c]
                for j in range(c, cols):
                    m[i][j] -= factor * m[r][j]
        r += 1
    return r


def rank_mod_p(matrix, p):
    m = [[x % p for x in row] for row in matrix]
    rows, cols = len(m), len(m[0])
    r = 0
    for c in range(cols):
        pivot = None
        for i in range(r, rows):
            if m[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        m[r], m[pivot] = m[pivot], m[r]
        inv = pow(m[r][c], p - 2, p)
        for j in range(c, cols):
            m[r][j] = (m[r][j] * inv) % p
        for i in range(rows):
            if i != r and m[i][c] != 0:
                factor = m[i][c]
                for j in range(c, cols):
                    m[i][j] = (m[i][j] - factor * m[r][j]) % p
        r += 1
    return r


def main():
    rng = random.Random(21819)

    print("=== FORM-21819 Spec Audit: Tier-1 Formal vs Exact-Numeric Soundness Gap ===")

    n_trials = 80
    pass_r2 = 0
    for _ in range(n_trials):
        mats = [
            [[Fraction(rng.randint(-5, 5)) for _ in range(2)] for _ in range(2)]
            for _ in range(4)
        ]
        if amitsur_levitzki_s4(mats) == 0:
            pass_r2 += 1

    pass_r3 = 0
    for _ in range(n_trials):
        mats = [
            [[Fraction(rng.randint(-5, 5)) for _ in range(3)] for _ in range(3)]
            for _ in range(4)
        ]
        if amitsur_levitzki_s4(mats) == 0:
            pass_r3 += 1

    print(
        f"[1] Bounded-rank exact check (S_4 == 0 over Q): "
        f"rank=2 pass={pass_r2}/{n_trials} ({100.0 * pass_r2 / n_trials:.1f}%), "
        f"rank=3 pass={pass_r3}/{n_trials} ({100.0 * pass_r3 / n_trials:.1f}%)"
    )

    p_prod = 2 * 3 * 5 * 7
    ad_matrix = [
        [0, 1 + p_prod, 1, 0],
        [-1, 0, 0, 1],
        [-1, 0, 0, 1 + p_prod],
        [0, -1, -1, 0],
    ]
    dim_ext_q = 4 - rank_rational(ad_matrix)
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    non_split_primes = [p for p in primes if (4 - rank_mod_p(ad_matrix, p)) > 0]
    split_primes = [p for p in primes if (4 - rank_mod_p(ad_matrix, p)) == 0]
    print(
        f"[2] Extension splitting Ext^1(M2, M1): "
        f"dim over Q = {dim_ext_q} (100% split); "
        f"primes with Ext^1=0: {len(split_primes)}/{len(primes)}; "
        f"non-split primes (dim Ext^1 = 2): {non_split_primes}"
    )

    p_mod = 5
    for r in (4, 5, 6):
        fails = 0
        trials = 40
        for t in range(trials):
            n_mat = [[0] * r for _ in range(r)]
            if r == 6 and t == 0:
                for i in range(r - 1):
                    n_mat[i][i + 1] = 1
            else:
                for i in range(r):
                    for j in range(i + 1, r):
                        n_mat[i][j] = rng.randint(0, p_mod - 1)
            u_mat = [
                [(1 if i == j else 0) + n_mat[i][j] for j in range(r)]
                for i in range(r)
            ]
            u2 = mat_mul(u_mat, u_mat, mod=p_mod)
            u4 = mat_mul(u2, u2, mod=p_mod)
            u5 = mat_mul(u4, u_mat, mod=p_mod)
            is_id = all(u5[i][j] == (1 if i == j else 0) for i in range(r) for j in range(r))
            if not is_id:
                fails += 1
        print(
            f"[3] Unipotent order (I+N)^5 == I over F_5 at rank r={r}: "
            f"pass={trials - fails}/{trials}, counterexamples={fails}/{trials}"
        )


if __name__ == "__main__":
    main()
