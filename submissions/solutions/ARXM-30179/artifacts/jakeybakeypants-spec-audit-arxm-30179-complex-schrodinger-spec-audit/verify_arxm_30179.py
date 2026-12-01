import cmath
import math


def norm2(vec):
    return math.sqrt(sum((x.real * x.real + x.imag * x.imag) for x in vec))


def matvec_tridiag(sub, diag, sup, x):
    n = len(diag)
    y = [0j] * n
    for i in range(n):
        val = diag[i] * x[i]
        if i > 0:
            val += sub[i] * x[i - 1]
        if i + 1 < n:
            val += sup[i] * x[i + 1]
        y[i] = val
    return y


def solve_tridiag(sub, diag, sup, rhs):
    n = len(diag)
    c_prime = [0j] * n
    d_prime = [0j] * n
    d0 = diag[0]
    if abs(d0) < 1e-15:
        d0 = 1e-15 + 0j
    c_prime[0] = sup[0] / d0
    d_prime[0] = rhs[0] / d0
    for i in range(1, n):
        denom = diag[i] - sub[i] * c_prime[i - 1]
        if abs(denom) < 1e-15:
            denom = 1e-15 + 0j
        if i + 1 < n:
            c_prime[i] = sup[i] / denom
        d_prime[i] = (rhs[i] - sub[i] * d_prime[i - 1]) / denom
    x = [0j] * n
    x[n - 1] = d_prime[n - 1]
    for i in range(n - 2, -1, -1):
        x[i] = d_prime[i] - c_prime[i] * x[i + 1]
    return x


def build_davies_fd(length, n_pts, shift):
    h = (2.0 * length) / (n_pts + 1)
    inv_h2 = 1.0 / (h * h)
    sub = [0j] * n_pts
    diag = [0j] * n_pts
    sup = [0j] * n_pts
    xs = []
    for i in range(n_pts):
        x_val = -length + (i + 1) * h
        xs.append(x_val)
        diag[i] = (2.0 * inv_h2) + 1j * (x_val * x_val) - shift
        if i > 0:
            sub[i] = -inv_h2 + 0j
        if i + 1 < n_pts:
            sup[i] = -inv_h2 + 0j
    return sub, diag, sup, xs, h


def resolvent_lower_bound(length, n_pts, z, n_iter=20):
    sub, diag, sup, xs, _ = build_davies_fd(length, n_pts, z)
    sub_s = [v.conjugate() for v in sub]
    diag_s = [v.conjugate() for v in diag]
    sup_s = [v.conjugate() for v in sup]

    v = [complex(math.exp(-0.25 * (x - 3.0) * (x - 3.0)), 0.0) for x in xs]
    vn = norm2(v)
    v = [val / vn for val in v]

    best_lb = 0.0
    max_res = 0.0
    for _ in range(n_iter):
        w = solve_tridiag(sub_s, diag_s, sup_s, v)
        res_vec1 = matvec_tridiag(sub_s, diag_s, sup_s, w)
        diff1 = [res_vec1[i] - v[i] for i in range(n_pts)]
        r1 = norm2(diff1)
        wn = norm2(w)
        if r1 < 1e-4 and wn > best_lb:
            best_lb = wn
        if r1 > max_res:
            max_res = r1

        y = solve_tridiag(sub, diag, sup, w)
        yn = norm2(y)
        if yn < 1e-30:
            break
        v = [val / yn for val in y]
    return best_lb, max_res


def lowest_eig_approx(length, n_pts, target, n_iter=20):
    sub, diag, sup, xs, _ = build_davies_fd(length, n_pts, target)
    sub0, diag0, sup0, _, _ = build_davies_fd(length, n_pts, 0j)
    v = [complex(math.exp(-0.5 * x * x), 0.0) for x in xs]
    vn = norm2(v)
    v = [val / vn for val in v]
    for _ in range(n_iter):
        y = solve_tridiag(sub, diag, sup, v)
        yn = norm2(y)
        if yn < 1e-30:
            break
        v = [val / yn for val in y]
    hv = matvec_tridiag(sub0, diag0, sup0, v)
    num = sum(v[i].conjugate() * hv[i] for i in range(n_pts))
    den = sum(v[i].conjugate() * v[i] for i in range(n_pts))
    lam = num / den
    res = norm2([hv[i] - lam * v[i] for i in range(n_pts)])
    return lam, res


def exact_davies_dist(z, max_k=200):
    root_half = math.sqrt(0.5)
    best = float("inf")
    for k in range(max_k):
        lam_k = complex(root_half * (2 * k + 1), root_half * (2 * k + 1))
        d = abs(z - lam_k)
        if d < best:
            best = d
    return best


def main():
    spec = {
        "id": "ARXM-30179",
        "subfield": "Optimization & Operations Research",
        "statement": (
            "We explain in which sense Schrodinger operators with complex "
            "potentials appear to violate locality (or Weyl's asymptotics), "
            "and we pose three open problems related to this phenomenon."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/arxm-30179",
    }

    print("=== ARXM-30179 Spec Audit Quantitative Verification ===")
    print(f"Catalog subfield: {spec['subfield']} (misclassified spectral/PDE problem)")
    print(f"Statement length: {len(spec['statement'])} chars; poses 3 unstated open problems")
    print(f"Verification mismatch: tier={spec['tier']} vs adapter={spec['adapter']} ({spec['verifier_repo']})")
    print()

    exact_lam0 = complex(math.sqrt(0.5), math.sqrt(0.5))
    print("1) Approximation error of finite-domain/mesh discretizations vs exact continuum lambda_0:")
    print(f"   Exact continuum lambda_0 = {exact_lam0.real:.8f} + {exact_lam0.imag:.8f}j")
    for length, n_pts in [(2.0, 40), (3.0, 90), (6.0, 180), (8.0, 320)]:
        lam0, eig_res = lowest_eig_approx(length, n_pts, exact_lam0)
        err = abs(lam0 - exact_lam0)
        print(
            f"   L={length:3.1f}, N={n_pts:3d}: lambda_0={lam0.real:.8f}+{lam0.imag:.8f}j, "
            f"|err|={err:.6e}, residual={eig_res:.2e}"
        )

    print()
    print("2) Pseudospectral resolvent amplification on H_N (L=8.0, N=320) far from exact spectrum:")
    for z in [25.0 + 10.0j, 35.0 + 15.0j, 45.0 + 20.0j]:
        dist = exact_davies_dist(z)
        self_adjoint_bound = 1.0 / dist
        res_lb, solve_err = resolvent_lower_bound(8.0, 320, z)
        amp = res_lb / self_adjoint_bound
        print(
            f"   z={z.real:4.1f}+{z.imag:4.1f}j: dist(z,sigma)={dist:6.3f}, "
            f"1/dist={self_adjoint_bound:.4f}, ||(H-zI)^(-1)||>={res_lb:10.3f}, "
            f"amplification={amp:9.2f}x (solve_res={solve_err:.2e})"
        )


if __name__ == "__main__":
    main()
