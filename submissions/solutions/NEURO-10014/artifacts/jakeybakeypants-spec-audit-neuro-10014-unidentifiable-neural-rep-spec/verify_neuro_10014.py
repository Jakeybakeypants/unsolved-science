import math
import random


def matmul(A, B):
    rows, inner = len(A), len(A[0])
    cols = len(B[0])
    out = [[0.0] * cols for _ in range(rows)]
    for i in range(rows):
        ai = A[i]
        oi = out[i]
        for k in range(inner):
            aik = ai[k]
            bk = B[k]
            for j in range(cols):
                oi[j] += aik * bk[j]
    return out


def transpose(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def solve_linear_system(M, b):
    n = len(b)
    aug = [M[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))
        aug[col], aug[piv] = aug[piv], aug[col]
        div = aug[col][col]
        if abs(div) < 1e-15:
            raise ValueError("Singular matrix")
        for j in range(col, n + 1):
            aug[col][j] /= div
        for r in range(n):
            if r != col:
                factor = aug[r][col]
                for j in range(col, n + 1):
                    aug[r][j] -= factor * aug[col][j]
    return [aug[i][n] for i in range(n)]


def fit_ridge(Z, y, lam=1e-8):
    Zt = transpose(Z)
    d = len(Zt)
    gram = matmul(Zt, Z)
    for i in range(d):
        gram[i][i] += lam
    rhs = [sum(Zt[i][k] * y[k] for k in range(len(y))) for i in range(d)]
    return solve_linear_system(gram, rhs)


def r2_score(Z, y, w):
    preds = [sum(Z[i][j] * w[j] for j in range(len(w))) for i in range(len(y))]
    mean_y = sum(y) / len(y)
    ss_res = sum((y[i] - preds[i]) ** 2 for i in range(len(y)))
    ss_tot = sum((yi - mean_y) ** 2 for yi in y)
    return 1.0 - ss_res / ss_tot


def gram_schmidt_orthogonal(d, rng):
    def randn():
        u1 = max(1e-12, rng.random())
        u2 = rng.random()
        return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)

    cols = []
    for _ in range(d):
        v = [randn() for _ in range(d)]
        for q in cols:
            proj = sum(v[i] * q[i] for i in range(d))
            v = [v[i] - proj * q[i] for i in range(d)]
        norm = math.sqrt(sum(x * x for x in v))
        cols.append([x / norm for x in v])
    return transpose(cols)


def pairwise_rdm(Z):
    n = len(Z)
    d = len(Z[0])
    dists = []
    for i in range(n):
        zi = Z[i]
        for j in range(i + 1, n):
            zj = Z[j]
            dists.append(math.sqrt(sum((zi[k] - zj[k]) ** 2 for k in range(d))))
    return dists


def pearson(a, b):
    ma = sum(a) / len(a)
    mb = sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / (da * db)


def hoyer_sparsity(vec):
    d = len(vec)
    l1 = sum(abs(x) for x in vec)
    l2 = math.sqrt(sum(x * x for x in vec))
    if l2 < 1e-15:
        return 0.0
    return (math.sqrt(d) - l1 / l2) / (math.sqrt(d) - 1.0)


def max_single_unit_ablation_drop(Z_test, y_test, w, base_r2):
    d = len(w)
    max_drop = 0.0
    for j in range(d):
        w_abl = w[:]
        w_abl[j] = 0.0
        r2_abl = r2_score(Z_test, y_test, w_abl)
        max_drop = max(max_drop, base_r2 - r2_abl)
    return max_drop


def main():
    rng = random.Random(20260417)
    n_train, n_test = 50, 30
    n_total = n_train + n_test
    d = 8

    centers = [(math.cos(2.0 * math.pi * k / d), math.sin(2.0 * math.pi * k / d)) for k in range(d)]
    stimuli = []
    targets = []
    for i in range(n_total):
        theta = 2.0 * math.pi * i / n_total + 0.05 * (rng.random() - 0.5)
        r = 0.8 + 0.4 * rng.random()
        x1, x2 = r * math.cos(theta), r * math.sin(theta)
        stimuli.append((x1, x2))
        targets.append(1.5 * x1 - 0.8 * x2 + 0.3 * x1 * x2)

    sigma = 0.45
    Z_sparse = []
    for x1, x2 in stimuli:
        row = [math.exp(-((x1 - cx) ** 2 + (x2 - cy) ** 2) / (2.0 * sigma * sigma)) for cx, cy in centers]
        Z_sparse.append(row)

    Q = gram_schmidt_orthogonal(d, rng)
    QtQ = matmul(transpose(Q), Q)
    ortho_err = max(abs(QtQ[i][j] - (1.0 if i == j else 0.0)) for i in range(d) for j in range(d))
    Z_dense = matmul(Z_sparse, Q)

    rdm_a = pairwise_rdm(Z_sparse)
    rdm_b = pairwise_rdm(Z_dense)
    rdm_max_diff = max(abs(a - b) for a, b in zip(rdm_a, rdm_b))
    rsa_r = pearson(rdm_a, rdm_b)

    w_a = fit_ridge(Z_sparse[:n_train], targets[:n_train])
    w_b = fit_ridge(Z_dense[:n_train], targets[:n_train])
    r2_a = r2_score(Z_sparse[n_train:], targets[n_train:], w_a)
    r2_b = r2_score(Z_dense[n_train:], targets[n_train:], w_b)
    r2_diff = abs(r2_a - r2_b)

    sparsity_a = sum(hoyer_sparsity(row) for row in Z_sparse) / n_total
    sparsity_b = sum(hoyer_sparsity(row) for row in Z_dense) / n_total

    abl_drop_a = max_single_unit_ablation_drop(Z_sparse[n_train:], targets[n_train:], w_a, r2_a)
    abl_drop_b = max_single_unit_ablation_drop(Z_dense[n_train:], targets[n_train:], w_b, r2_b)

    print(f"Orthogonality check max|Q^T Q - I| = {ortho_err:.3e}")
    print(f"RSA Pearson r(RDM_sparse, RDM_dense) = {rsa_r:.15f}, max_diff = {rdm_max_diff:.3e}")
    print(f"Held-out decoding R2: sparse = {r2_a:.12f}, dense = {r2_b:.12f}, |delta| = {r2_diff:.3e}")
    print(f"Mean Hoyer sparsity: sparse = {sparsity_a:.4f} vs dense = {sparsity_b:.4f}")
    print(f"Max single-unit ablation R2 drop: sparse = {abl_drop_a:.4f} vs dense = {abl_drop_b:.4f}")

    assert ortho_err < 1e-12
    assert rdm_max_diff < 1e-12 and rsa_r > 0.999999999999
    assert r2_diff < 1e-10
    assert abs(sparsity_a - sparsity_b) > 0.15
    print("PROVEN: Distinct mechanistic neural codes are observationally indistinguishable under RSA and linear decoding.")


if __name__ == "__main__":
    main()
