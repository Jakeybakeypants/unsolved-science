from fractions import Fraction
import json
import math


def poly_mul(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    res = [Fraction(0, 1)] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            res[i + j] += ca * cb
    return res


def horner_value(poly: list[Fraction], pt: Fraction) -> Fraction:
    acc = Fraction(0, 1)
    for c in reversed(poly):
        acc = acc * pt + c
    return acc


def exact_poly_and_derivs(
    x: Fraction, nodes: list[Fraction], scale: Fraction
) -> tuple[Fraction, Fraction, Fraction]:
    coeffs = [Fraction(1, 1)]
    for xj in nodes:
        new_coeffs = [Fraction(0, 1)] * (len(coeffs) + 1)
        for deg, c in enumerate(coeffs):
            new_coeffs[deg] -= c * xj
            new_coeffs[deg + 1] += c
        coeffs = new_coeffs

    p = poly_mul(poly_mul(coeffs, coeffs), coeffs)
    p = [scale * c for c in p]
    dp = [Fraction(i, 1) * p[i] for i in range(1, len(p))]
    ddp = [Fraction(i, 1) * dp[i] for i in range(1, len(dp))]

    return horner_value(p, x), horner_value(dp, x), horner_value(ddp, x)


def main() -> None:
    # 1. Exact rational collocation exploit against exact_numeric_verifier:
    #    Any finite set of rational collocation nodes admits a non-zero smooth polynomial
    #    ansatz u(x) = C * prod_j (x - x_j)^3 whose viscous Burgers residual
    #    R(x) = u*u_x - nu*u_xx vanishes identically (exact 0/1) at every node
    #    while being strongly non-zero off-node.
    nu = Fraction(1, 100)
    nodes = [Fraction(k, 4) for k in range(5)]
    scale = Fraction(10**9, 1)

    node_residuals = []
    for xj in nodes:
        u, ux, uxx = exact_poly_and_derivs(xj, nodes, scale)
        node_residuals.append(u * ux - nu * uxx)

    max_node_residual = max(abs(r) for r in node_residuals)

    x_mid = Fraction(1, 8)
    u_mid, ux_mid, uxx_mid = exact_poly_and_derivs(x_mid, nodes, scale)
    res_mid = u_mid * ux_mid - nu * uxx_mid

    # 2. Continuous PDE vs exact_numeric_verifier ('zero approximation') contradiction:
    #    Standard hydrodynamic fields (e.g. 2D Taylor-Green Euler/Navier-Stokes vortex)
    #    involve transcendental values and continuous derivatives that incur nonzero
    #    discretization/floating-point error.
    x_f, y_f = 0.7, 1.3
    h = 1e-6
    u_px = math.sin(x_f + h) * math.cos(y_f)
    u_mx = math.sin(x_f - h) * math.cos(y_f)
    v_py = -math.cos(x_f) * math.sin(y_f + h)
    v_my = -math.cos(x_f) * math.sin(y_f - h)
    div_fd = (u_px - u_mx) / (2.0 * h) + (v_py - v_my) / (2.0 * h)
    sin_pi_float = math.sin(math.pi)

    report = {
        "problem_id": "FORM-21858",
        "verifier_adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21858",
        "collocation_nodes_count": len(nodes),
        "max_node_residual_exact": str(max_node_residual),
        "off_node_x_mid": str(x_mid),
        "off_node_u_mid_float": float(u_mid),
        "off_node_true_residual_float": float(res_mid),
        "taylor_green_fd_divergence": div_fd,
        "float64_sin_pi_error": sin_pi_float,
    }
    print(json.dumps(report, indent=2))

    assert max_node_residual == Fraction(0, 1)
    assert res_mid != Fraction(0, 1)
    assert abs(div_fd) > 0.0
    assert abs(sin_pi_float) > 0.0


if __name__ == "__main__":
    main()
