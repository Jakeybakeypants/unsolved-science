from fractions import Fraction as Q


def run(kind, y, u, steps):
    # Scaled two-block ADMM for f(x) = 0, constraint x = y, penalty 1.
    # Only the multiplier update uses the dual step length tau.
    tau = Q(7, 4)
    trace = []
    for _ in range(steps):
        x = y - u
        center = x + u
        if kind == 'absolute':
            new_y = max(center - 1, Q(0)) + min(center + 1, Q(0))
            objective = abs(new_y)
        else:
            new_y = center - 1
            objective = new_y
        residual = x - new_y
        u += tau * residual
        trace.append((x, new_y, u, residual, new_y - y, objective))
        y = new_y
    return trace


def main():
    n = 1000
    tau = Q(7, 4)
    assert tau * tau - tau - 1 > 0 and 1 < tau < 2
    optimal = run('absolute', Q(0), Q(0), n)
    bounded = run('absolute', Q(n + 2), Q(1), n + 3)
    unbounded = run('linear', Q(n + 2), Q(1), n + 3)
    assert all(row == (0, 0, 0, 0, 0, 0) for row in optimal)
    assert all(row[3] == 0 for row in bounded[:n])
    assert all(row[2] == 1 and row[4] == -1 for row in bounded[:n])
    assert bounded[:n] == unbounded[:n]
    x, y, u, residual, change, objective = bounded[n - 1]
    assert x == y == 2 and objective == 2 and u == 1
    assert bounded[-1][1] == 0 and unbounded[-1][1] == -1
    assert all(row[3] == 0 for row in unbounded)
    print(f'Dual step length: {tau}; exact comparison: tau^2 - tau - 1 = {tau*tau-tau-1}')
    print(f'Solvable problem: both starts give {n} exact zero primal residuals.')
    print(f'Nonstationary start at step {n}: objective gap = {objective}, x-stationarity defect = {abs(u)}, y-step magnitude = {abs(change)}.')
    print(f'Same start, g(y)=|y| versus g(y)=y: all {n} logged tuples match exactly, including objective values.')
    print(f'At step {n+3}: bounded-case y = {bounded[-1][1]}, unbounded-case y = {unbounded[-1][1]}.')
    print('For g(y)=y, u stays 1 and y decreases by 1 forever: zero primal residual at every step, no optimizer.')
    print('The common prefix extends to any N by taking initial y = N + 2 and u = 1.')


if __name__ == '__main__':
    main()
