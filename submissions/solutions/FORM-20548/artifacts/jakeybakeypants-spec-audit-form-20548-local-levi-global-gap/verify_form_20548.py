from fractions import Fraction as Q


def positive_index_diagonal(entries):
    return sum(value > 0 for value in entries)


def main():
    # X = CP^1 x C. The two affine charts use z and u = 1/z.
    # On either chart the local potential is |coordinate|^2 + |w|^2.
    # Its complex Hessian is identically diag(1, 1), not just at samples.
    n = 2
    local_levi = (Q(1), Q(1))
    global_levi = (Q(0), Q(1))  # Global proper exhaustion |w|^2.
    required_q1 = n - 1 + 1
    required_q2 = n - 2 + 1
    local_index = positive_index_diagonal(local_levi)
    global_index = positive_index_diagonal(global_levi)
    assert local_index == required_q1
    assert global_index == required_q2 < required_q1

    # The point (z,w) = (2,0) is also (u,w) = (1/2,0).
    z, w = Q(2), Q(0)
    u = 1 / z
    f_z, f_u = z*z + w*w, u*u + w*w
    assert f_z - f_u == Q(15, 4)

    print(f'Both covering charts: {local_index}/{n} positive Levi eigenvalues everywhere')
    print(f'Same overlap point: chart potentials {f_z} and {f_u}; exact gap {f_z - f_u}')
    print(f'Global exhaustion |w|^2: {global_index}/{n} positive eigenvalues; q=2 needs {required_q2}, q=1 needs {required_q1}')
    print('Properness: each nonnegative sublevel is CP^1 times a closed bounded disk.')
    # Any candidate global smooth potential attains a maximum on CP^1 x {0}.
    # The two real second derivatives tangent to the fiber are nonpositive
    # there, so their sum divided by four is nonpositive. This is the Levi
    # form along a nonzero complex tangent, excluding positive definiteness.
    print('Global q=1 obstruction: at a maximum on CP^1 x {0}, the fiber Levi direction is nonpositive, so the positive index is at most 1 rather than 2.')


if __name__ == '__main__':
    main()
