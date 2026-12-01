from math import exp, fsum, pi

LIMIT = 0.05


def bulk_residual(tau):
    return (6 / pi**2) * fsum(exp(-n*n*tau) / (n*n) for n in range(1, 65))


def core_residual(tau):
    return 2 * fsum((1 if n % 2 else -1) * exp(-n*n*tau) for n in range(1, 65))


def crossing(residual, target):
    lo, hi = 1.0, 8.0
    assert residual(lo) > target > residual(hi)
    for _ in range(60):
        mid = (lo + hi) / 2
        if residual(mid) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    # Spherical gel, uniform initial solvent, constant diffusivity, perfect sink.
    # Residuals are normalized by the uniform initial concentration.
    # tau = pi squared times diffusivity times time divided by radius squared.
    # For tau >= 1 the omitted tails are bounded by 2*exp(-65**2)/(1-exp(-131)).
    stop = crossing(bulk_residual, 0.049)
    bulk = bulk_residual(stop)
    core = core_residual(stop)
    bulk_time = crossing(bulk_residual, LIMIT)
    core_time = crossing(core_residual, LIMIT)
    ratio = core_time / bulk_time
    assert bulk < LIMIT < core and core > 3 * LIMIT
    assert 1.47 < ratio < 1.49
    print(f'Gel-average old solvent remaining: {bulk:.3%} (PASS under a 5% bulk limit)')
    print(f'Gel-center old solvent remaining:  {core:.3%} (FAIL under a 5% core limit)')
    print(f'Time to 5% residual: bulk tau={bulk_time:.6f}; core tau={core_time:.6f}')
    print(f'The core criterion requires {(ratio - 1)*100:.2f}% more time than the bulk criterion.')
    print('This is an observable mismatch in the written spec, not a test of a deployed adapter.')


if __name__ == '__main__':
    main()
