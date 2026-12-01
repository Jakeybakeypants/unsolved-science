import math
import random


def gaussian_pair(rng: random.Random) -> tuple[float, float]:
    u1 = max(rng.random(), 1e-12)
    u2 = rng.random()
    r = math.sqrt(-2.0 * math.log(u1))
    theta = 2.0 * math.pi * u2
    return r * math.cos(theta), r * math.sin(theta)


def generate_sk_couplings(n: int, rng: random.Random) -> list[list[float]]:
    j_mat = [[0.0] * n for _ in range(n)]
    scale = 1.0 / math.sqrt(n)
    for i in range(n):
        for k in range(i + 1, n):
            g, _ = gaussian_pair(rng)
            val = g * scale
            j_mat[i][k] = val
            j_mat[k][i] = val
    return j_mat


def all_spin_states(n: int) -> list[tuple[int, ...]]:
    states = []
    for mask in range(1 << n):
        spins = tuple(1 if (mask >> bit) & 1 else -1 for bit in range(n))
        states.append(spins)
    return states


def gibbs_weights(
    states: list[tuple[int, ...]],
    j_mat: list[list[float]],
    beta: float,
    h_field: float = 0.0,
) -> list[float]:
    n = len(states[0])
    energies = []
    for s in states:
        e = 0.0
        for i in range(n):
            e -= h_field * s[i]
            for k in range(i + 1, n):
                e -= j_mat[i][k] * s[i] * s[k]
        energies.append(e)
    min_e = min(energies)
    unnorm = [math.exp(-beta * (e - min_e)) for e in energies]
    z = sum(unnorm)
    return [w / z for w in unnorm]


def exact_ultrametric_violation_prob(
    states: list[tuple[int, ...]],
    weights: list[float],
) -> tuple[float, float]:
    m = len(states)
    n = len(states[0])
    overlaps = [[0.0] * m for _ in range(m)]
    for a in range(m):
        sa = states[a]
        for b in range(a, m):
            sb = states[b]
            dot = sum(sa[i] * sb[i] for i in range(n)) / n
            overlaps[a][b] = dot
            overlaps[b][a] = dot

    viol_prob = 0.0
    max_gap = 0.0
    eps = 1e-12
    for a in range(m):
        wa = weights[a]
        for b in range(m):
            wab = wa * weights[b]
            r_ab = overlaps[a][b]
            for c in range(m):
                r_ac = overlaps[a][c]
                r_bc = overlaps[b][c]
                if r_ab <= r_ac and r_ab <= r_bc:
                    r_mid = r_ac if r_ac < r_bc else r_bc
                    gap = r_mid - r_ab
                elif r_ac <= r_ab and r_ac <= r_bc:
                    r_mid = r_ab if r_ab < r_bc else r_bc
                    gap = r_mid - r_ac
                else:
                    r_mid = r_ab if r_ab < r_ac else r_ac
                    gap = r_mid - r_bc
                if gap > eps:
                    viol_prob += wab * weights[c]
                    if gap > max_gap:
                        max_gap = gap
    return viol_prob, max_gap


def main() -> None:
    n = 5
    beta = 1.5
    rng = random.Random(42)
    states = all_spin_states(n)

    num_samples = 5
    sk_viols = []
    sk_gaps = []
    for _ in range(num_samples):
        j_sk = generate_sk_couplings(n, rng)
        w_sk = gibbs_weights(states, j_sk, beta=beta, h_field=0.0)
        p_viol, m_gap = exact_ultrametric_violation_prob(states, w_sk)
        sk_viols.append(p_viol)
        sk_gaps.append(m_gap)

    mean_sk_viol = sum(sk_viols) / len(sk_viols)
    max_sk_gap = max(sk_gaps)

    zero_j = [[0.0] * n for _ in range(n)]
    w_trivial = gibbs_weights(states, zero_j, beta=1.0, h_field=30.0)
    trivial_viol, trivial_gap = exact_ultrametric_violation_prob(states, w_trivial)

    print("FORM-21993 Spec Audit Quantitative Proof (Pure Python 3.12 Stdlib)")
    print(f"1. Exact finite-N SK model (N={n}, beta={beta}, {num_samples} disorder realizations):")
    print(f"   Mean exact Gibbs ultrametricity violation P(R_mid > R_min) = {mean_sk_viol:.6f}")
    print(f"   Range of disorder violation probs = [{min(sk_viols):.6f}, {max(sk_viols):.6f}]")
    print(f"   Max exact overlap gap (R_mid - R_min) = {max_sk_gap:.6f}")
    print("   -> Fails zero-approximation exact_numeric_verifier at finite N.")
    print("2. Unconstrained parameter / Hamiltonian exploit (J=0, h=30.0):")
    print(f"   Exact ultrametricity violation prob = {trivial_viol:.12e}, gap = {trivial_gap:.6f}")
    print("   -> Passes exact numeric ultrametricity check vacuously without proving asymptotic N->inf SK theorem.")
    assert mean_sk_viol > 0.10, "Expected non-trivial finite-N ultrametricity violation in SK model"
    assert trivial_viol < 1e-12, "Expected vacuous zero violation in degenerate polarized limit"


if __name__ == "__main__":
    main()
